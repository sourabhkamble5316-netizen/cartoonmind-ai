"""Centralized creational factory building concrete repository instances."""

import structlog

from cartoonmind.infrastructure.database.postgres import PostgresConnectionManager
from cartoonmind.interfaces.repositories.memory_repository import MemoryRepository
from cartoonmind.interfaces.repositories.metadata_repository import MetadataRepository
from cartoonmind.interfaces.repositories.recommendation_repository import (
    RecommendationRepository,
)
from cartoonmind.interfaces.repositories.transcript_repository import (
    TranscriptRepository,
)

logger = structlog.get_logger()


class RepositoryFactory:
    """Factory compiling concrete adapter instances using shared connection pools."""

    def __init__(self, postgres_manager: PostgresConnectionManager) -> None:
        """Initializes with PostgreSQL pool manager.

        Args:
            postgres_manager: Connection pool manager instance.
        """
        self.postgres_manager = postgres_manager

    def create_metadata_repository(self) -> MetadataRepository:
        """Assembles MetadataRepository."""
        logger.debug("RepositoryFactory creating MetadataRepository")
        return MetadataRepository(self.postgres_manager)

    def create_memory_repository(self) -> MemoryRepository:
        """Assembles MemoryRepository."""
        logger.debug("RepositoryFactory creating MemoryRepository")
        return MemoryRepository(self.postgres_manager)

    def create_transcript_repository(self) -> TranscriptRepository:
        """Assembles TranscriptRepository."""
        logger.debug("RepositoryFactory creating TranscriptRepository")
        return TranscriptRepository(self.postgres_manager)

    def create_recommendation_repository(self) -> RecommendationRepository:
        """Assembles RecommendationRepository."""
        logger.debug("RepositoryFactory creating RecommendationRepository")
        return RecommendationRepository(self.postgres_manager)
