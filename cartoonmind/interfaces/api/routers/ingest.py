"""Ingestion router.

Exposes endpoints to trigger asynchronous transcript indexing jobs.
"""

import asyncio
import re
from typing import Any

import structlog
from fastapi import APIRouter, Depends, Request

from cartoonmind.application.interfaces.background_jobs import IBackgroundJobManager
from cartoonmind.application.interfaces.rate_limiter import IRateLimiter
from cartoonmind.domain.models import VideoId
from cartoonmind.interfaces.api.dependencies import (
    get_background_job_manager,
    get_container,
    get_rate_limiter,
)
from cartoonmind.interfaces.api.response_models import (
    ApiResponse,
    IngestRequest,
    IngestResponseData,
)

router = APIRouter()
logger = structlog.get_logger()


def extract_video_id(url_or_id: str) -> str:
    """Extracts standard 11-char video ID from YouTube URL or raw ID."""
    clean = url_or_id.strip()
    if len(clean) == 11 and "/" not in clean and "?" not in clean:
        return clean
    match = re.search(r"(?:v=|\/|be\/)([\w-]{11})", clean)
    if match:
        return match.group(1)
    return clean


async def run_ingestion_task(
    youtube_url: str,
    namespace: str,
    collection_version: str,
    container: Any,
    job_id: str,
    job_manager: IBackgroundJobManager,
) -> None:
    """Executes the concrete ingestion pipeline process in background."""
    logger.info("Starting background ingestion task", job_id=job_id, url=youtube_url)

    def progress_callback(prog: Any) -> None:
        try:
            loop = asyncio.get_running_loop()
            loop.create_task(
                job_manager.update_job_status(
                    job_id,
                    current_stage=prog.current_stage.value.lower(),
                    progress_percentage=prog.percentage,
                )
            )
        except RuntimeError:
            pass

    try:
        await container.ingestion_pipeline.execute(
            target_url=youtube_url,
            namespace=namespace,
            collection_version=collection_version,
            ingestion_id=job_id,
            progress_callback=progress_callback,
        )

        await job_manager.update_job_status(
            job_id,
            current_stage="completed",
            progress_percentage=100.0,
        )
    except Exception as e:
        logger.error("Background ingestion job failed", job_id=job_id, error=str(e))
        await job_manager.update_job_status(
            job_id,
            state="FAILED",
            current_stage="failed",
            error_message=str(e),
        )
        raise


@router.post("/ingest", response_model=ApiResponse[IngestResponseData])
async def ingest_endpoint(
    request: Request,
    payload: IngestRequest,
    container: Any = Depends(get_container),
    job_manager: IBackgroundJobManager = Depends(get_background_job_manager),
    rate_limiter: IRateLimiter = Depends(get_rate_limiter),
) -> Any:
    """Triggers asynchronous ingestion indexing workflows."""
    req_id = request.state.request_id
    corr_id = request.state.correlation_id

    # Enforce rate limiter
    quota_key = f"rate_limit:ingest:{req_id}"
    allowed = await rate_limiter.is_allowed(quota_key, limit=5, window_seconds=60)
    if not allowed:
        envelope = ApiResponse[None](
            success=False,
            request_id=req_id,
            correlation_id=corr_id,
            errors=["Rate limit exceeded. Try again in a minute."],
        )
        from fastapi import HTTPException

        raise HTTPException(status_code=429, detail=envelope.model_dump())

    # Normalize YouTube URL / Video ID
    v_id = extract_video_id(payload.youtube_url)
    target_url = (
        payload.youtube_url
        if payload.youtube_url.startswith(("http://", "https://"))
        else f"https://www.youtube.com/watch?v={v_id}"
    )

    # Check PostgreSQL metadata repository to see if video is already indexed
    existing_video = await container.metadata_repository.get_by_id(VideoId(value=v_id))
    if existing_video:
        logger.info(
            "Video is already indexed. Skipping ingestion.",
            video_id=v_id,
            title=existing_video.title,
        )
        response_data = IngestResponseData(
            job_id=f"already_indexed_{v_id}", state="ALREADY_INDEXED"
        )
        return ApiResponse[IngestResponseData](
            success=True,
            request_id=req_id,
            correlation_id=corr_id,
            data=response_data,
            metadata={
                "url": target_url,
                "video_id": v_id,
                "status": "ALREADY_INDEXED",
                "message": "Video is already indexed.",
            },
        )

    # Submit task run to Background Job Manager
    job_id = await job_manager.submit_job(
        run_ingestion_task,
        youtube_url=target_url,
        namespace=payload.namespace,
        collection_version=payload.collection_version,
        container=container,
    )

    response_data = IngestResponseData(job_id=job_id, state="PENDING")

    return ApiResponse[IngestResponseData](
        success=True,
        request_id=req_id,
        correlation_id=corr_id,
        data=response_data,
        metadata={"url": target_url, "video_id": v_id, "status": "PENDING"},
    )
