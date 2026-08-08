"""Retrieval Strategy Interface.

Defines the contract interface that all search candidate generator strategies
must implement.
"""

from abc import ABC, abstractmethod

from cartoonmind.application.retrieval.filters import MetadataFilterCriteria
from cartoonmind.application.retrieval.retrieval_models import RetrievalCandidate


class IRetrievalStrategy(ABC):
    """Abstract Port representing search strategies generator pipelines."""

    @abstractmethod
    async def retrieve(
        self, query: str, filters: MetadataFilterCriteria
    ) -> list[RetrievalCandidate]:
        """Generates candidates list matching query and constraints.

        Args:
            query: Parsed query prompt.
            filters: Metadata query filter criteria.

        Returns:
            list[RetrievalCandidate]: Candidate matches.
        """
        pass
