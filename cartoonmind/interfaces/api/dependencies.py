"""FastAPI Dependency Injection bindings.

Resolves application services and repository adapters from the container instance
registered in application state.
"""

from typing import Any, cast

from fastapi import Request

from cartoonmind.application.interfaces.background_jobs import IBackgroundJobManager
from cartoonmind.application.interfaces.database import IMetadataRepository
from cartoonmind.application.interfaces.rate_limiter import IRateLimiter
from cartoonmind.application.interfaces.vector_store import IVectorStore
from cartoonmind.application.retrieval.retrieval_service import RetrievalService
from cartoonmind.application.runtime.runtime import AIRuntime
from cartoonmind.infrastructure.container import Container


def get_container(request: Request) -> Container:
    """Retrieves the Dependency Injection container from FastAPI app state."""
    return cast(Container, request.app.state.container)


def get_ai_runtime(request: Request) -> AIRuntime:
    """Resolves the AI pipeline runtime."""
    container = get_container(request)
    return container.ai_runtime


def get_retrieval_service(request: Request) -> RetrievalService:
    """Resolves the hybrid search retrieval service."""
    container = get_container(request)
    return container.retrieval_service


def get_background_job_manager(request: Request) -> IBackgroundJobManager:
    """Resolves the background tasks manager port."""
    container = get_container(request)
    # The container registers IBackgroundJobManager as self.background_job_manager
    return container.background_job_manager


def get_metadata_repository(request: Request) -> IMetadataRepository:
    """Resolves the metadata query database interface."""
    container = get_container(request)
    return container.metadata_repository


def get_chroma_vector_store(request: Request) -> IVectorStore:
    """Resolves the active vector database engine adapter."""
    container = get_container(request)
    return container.chroma_vector_store


def get_rate_limiter(request: Request) -> IRateLimiter:
    """Resolves the active rate limiter engine."""
    container = get_container(request)
    return container.rate_limiter


async def get_optional_user(request: Request) -> dict[str, Any] | None:
    """Optional authentication abstraction dependency.

    Can be overridden in the future using FastAPI dependency overrides to enforce
    JWT or API key validations without changes to the router handlers.
    """
    # Default returns guest auth session details
    return {"user_id": "guest_user", "role": "anonymous"}


# Import typing helpers
