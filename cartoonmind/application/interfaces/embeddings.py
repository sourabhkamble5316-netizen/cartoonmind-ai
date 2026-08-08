"""Abstract Embedding Service interface (Port).

Defines the contract for transforming queries and document chunks into vector floats.
"""

from abc import ABC, abstractmethod


class IEmbeddingService(ABC):
    """Abstract Port representing text vector embeddings generators."""

    @abstractmethod
    async def embed_query(self, query: str) -> list[float]:
        """Generates coordinate vector float list for a single text query.

        Args:
            query: Input query phrase string.

        Returns:
            list[float]: Generated vector list.
        """
        pass

    @abstractmethod
    async def embed_documents(self, documents: list[str]) -> list[list[float]]:
        """Generates list of coordinate vectors for document chunks list.

        Args:
            documents: List of text files/chunks to process.

        Returns:
            list[list[float]]: List of float vectors.
        """
        pass

    @abstractmethod
    async def batch_embeddings(
        self, documents: list[str], batch_size: int = 100
    ) -> list[list[float]]:
        """Safely divides documents into smaller subsets to run batch generation.

        Handles API rate limit safety.

        Args:
            documents: List of text files/chunks to process.
            batch_size: Maximum items processed in a single API flight call.

        Returns:
            list[list[float]]: Combined list of float vectors.
        """
        pass
