"""FastAPI Router registry packaging API v1 routes.

Exposes a unified APIRouter containing Chat, Search, Videos, Recommendations,
Jobs, Health, and Admin controllers.
"""

from fastapi import APIRouter

from cartoonmind.interfaces.api.routers.admin import router as admin_router
from cartoonmind.interfaces.api.routers.analytics import router as analytics_router
from cartoonmind.interfaces.api.routers.chat import router as chat_router
from cartoonmind.interfaces.api.routers.health import router as health_router
from cartoonmind.interfaces.api.routers.ingest import router as ingest_router
from cartoonmind.interfaces.api.routers.jobs import router as jobs_router
from cartoonmind.interfaces.api.routers.recommendations import (
    router as recommendations_router,
)
from cartoonmind.interfaces.api.routers.search import router as search_router
from cartoonmind.interfaces.api.routers.videos import router as videos_router

# Core version 1 APIRouter prefix
router = APIRouter()
v1_router = APIRouter(prefix="/api/v1")

# Map sub-routers with explicit OpenAPI tags
v1_router.include_router(chat_router, tags=["Chat"])
v1_router.include_router(search_router, tags=["Search"])
v1_router.include_router(ingest_router, tags=["Ingestion"])
v1_router.include_router(jobs_router, tags=["Jobs"])
v1_router.include_router(videos_router, tags=["Videos"])
v1_router.include_router(recommendations_router, tags=["Recommendations"])
v1_router.include_router(analytics_router, tags=["Analytics"])
v1_router.include_router(admin_router, tags=["Admin"])
v1_router.include_router(health_router, tags=["Health"])

# Register v1 router and root health checks
router.include_router(v1_router)
router.include_router(health_router, tags=["Health"])
