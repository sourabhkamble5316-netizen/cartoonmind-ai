"""ChromaDB connection manager.

Provides an asynchronous wrapper around the local disk-persistent ChromaDB client
to support vector embeddings indexing.
"""

import asyncio
from typing import Any, Optional

import chromadb
import structlog
from chromadb.config import Settings as ChromaSettings

logger = structlog.get_logger()


class ChromaConnectionManager:
    """Singleton manager for ChromaDB Persistent Client.

    Configures local directory vector search instances lazily.
    """

    _instance: Optional["ChromaConnectionManager"] = None
    _lock = asyncio.Lock()
    _initialized = False

    def __new__(cls, *args: Any, **kwargs: Any) -> "ChromaConnectionManager":
        """Ensures a single class instance exists."""
        if not cls._instance:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, chroma_path: str) -> None:
        """Initializes connection parameters.

        Args:
            chroma_path: Absolute directory target for local storage.
        """
        if hasattr(self, "_initialized") and self._initialized:
            return
        self.chroma_path = chroma_path
        self.client: Any | None = None
        self._initialized = True

    def initialize(self) -> None:
        """Lazily builds the ChromaDB client (HttpClient or PersistentClient)."""
        if self.client is not None:
            return

        import os

        chroma_host = os.getenv("CHROMA_HOST")
        chroma_port = int(os.getenv("CHROMA_PORT", "8000"))

        if chroma_host:
            logger.info(
                "Initializing ChromaDB HttpClient remote vector engine",
                host=chroma_host,
                port=chroma_port,
            )
            self.client = chromadb.HttpClient(
                host=chroma_host,
                port=chroma_port,
                settings=ChromaSettings(anonymized_telemetry=False),
            )
        else:
            logger.info(
                "Initializing ChromaDB persistent vector engine",
                storage_path=self.chroma_path,
            )
            self.client = chromadb.PersistentClient(
                path=self.chroma_path,
                settings=ChromaSettings(anonymized_telemetry=False),
            )

    async def get_client(self) -> Any:
        """Exposes the active ChromaDB client instance.

        Returns:
            PersistentClient: Configured ChromaDB client.
        """
        self.initialize()
        if self.client is None:
            raise RuntimeError("ChromaDB client is not initialized.")
        return self.client

    async def check_health(self) -> bool:
        """Validates database engine responsiveness via heartbeat test.

        Returns:
            bool: True if server/engine returns a timestamp, False otherwise.
        """
        try:
            self.initialize()
            if self.client is None:
                return False

            heartbeat_ts = self.client.heartbeat()
            return isinstance(heartbeat_ts, int)
        except Exception as e:
            logger.error(
                "ChromaDB health check probe failed",
                error=str(e),
            )
            return False

    async def shutdown(self) -> None:
        """Gracefully disposes references to ChromaDB client."""
        if self.client is not None:
            logger.info("Disposing references to ChromaDB engine...")
            self.client = None
            logger.info("ChromaDB client reference cleared.")
