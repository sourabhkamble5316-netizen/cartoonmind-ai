"""Concrete implementation of IVectorStore port using ChromaDB.

Exposes collection queries, upserts, atomic version switching, and multi-tenant
namespace prefix boundaries.
"""

import os
from typing import Any

import structlog

from cartoonmind.application.common.chroma_config import (
    COLLECTION_PREFIX,
    DEFAULT_VERSION,
    SCHEMA_VERSION,
    SIMILARITY_SPACE,
)
from cartoonmind.application.interfaces.vector_store import IVectorStore
from cartoonmind.infrastructure.database.chroma import ChromaConnectionManager

logger = structlog.get_logger()


class IncompatibleEmbeddingModelException(Exception):
    """Raised when query model does not match collection's model metadata."""

    pass


class IncompatibleSchemaVersionException(Exception):
    """Raised when collection schema version mismatch is detected."""

    pass


class ChromaVectorStore(IVectorStore):
    """ChromaDB implementation of the IVectorStore Port."""

    def __init__(
        self,
        connection_manager: ChromaConnectionManager,
        namespace: str = "",
        active_embedding_model: str = "text-embedding-004",
    ) -> None:
        """Initializes settings.

        Args:
            connection_manager: Persistent connection manager.
            namespace: Context environment namespace for multi-tenancy.
            active_embedding_model: Embedding model name.
        """
        self.connection_manager = connection_manager
        self.namespace = namespace.strip().lower()
        self.active_embedding_model = active_embedding_model

    def _get_active_version_file_path(self) -> str:
        """Determines path to version pointer file."""
        base_path = self.connection_manager.chroma_path
        prefix = f"{self.namespace}_" if self.namespace else ""
        return os.path.join(base_path, f"{prefix}active_version.txt")

    def _get_collection_prefix(self) -> str:
        """Determines prefix for collection name isolation."""
        prefix = f"{self.namespace}_" if self.namespace else ""
        return f"{prefix}{COLLECTION_PREFIX}"

    def get_collection_name_for_version(self, version: str) -> str:
        """Formats full collection identifier for version."""
        prefix = self._get_collection_prefix()
        return f"{prefix}_transcripts_{version}"

    async def get_active_version(self) -> str:
        """Gets active version string."""
        path = self._get_active_version_file_path()
        if not os.path.exists(path):
            return DEFAULT_VERSION

        try:
            with open(path, encoding="utf-8") as f:
                return f.read().strip()
        except Exception:
            return DEFAULT_VERSION

    async def get_active_collection_name(self) -> str:
        """Retrieves collection identifier for active version."""
        version = await self.get_active_version()
        return self.get_collection_name_for_version(version)

    async def set_active_version(self, version: str) -> None:
        """Atomically promotes a collection version.

        Verifies target collection exists and is healthy before switching pointer.
        """
        target_collection_name = self.get_collection_name_for_version(version)
        client = await self.connection_manager.get_client()

        try:
            # Ensure target versioned collection exists
            col = client.get_collection(name=target_collection_name)
            # Run simple query check
            col.count()
        except Exception as e:
            logger.error(
                "Proposed collection version is not healthy. Switch aborted.",
                version=version,
                collection=target_collection_name,
                error=str(e),
            )
            raise ValueError(
                f"Collection version '{version}' is not ready or healthy: {e}"
            ) from e

        path = self._get_active_version_file_path()
        tmp_path = f"{path}.tmp"

        # Ensure base path directory exists
        os.makedirs(os.path.dirname(path), exist_ok=True)

        try:
            with open(tmp_path, "w", encoding="utf-8") as f:
                f.write(version.strip())

            # Atomic rename (replace file atomically)
            os.replace(tmp_path, path)
            logger.info(
                "Collection version promoted successfully",
                version=version,
                file_pointer=path,
            )
        except Exception as e:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
            logger.error("Failed to write version file atomically", error=str(e))
            raise

    async def get_or_create_collection(
        self, name: str, metadata: dict[str, Any] | None = None
    ) -> Any:
        """Lazily opens or configures collection matching target name."""
        client = await self.connection_manager.get_client()

        # Build default metadata incorporating model compatibility parameters
        meta = {
            "hnsw:space": SIMILARITY_SPACE,
            "embedding_model": self.active_embedding_model,
            "schema_version": SCHEMA_VERSION,
        }
        if metadata:
            meta.update(metadata)

        # Chroma get_or_create_collection is synchronous
        collection = client.get_or_create_collection(name=name, metadata=meta)

        # Validate schema version compatibility
        col_meta = collection.metadata or {}
        indexed_schema = col_meta.get("schema_version")
        if indexed_schema and float(indexed_schema) > float(SCHEMA_VERSION):
            raise IncompatibleSchemaVersionException(
                f"Collection schema version '{indexed_schema}' is "
                f"incompatible with supported schema version '{SCHEMA_VERSION}'"
            )

        return collection

    async def upsert(
        self,
        collection_name: str,
        ids: list[str],
        embeddings: list[list[float]],
        documents: list[str],
        metadatas: list[dict[str, Any]] | None = None,
    ) -> None:
        """Upserts documents and their embeddings."""
        collection = await self.get_or_create_collection(collection_name)
        # Chroma upsert is synchronous
        collection.upsert(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas,
        )

    async def delete(self, collection_name: str, ids: list[str]) -> None:
        """Deletes items by ID."""
        client = await self.connection_manager.get_client()
        try:
            collection = client.get_collection(name=collection_name)
            collection.delete(ids=ids)
        except Exception:
            # Collection does not exist
            pass

    async def update(
        self,
        collection_name: str,
        ids: list[str],
        embeddings: list[list[float]] | None = None,
        documents: list[str] | None = None,
        metadatas: list[dict[str, Any]] | None = None,
    ) -> None:
        """Updates items by ID."""
        collection = await self.get_or_create_collection(collection_name)
        collection.update(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas,
        )

    async def query(
        self,
        collection_name: str,
        query_embeddings: list[list[float]],
        n_results: int = 5,
        where: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Queries nearest neighbor matches, validating model compatibility."""
        client = await self.connection_manager.get_client()
        try:
            collection = client.get_collection(name=collection_name)
        except Exception as e:
            logger.warning(
                "Chroma collection not found or uninitialized",
                collection_name=collection_name,
                error=str(e),
            )
            return {"ids": [[]], "distances": [[]], "metadatas": [[]], "documents": [[]]}

        # Validate embedding model compatibility
        meta = collection.metadata or {}
        indexed_model = meta.get("embedding_model")
        if indexed_model and indexed_model != self.active_embedding_model:
            raise IncompatibleEmbeddingModelException(
                f"Query model '{self.active_embedding_model}' does not "
                f"match collection model '{indexed_model}'."
            )

        res = collection.query(
            query_embeddings=query_embeddings,
            n_results=n_results,
            where=where,
        )
        return res  # type: ignore

    async def get(self, collection_name: str, ids: list[str]) -> dict[str, Any] | None:
        """Retrieves documents by ID from the store."""
        client = await self.connection_manager.get_client()
        try:
            collection = client.get_collection(name=collection_name)
            res = collection.get(ids=ids, include=["metadatas"])
            return res  # type: ignore
        except Exception:
            return None

    async def count(self, collection_name: str) -> int:
        """Returns document counts."""
        client = await self.connection_manager.get_client()
        try:
            collection = client.get_collection(name=collection_name)
            return int(collection.count())
        except Exception:
            return 0

    async def health(self) -> bool:
        """Validates database liveness, read/write accessibility, and metadata."""
        try:
            client = await self.connection_manager.get_client()
            if not isinstance(client.heartbeat(), int):
                return False

            col_name = await self.get_active_collection_name()
            collection = await self.get_or_create_collection(col_name)

            # Retrieve size
            collection.count()

            # Determine dimension dynamically to avoid mismatch
            from cartoonmind.config import settings

            model_name = (settings.EMBEDDING_MODEL or "gemini-embedding-001").lower()
            dim = 3072 if "gemini" in model_name else 768
            existing = collection.get(limit=1, include=["embeddings"])
            if existing is not None:
                embeddings = existing.get("embeddings")
                if embeddings is not None and len(embeddings) > 0:
                    dim = len(embeddings[0])

            # Execute lightweight read/write/delete probe
            probe_id = f"{self._get_collection_prefix()}_health_probe"
            collection.upsert(
                ids=[probe_id],
                embeddings=[[0.0] * dim],
                documents=["Readiness probe text payload"],
                metadatas=[{"probe": True}],
            )

            res = collection.get(ids=[probe_id])
            if not res or not res["ids"] or res["ids"][0] != probe_id:
                return False

            collection.delete(ids=[probe_id])
            return True
        except Exception as e:
            logger.warning("ChromaVectorStore health verification failed", error=str(e))
            return False

    async def close(self) -> None:
        """Releases client engine resources."""
        await self.connection_manager.shutdown()
