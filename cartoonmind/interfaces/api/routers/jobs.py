"""Background job monitoring router.

Exposes endpoints to query the status of asynchronous indexing jobs.
"""

from typing import Any

import structlog
from fastapi import APIRouter, Depends, Request

from cartoonmind.application.interfaces.background_jobs import (
    IBackgroundJobManager,
    JobStatus,
)
from cartoonmind.interfaces.api.dependencies import get_background_job_manager
from cartoonmind.interfaces.api.response_models import ApiResponse

router = APIRouter()
logger = structlog.get_logger()


@router.get("/jobs/{job_id}", response_model=ApiResponse[JobStatus])
async def get_job_status_endpoint(
    request: Request,
    job_id: str,
    job_manager: IBackgroundJobManager = Depends(get_background_job_manager),
) -> Any:
    """Retrieves execution metrics and progress of background tasks."""
    req_id = request.state.request_id
    corr_id = request.state.correlation_id

    status = await job_manager.get_job_status(job_id)
    if not status:
        envelope = ApiResponse[None](
            success=False,
            request_id=req_id,
            correlation_id=corr_id,
            errors=[f"Job '{job_id}' not found."],
        )
        from fastapi import HTTPException

        raise HTTPException(status_code=404, detail=envelope.model_dump())

    return ApiResponse[JobStatus](
        success=True,
        request_id=req_id,
        correlation_id=corr_id,
        data=status,
    )


@router.delete("/jobs/{job_id}", response_model=ApiResponse[dict[str, Any]])
async def cancel_job_endpoint(
    request: Request,
    job_id: str,
    job_manager: IBackgroundJobManager = Depends(get_background_job_manager),
) -> Any:
    """Cancels a running background ingestion task."""
    req_id = request.state.request_id
    corr_id = request.state.correlation_id

    cancelled = await job_manager.cancel_job(job_id)
    if not cancelled:
        envelope = ApiResponse[None](
            success=False,
            request_id=req_id,
            correlation_id=corr_id,
            errors=[f"Job '{job_id}' not found or cannot be cancelled."],
        )
        from fastapi import HTTPException

        raise HTTPException(status_code=404, detail=envelope.model_dump())

    return ApiResponse[dict[str, Any]](
        success=True,
        request_id=req_id,
        correlation_id=corr_id,
        data={"job_id": job_id, "status": "CANCELLED"},
    )
