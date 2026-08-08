"""Admin operations router.

Exposes endpoints to coordinate collections version promotions.
"""

from typing import Any

import structlog
from fastapi import APIRouter, Depends, Request

from cartoonmind.application.interfaces.vector_store import IVectorStore
from cartoonmind.interfaces.api.dependencies import get_chroma_vector_store
from cartoonmind.interfaces.api.response_models import ApiResponse, SwitchVersionRequest

router = APIRouter()
logger = structlog.get_logger()


@router.post("/admin/switch-version", response_model=ApiResponse[dict[str, str]])
async def switch_version_endpoint(
    request: Request,
    payload: SwitchVersionRequest,
    vector_store: IVectorStore = Depends(get_chroma_vector_store),
) -> Any:
    """Atomically promotes a versioned collection to active status."""
    req_id = request.state.request_id
    corr_id = request.state.correlation_id

    # Call atomic promotion switch version routine
    await vector_store.set_active_version(payload.version)

    active_col = await vector_store.get_active_collection_name()

    return ApiResponse[dict[str, str]](
        success=True,
        request_id=req_id,
        correlation_id=corr_id,
        data={
            "status": "version_switched",
            "active_version": payload.version,
            "collection_name": active_col,
        },
    )
