"""Analytics dashboard router.

Exposes platform analytical metrics aggregated directly from PostgreSQL database.
"""

import math
from typing import Any

import structlog
from fastapi import APIRouter, Depends, Request
from sqlalchemy import func, select

from cartoonmind.application.interfaces.rate_limiter import IRateLimiter
from cartoonmind.infrastructure.database.models import TranscriptChunkTable, VideoTable
from cartoonmind.interfaces.api.dependencies import get_container, get_rate_limiter
from cartoonmind.interfaces.api.response_models import ApiResponse

router = APIRouter()
logger = structlog.get_logger()


@router.get("/analytics/dashboard", response_model=ApiResponse[dict[str, Any]])
async def get_analytics_dashboard(
    request: Request,
    container: Any = Depends(get_container),
    rate_limiter: IRateLimiter = Depends(get_rate_limiter),
) -> Any:
    """Computes and returns SQL analytics metrics for the CartoonMind AI platform."""
    req_id = request.state.request_id
    corr_id = request.state.correlation_id

    quota_key = f"rate_limit:analytics:{req_id}"
    allowed = await rate_limiter.is_allowed(quota_key, limit=30, window_seconds=60)
    if not allowed:
        from fastapi import HTTPException

        raise HTTPException(status_code=429, detail="Rate limit exceeded.")

    postgres_mgr = container.postgres_manager
    if not postgres_mgr.session_factory:
        raise RuntimeError("Database pool not initialized.")

    async with postgres_mgr.session_factory() as session:
        # 1. Total Videos Count
        total_videos_stmt = select(func.count(VideoTable.id))
        total_videos = (await session.execute(total_videos_stmt)).scalar() or 0

        # 2. Total Transcript Chunks Count
        total_chunks_stmt = select(func.count(TranscriptChunkTable.id))
        total_chunks = (await session.execute(total_chunks_stmt)).scalar() or 0

        # 3. Videos with Ingested Transcripts (Distinct video_ids in chunks table)
        ingested_vids_stmt = select(func.count(func.distinct(TranscriptChunkTable.video_id)))
        ingested_video_count = (await session.execute(ingested_vids_stmt)).scalar() or 0

        # 4. Transcript Coverage Percentage
        coverage_pct = round((ingested_video_count / max(1, total_videos)) * 100.0, 1)

        # 5. Average Transcript Length (Average chunks per video)
        avg_chunk_count = round(total_chunks / max(1, ingested_video_count), 1)

        # 6. Top Channels by Video Count
        top_channels_stmt = (
            select(
                VideoTable.channel_id,
                func.count(VideoTable.id).label("video_count"),
                func.sum(VideoTable.view_count).label("total_views"),
            )
            .group_by(VideoTable.channel_id)
            .order_by(func.count(VideoTable.id).desc())
            .limit(5)
        )
        top_channels_res = (await session.execute(top_channels_stmt)).all()
        top_channels = [
            {
                "channel_id": r.channel_id,
                "video_count": r.video_count,
                "total_views": int(r.total_views or 0),
            }
            for r in top_channels_res
        ]

        # 7. Top Viewed Videos
        top_viewed_stmt = (
            select(VideoTable)
            .order_by(VideoTable.view_count.desc())
            .limit(5)
        )
        top_viewed_res = (await session.execute(top_viewed_stmt)).scalars().all()
        top_viewed = [
            {
                "video_id": v.id,
                "title": v.title,
                "views": v.view_count,
                "thumbnail_url": v.thumbnail_url,
            }
            for v in top_viewed_res
        ]

        # 8. Recently Added / Ingested Videos
        recent_vids_stmt = (
            select(VideoTable)
            .order_by(VideoTable.published_at.desc())
            .limit(5)
        )
        recent_vids_res = (await session.execute(recent_vids_stmt)).scalars().all()
        recent_videos = [
            {
                "video_id": v.id,
                "title": v.title,
                "duration_seconds": v.duration_seconds,
                "published_at": v.published_at.isoformat(),
            }
            for v in recent_vids_res
        ]

    dashboard_data = {
        "summary": {
            "total_videos": total_videos,
            "total_transcript_chunks": total_chunks,
            "ingested_videos": ingested_video_count,
            "transcript_coverage_percentage": coverage_pct,
            "average_chunks_per_video": avg_chunk_count,
        },
        "top_channels": top_channels,
        "top_viewed_videos": top_viewed,
        "recently_added_videos": recent_videos,
    }

    return ApiResponse[dict[str, Any]](
        success=True,
        request_id=req_id,
        correlation_id=corr_id,
        data=dashboard_data,
    )
