"""Search endpoint router.

Delegates semantic search queries directly to the application RetrievalService.
"""

from typing import Any

import structlog
from fastapi import APIRouter, Depends, Request

from cartoonmind.application.interfaces.rate_limiter import IRateLimiter
from cartoonmind.application.planner.planner_models import PlannerResult
from cartoonmind.application.retrieval.retrieval_service import RetrievalService
from cartoonmind.domain.models import Score
from cartoonmind.interfaces.api.dependencies import (
    get_rate_limiter,
    get_retrieval_service,
)
from cartoonmind.interfaces.api.response_models import (
    ApiResponse,
    SearchRequest,
    SearchResultItem,
)

router = APIRouter()
logger = structlog.get_logger()


@router.post("/search", response_model=ApiResponse[list[SearchResultItem]])
async def search_endpoint(
    request: Request,
    payload: SearchRequest,
    retrieval_service: RetrievalService = Depends(get_retrieval_service),
    rate_limiter: IRateLimiter = Depends(get_rate_limiter),
) -> Any:
    """Performs semantic dense-sparse hybrid searches against transcripts."""
    req_id = request.state.request_id
    corr_id = request.state.correlation_id

    # 1. Enforce rate limiting checks
    quota_key = f"rate_limit:search:{req_id}"
    allowed = await rate_limiter.is_allowed(quota_key, limit=30, window_seconds=60)
    if not allowed:
        envelope = ApiResponse[None](
            success=False,
            request_id=req_id,
            correlation_id=corr_id,
            errors=["Rate limit exceeded. Try again in a minute."],
        )
        from fastapi import HTTPException

        raise HTTPException(status_code=429, detail=envelope.model_dump())

    # 2. Compile execution Plan matching search specifications
    planner_result = PlannerResult(
        success=True,
        intent="search",
        query_rewrite=payload.query,
        top_k=payload.top_k,
        metadata_filters={
            "views_min": payload.views_min,
            "views_max": payload.views_max,
            "duration_min_seconds": payload.duration_min_seconds,
            "duration_max_seconds": payload.duration_max_seconds,
            "channel_id": payload.channel_id,
            "cartoon_name": payload.cartoon_name,
        },
        confidence=Score(value=1.0),
        reasoning="API request search plan.",
    )

    # 3. Trigger Retrieval Service
    result = await retrieval_service.retrieve(payload.query, planner_result)

    search_items = []
    for cand in result.candidates:
        if not cand.chunk:
            continue
        search_items.append(
            SearchResultItem(
                video_id=cand.chunk.video_id.value,
                video_title=cand.video.title,
                chunk_id=cand.chunk.id.value,
                text_snippet=cand.chunk.text,
                start_seconds=cand.chunk.timestamps.start_seconds,
                end_seconds=cand.chunk.timestamps.end_seconds,
                score=cand.original_score,
            )
        )

    # Compile traces metadata
    traces = [
        {
            "stage": t.stage,
            "duration_seconds": t.duration_seconds,
            "action": t.action,
        }
        for t in result.metadata.traces
    ]

    return ApiResponse[list[SearchResultItem]](
        success=True,
        request_id=req_id,
        correlation_id=corr_id,
        data=search_items,
        metadata={
            "statistics": result.metadata.statistics.model_dump(),
            "traces": traces,
        },
    )


@router.get("/youtube/search", response_model=ApiResponse[list[dict[str, Any]]])
@router.get("/search/youtube", response_model=ApiResponse[list[dict[str, Any]]])
async def search_youtube_cartoons_endpoint(
    request: Request,
    q: str,
    limit: int = 10,
    rate_limiter: IRateLimiter = Depends(get_rate_limiter),
) -> Any:
    """Searches YouTube for top English cartoon videos."""
    req_id = request.state.request_id
    corr_id = request.state.correlation_id

    quota_key = f"rate_limit:yt_search:{req_id}"
    allowed = await rate_limiter.is_allowed(quota_key, limit=30, window_seconds=60)
    if not allowed:
        from fastapi import HTTPException

        raise HTTPException(status_code=429, detail="Rate limit exceeded.")

    from cartoonmind.infrastructure.ingestion.youtube_discovery_service import (
        YouTubeDiscoveryService,
    )
    from cartoonmind.infrastructure.ingestion.youtube_transcript_provider import (
        YoutubeTranscriptProvider,
    )

    discovery = YouTubeDiscoveryService(metadata_provider=YoutubeTranscriptProvider())
    results = await discovery.search_youtube_cartoons(query=q, max_results=limit)

    # Cross-reference PostgreSQL for already ingested videos
    try:
        from cartoonmind.domain.models import VideoId
        container = getattr(request.app.state, "container", None)
        if container and hasattr(container, "metadata_repository"):
            for item in results:
                v_id = item.get("video_id")
                if v_id:
                    v_obj = await container.metadata_repository.get_by_id(VideoId(value=v_id))
                    if v_obj:
                        item["already_ingested"] = True
    except Exception as e:
        logger.warning("Error checking video ingestion status", error=str(e))

    parsed_query_meta = {}
    try:
        from cartoonmind.application.discovery.query_parser import DiscoveryQueryParser
        parser = DiscoveryQueryParser()
        dq = parser.parse(q)
        parsed_query_meta = {
            "search_term": dq.search_term,
            "limit": dq.limit,
            "min_views": dq.min_views,
            "sort_by": dq.sort_by,
            "filter_type": dq.filter_type,
            "franchise": dq.franchise,
        }
    except Exception as e:
        logger.warning("Error parsing discovery query for metadata", error=str(e))

    return ApiResponse[list[dict[str, Any]]](
        success=True,
        request_id=req_id,
        correlation_id=corr_id,
        data=results,
        metadata={"parsed_query": parsed_query_meta},
    )
