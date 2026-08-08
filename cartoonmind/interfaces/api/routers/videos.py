"""Videos metadata query router.

Exposes CRUD REST endpoints to browse video profiles, transcripts, and recommendations.
"""

from typing import Any, cast

import structlog
from fastapi import APIRouter, Depends, Request

from cartoonmind.application.interfaces.database import IMetadataRepository
from cartoonmind.application.interfaces.rate_limiter import IRateLimiter
from cartoonmind.application.interfaces.recommendations import IRecommendationRepository
from cartoonmind.application.interfaces.transcripts import ITranscriptRepository
from cartoonmind.domain.models import VideoId
from cartoonmind.interfaces.api.dependencies import (
    get_metadata_repository,
    get_optional_user,
    get_rate_limiter,
)
from cartoonmind.interfaces.api.pagination import (
    PaginatedResponse,
    PaginationMetadata,
    PaginationRequest,
)
from cartoonmind.interfaces.api.response_models import ApiResponse

router = APIRouter()
logger = structlog.get_logger()


def get_transcript_repository(request: Request) -> ITranscriptRepository:
    """Dependency helper to resolve the transcript repository."""
    container = request.app.state.container
    return cast(ITranscriptRepository, container.transcript_repository)


def get_recommendation_repository(request: Request) -> IRecommendationRepository:
    """Dependency helper to resolve the recommendations repository."""
    container = request.app.state.container
    return cast(IRecommendationRepository, container.recommendation_repository)


@router.get("/videos", response_model=ApiResponse[PaginatedResponse[dict[str, Any]]])
async def list_videos_endpoint(
    request: Request,
    pagination: PaginationRequest = Depends(),
    repo: IMetadataRepository = Depends(get_metadata_repository),
    rate_limiter: IRateLimiter = Depends(get_rate_limiter),
    current_user: dict[str, Any] | None = Depends(get_optional_user),
) -> Any:
    """Retrieves a paginated list of all videos in the database."""
    req_id = request.state.request_id
    corr_id = request.state.correlation_id

    quota_key = f"rate_limit:list_videos:{req_id}"
    allowed = await rate_limiter.is_allowed(quota_key, limit=50, window_seconds=60)
    if not allowed:
        from fastapi import HTTPException

        raise HTTPException(status_code=429, detail="Rate limit exceeded.")

    # Retrieve all videos from database
    videos_list = await repo.filter_by_metadata({})

    total = len(videos_list)
    page_size = pagination.page_size
    page = pagination.page

    # Slice list based on offset parameters
    start = (page - 1) * page_size
    end = start + page_size
    sliced = videos_list[start:end]

    import math

    total_pages = math.ceil(total / page_size) if total > 0 else 1
    has_next = page < total_pages

    items = [
        {
            "id": v.id.value,
            "channel_id": v.channel_id.value,
            "title": v.title,
            "duration_seconds": v.duration_seconds,
            "view_count": v.view_count,
            "published_at": v.published_at.isoformat(),
            "thumbnail_url": v.thumbnail_url,
            "description": v.description,
        }
        for v in sliced
    ]

    paginated_data = PaginatedResponse(
        items=items,
        pagination=PaginationMetadata(
            page=page,
            page_size=page_size,
            total=total,
            total_pages=total_pages,
            has_next=has_next,
        ),
    )

    return ApiResponse[PaginatedResponse[dict[str, Any]]](
        success=True,
        request_id=req_id,
        correlation_id=corr_id,
        data=paginated_data,
        metadata={"user": current_user.get("user_id") if current_user else "anonymous"},
    )


@router.get("/videos/{video_id}", response_model=ApiResponse[dict[str, Any]])
async def get_video_endpoint(
    request: Request,
    video_id: str,
    repo: IMetadataRepository = Depends(get_metadata_repository),
) -> Any:
    """Retrieves profile details of a specific video including AI enrichment."""
    req_id = request.state.request_id
    corr_id = request.state.correlation_id

    video = await repo.get_by_id(VideoId(value=video_id))
    if not video:
        from fastapi import HTTPException

        raise HTTPException(status_code=404, detail=f"Video '{video_id}' not found.")

    # Extract ai_enrichment JSON dictionary if present
    ai_enrichment = None
    clean_description = video.description
    if video.description and video.description.startswith("[AI_ENRICHMENT]:"):
        try:
            import json
            parts = video.description.split("\n\n", 1)
            raw_json_str = parts[0].replace("[AI_ENRICHMENT]:", "").strip()
            ai_enrichment = json.loads(raw_json_str)
            clean_description = parts[1] if len(parts) > 1 else ""
        except Exception:
            pass

    data = {
        "id": video.id.value,
        "channel_id": video.channel_id.value,
        "title": video.title,
        "duration_seconds": video.duration_seconds,
        "view_count": video.view_count,
        "published_at": video.published_at.isoformat(),
        "thumbnail_url": video.thumbnail_url,
        "description": clean_description,
        "ai_enrichment": ai_enrichment,
        "transcript_available": True,
        "already_ingested": True,
    }

    return ApiResponse[dict[str, Any]](
        success=True,
        request_id=req_id,
        correlation_id=corr_id,
        data=data,
    )


@router.get("/videos/{video_id}/transcript", response_model=ApiResponse[dict[str, Any]])
async def get_video_transcript_endpoint(
    request: Request,
    video_id: str,
    repo: ITranscriptRepository = Depends(get_transcript_repository),
) -> Any:
    """Retrieves full dialogue script timestamps ranges matching target video."""
    req_id = request.state.request_id
    corr_id = request.state.correlation_id

    transcript = await repo.get_transcript(VideoId(value=video_id))
    if not transcript:
        from fastapi import HTTPException

        raise HTTPException(
            status_code=404,
            detail=f"Transcript for video '{video_id}' not found.",
        )

    chunks = [
        {
            "chunk_id": chunk.id.value,
            "text": chunk.text,
            "start_seconds": chunk.timestamps.start_seconds,
            "end_seconds": chunk.timestamps.end_seconds,
        }
        for chunk in transcript.chunks
    ]

    data = {
        "video_id": video_id,
        "chunks": chunks,
        "total_chunks": len(chunks),
    }

    return ApiResponse[dict[str, Any]](
        success=True,
        request_id=req_id,
        correlation_id=corr_id,
        data=data,
    )


@router.get(
    "/videos/{video_id}/recommendations",
    response_model=ApiResponse[list[dict[str, Any]]],
)
async def get_video_recommendations_endpoint(
    request: Request,
    video_id: str,
    repo: IMetadataRepository = Depends(get_metadata_repository),
    trans_repo: ITranscriptRepository = Depends(get_transcript_repository),
) -> Any:
    """Retrieves list of content-wise similar videos matching source."""
    req_id = request.state.request_id
    corr_id = request.state.correlation_id

    from cartoonmind.application.recommendation.recommendation_service import RecommendationService

    rec_service = RecommendationService(
        metadata_repository=repo,
        transcript_repository=trans_repo,
    )
    recommendations = await rec_service.get_recommendations(video_id, limit=5)

    data = [
        {
            "target_video_id": rec.target_video.id.value,
            "title": rec.target_video.title,
            "thumbnail_url": rec.target_video.thumbnail_url,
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
    )
