"""Abstract Vector Store Interface (Port).

Defines the contract for interacting with semantic vector search databases.
"""

from abc import ABC, abstractmethod
from typing import Any


class IVectorStore(ABC):
    """Abstract application port for vector search engines."""

    @abstractmethod
    async def upsert(
        self,
        collection_name: str,
        ids: list[str],
        embeddings: list[list[float]],
        documents: list[str],
        metadatas: list[dict[str, Any]] | None = None,
    ) -> None:
        """Upserts documents and their embeddings into the store."""
        pass

    @abstractmethod
    async def delete(self, collection_name: str, ids: list[str]) -> None:
        """Deletes specified documents from the store by ID."""
        pass

    @abstractmethod
    async def update(
        self,
        collection_name: str,
        ids: list[str],
        embeddings: list[list[float]] | None = None,
        documents: list[str] | None = None,
        metadatas: list[dict[str, Any]] | None = None,
    ) -> None:
        """Updates existing documents/embeddings in the store."""
        pass

    @abstractmethod
    async def query(
        self,
        collection_name: str,
        query_embeddings: list[list[float]],
        n_results: int = 5,
        where: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Queries the store for nearest neighbor matches."""
        pass

    @abstractmethod
    async def count(self, collection_name: str) -> int:
        """Returns the total number of documents in the collection."""
        pass

    @abstractmethod
    async def get_or_create_collection(
        self, name: str, metadata: dict[str, Any] | None = None
    ) -> Any:
        """Initializes or retrieves a collection with optional metadata."""
        pass

    @abstractmethod
    async def get_active_version(self) -> str:
        """Retrieves the active collection version (e.g. 'v1')."""
        pass

    @abstractmethod
    async def set_active_version(self, version: str) -> None:
        """Atomically promotes a collection version to active status."""
        pass

    @abstractmethod
    async def get(self, collection_name: str, ids: list[str]) -> dict[str, Any] | None:
        """Retrieves documents by ID from the store."""
        pass

    @abstractmethod
    async def get_active_collection_name(self) -> str:
        """Retrieves collection identifier for active version."""
        pass

    @abstractmethod
    async def health(self) -> bool:
        """Validates database liveness, readiness, and connectivity."""
        pass

    @abstractmethod
    async def close(self) -> None:
        """Releases underlying connection and transport resources."""
        pass
