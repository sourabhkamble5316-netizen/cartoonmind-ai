"""Metadata Retriever Strategy.

Placeholder metadata candidate retriever matching database columns.
"""

import structlog

from cartoonmind.application.retrieval.filters import MetadataFilterCriteria
from cartoonmind.application.retrieval.retrieval_models import RetrievalCandidate
from cartoonmind.application.retrieval.retrieval_strategy import IRetrievalStrategy

logger = structlog.get_logger()


class MetadataRetriever(IRetrievalStrategy):
    """Metadata-based candidate search strategy matching relational columns."""

    async def retrieve(
        self, query: str, filters: MetadataFilterCriteria
    ) -> list[RetrievalCandidate]:
        """Runs metadata relational queries placeholder.

        Args:
            query: Input prompt string.
            filters: Structured metadata criteria rules.

        Returns:
            list[RetrievalCandidate]: Empty placeholder candidates array.
        """
        logger.debug(
            "MetadataRetriever filtering criteria candidates",
            query=query,
            filters=filters.model_dump(),
        )
        # To be implemented via Postgres Repository Adapters
        return []
