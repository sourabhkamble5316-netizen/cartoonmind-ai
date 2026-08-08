"""BM25 Sparse Retriever Strategy.

Placeholder exact text keyword match candidates search strategy.
"""

import structlog

from cartoonmind.application.interfaces.search_engine import ISearchEngine
from cartoonmind.application.retrieval.filters import MetadataFilterCriteria
from cartoonmind.application.retrieval.retrieval_models import RetrievalCandidate

logger = structlog.get_logger()


class BM25Retriever(ISearchEngine):
    """Keyword search sparse candidate generation strategy matching exact texts."""

    async def retrieve(
        self, query: str, filters: MetadataFilterCriteria
    ) -> list[RetrievalCandidate]:
        """Runs sparse keyword search placeholder.

        Args:
            query: Input prompt string.
            filters: Structured metadata criteria rules.

        Returns:
            list[RetrievalCandidate]: Empty placeholder candidates array.
        """
        logger.debug(
            "BM25Retriever query matches sparse candidate extraction",
            query=query,
        )
        # Placeholder returns empty array, to be implemented via Local BM25 Adapters
        return []
