import time
import uuid
from typing import Any

import structlog
from fastapi import APIRouter, Depends, Request, Response

from cartoonmind.config import settings
from cartoonmind.infrastructure.container import Container
from cartoonmind.interfaces.api.dependencies import get_container
from cartoonmind.interfaces.api.response_models import ApiResponse

router = APIRouter()
logger = structlog.get_logger()

# In-memory diagnostic cache for expensive external health probes
_health_cache: dict[str, Any] = {}
_last_cache_time: float = 0.0


@router.get("/live", response_model=ApiResponse[dict[str, str]])
async def live_endpoint(request: Request) -> Any:
    """Lightweight liveness probe checking ASGI application event loop viability.
    
    Target latency: <5ms. No DB, Redis, Chroma, or external calls.
    """
    req_id = getattr(request.state, "request_id", None) or str(uuid.uuid4())
    corr_id = getattr(request.state, "correlation_id", None) or str(uuid.uuid4())

    return ApiResponse[dict[str, str]](
        success=True,
        request_id=req_id,
        correlation_id=corr_id,
        data={"status": "alive"},
    )


@router.get("/ready", response_model=ApiResponse[dict[str, str]])
async def ready_endpoint(
    request: Request,
    response: Response,
    container: Container = Depends(get_container),
) -> Any:
    """Readiness probe checking connection status of local database storage adapters only.
    
    Target latency: <20ms. No external network pings.
    """
    req_id = getattr(request.state, "request_id", None) or str(uuid.uuid4())
    corr_id = getattr(request.state, "correlation_id", None) or str(uuid.uuid4())

    start_time = time.time()

    postgres_healthy = await container.postgres_manager.check_health()
    redis_healthy = await container.redis_manager.check_health()
    chroma_healthy = await container.chroma_vector_store.health()

    ready = postgres_healthy and redis_healthy and chroma_healthy
    if not ready:
        response.status_code = 503

    status_data = {
        "postgres": "healthy" if postgres_healthy else "unhealthy",
        "redis": "healthy" if redis_healthy else "unhealthy",
        "chromadb": "healthy" if chroma_healthy else "unhealthy",
    }

    elapsed_ms = (time.time() - start_time) * 1000
    logger.info(
        "Readiness probe executed",
        status="ready" if ready else "not_ready",
        duration_ms=elapsed_ms,
        request_id=req_id,
    )

    return ApiResponse[dict[str, str]](
        success=True,
        request_id=req_id,
        correlation_id=corr_id,
        data={"status": "ready" if ready else "not_ready"},
        metadata=status_data,
    )


@router.get("/health", response_model=ApiResponse[dict[str, Any]])
async def health_endpoint(
    request: Request,
    response: Response,
    container: Container = Depends(get_container),
) -> Any:
    """Comprehensive readiness probe verifying databases, AI providers, and runtimes.
    
    External provider health checks (Google LLM & Embedding) are cached using
    HEALTH_CACHE_TTL (default 60s) to prevent latency spikes and rate limits.
    """
    global _health_cache, _last_cache_time
    req_id = getattr(request.state, "request_id", None) or str(uuid.uuid4())
    corr_id = getattr(request.state, "correlation_id", None) or str(uuid.uuid4())
    now = time.time()
    ttl = getattr(settings, "HEALTH_CACHE_TTL", 60)

    # 1. Database Health checks (Local & fast)
    postgres_healthy = await container.postgres_manager.check_health()
    redis_healthy = await container.redis_manager.check_health()
    chroma_healthy = await container.chroma_vector_store.health()

    # 2. External AI provider health checks (Cached with TTL)
    if not _health_cache or (now - _last_cache_time) > ttl:
        google_llm_provider = container.model_gateway.registry.get("google")
        google_llm_healthy = False
        if google_llm_provider and hasattr(google_llm_provider, "health"):
            google_llm_healthy = await google_llm_provider.health()

        google_emb_provider = container.embedding_service.registry.get("google")
        google_emb_healthy = False
        if google_emb_provider and hasattr(google_emb_provider, "health"):
            google_emb_healthy = await google_emb_provider.health()

        _health_cache = {
            "google_llm": google_llm_healthy,
            "google_embedding": google_emb_healthy,
        }
        _last_cache_time = now
    else:
        google_llm_healthy = _health_cache.get("google_llm", True)
        google_emb_healthy = _health_cache.get("google_embedding", True)

    # 3. Runtime & Repository Layer validation checks
    runtime_ready = container.ai_runtime is not None
    repositories_ready = container.metadata_repository is not None

    all_healthy = (
        postgres_healthy
        and redis_healthy
        and chroma_healthy
        and google_llm_healthy
        and google_emb_healthy
        and runtime_ready
        and repositories_ready
    )

    if not all_healthy:
        response.status_code = 503

    status_dict = {
        "postgres": "healthy" if postgres_healthy else "unhealthy",
        "redis": "healthy" if redis_healthy else "unhealthy",
        "chromadb": "healthy" if chroma_healthy else "unhealthy",
        "google_llm": "healthy" if google_llm_healthy else "unhealthy",
        "google_embedding": "healthy" if google_emb_healthy else "unhealthy",
        "runtime": "healthy" if runtime_ready else "unhealthy",
        "repository_layer": "healthy" if repositories_ready else "unhealthy",
    }

    return ApiResponse[dict[str, Any]](
        success=True,
        request_id=req_id,
        correlation_id=corr_id,
        data={
            "status": "healthy" if all_healthy else "unhealthy",
            "services": status_dict,
        },
    )
