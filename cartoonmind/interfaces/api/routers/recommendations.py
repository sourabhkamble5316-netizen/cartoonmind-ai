"""Personalized recommendations router.

Exposes REST endpoints to query personalized video suggestions.
"""

from typing import Any

import structlog
from fastapi import APIRouter, Depends, Request

from cartoonmind.application.interfaces.rate_limiter import IRateLimiter
from cartoonmind.application.interfaces.recommendations import IRecommendationRepository
from cartoonmind.domain.models import UserPreference
from cartoonmind.interfaces.api.dependencies import get_rate_limiter
from cartoonmind.interfaces.api.response_models import ApiResponse
from cartoonmind.interfaces.api.routers.videos import get_recommendation_repository

router = APIRouter()
logger = structlog.get_logger()


@router.get("/recommendations", response_model=ApiResponse[list[dict[str, Any]]])
async def list_personalized_recommendations_endpoint(
    request: Request,
    limit: int = 5,
    repo: IRecommendationRepository = Depends(get_recommendation_repository),
    rate_limiter: IRateLimiter = Depends(get_rate_limiter),
) -> Any:
    """Retrieves personalized video recommendations based on user preferences."""
    req_id = request.state.request_id
    corr_id = request.state.correlation_id

    quota_key = f"rate_limit:recommendations:{req_id}"
    allowed = await rate_limiter.is_allowed(quota_key, limit=30, window_seconds=60)
    if not allowed:
        from fastapi import HTTPException

        raise HTTPException(status_code=429, detail="Rate limit exceeded.")

    preferences = UserPreference(
        favorite_channels=[],
    )

    recommendations = await repo.get_personalized_recommendations(
        preferences, limit=limit
    )

    data = [
        {
            "target_video_id": rec.target_video.id.value,
            "title": rec.target_video.title,
            "score": rec.score.value,
            "reasoning": rec.reasoning,
        }
        for rec in recommendations
    ]

    return ApiResponse[list[dict[str, Any]]](
        success=True,
        request_id=req_id,
        correlation_id=corr_id,
        data=data,
        metadata={"limit": limit},
    )
