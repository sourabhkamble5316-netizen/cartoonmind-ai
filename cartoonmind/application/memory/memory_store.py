"""Memory Store Interfaces and Local Implementation.

Defines the IMemoryStore interface and MemoryMemoryStore local testing implementation.
"""

from abc import ABC, abstractmethod

import structlog

from cartoonmind.application.memory.memory_models import MemoryItem, MemorySummary

logger = structlog.get_logger()


class IMemoryStore(ABC):
    """Abstract interface contract representing persistent memory storage layers."""

    @abstractmethod
    async def get_session_memories(
        self, session_id: str, memory_types: list[str]
    ) -> list[MemoryItem]:
        """Loads memories stored for a specific conversation session.

        Args:
            session_id: Target session identifier.
            memory_types: Selected memory categories filter list.

        Returns:
            list[MemoryItem]: Set of candidate memories.
        """
        pass

    @abstractmethod
    async def get_semantic_memories(
        self, user_id: str, query: str, limit: int
    ) -> list[MemoryItem]:
        """Loads semantic vector memories matching a query.

        Args:
            user_id: Active user identifier.
            query: User text query.
            limit: Maximum retrieved candidate items count.

        Returns:
            list[MemoryItem]: Semantic memories.
        """
        pass

    @abstractmethod
    async def save_memory(self, item: MemoryItem) -> None:
        """Saves a memory record.

        Args:
            item: The MemoryItem model to save.
        """
        pass

    @abstractmethod
    async def get_session_summary(self, session_id: str) -> MemorySummary | None:
        """Loads chat history summary.

        Args:
            session_id: Target session identifier.

        Returns:
            MemorySummary: Stored summary, or None.
        """
        pass

    @abstractmethod
    async def save_session_summary(
        self, session_id: str, summary: MemorySummary
    ) -> None:
        """Stores chat history summary.

        Args:
            session_id: Target session.
            summary: Summary model data.
        """
        pass


class MemoryMemoryStore(IMemoryStore):
    """In-memory persistent store implementation for testing."""

    def __init__(self) -> None:
        """Initializes internal structures."""
        self._memories: list[MemoryItem] = []
        self._summaries: dict[str, MemorySummary] = {}

    async def get_session_memories(
        self, session_id: str, memory_types: list[str]
    ) -> list[MemoryItem]:
        """Loads matching local session memories list."""
        logger.debug("MemoryMemoryStore fetching session memories", session=session_id)
        return [
            m
            for m in self._memories
            if m.session_id == session_id and m.memory_type in memory_types
        ]

    async def get_semantic_memories(
        self, user_id: str, query: str, limit: int
    ) -> list[MemoryItem]:
        """Loads local semantic preferences. Mock matches user_id."""
        logger.debug(
            "MemoryMemoryStore semantic memories lookup",
            user=user_id,
            query=query,
        )
        return [
            m
            for m in self._memories
            if m.user_id == user_id and m.memory_type == "semantic"
        ][:limit]

    async def save_memory(self, item: MemoryItem) -> None:
        """Appends memory to local storage array."""
        self._memories.append(item)
        logger.debug("MemoryMemoryStore saved item", item_id=item.memory_id)

    async def get_session_summary(self, session_id: str) -> MemorySummary | None:
        """Fetches stored summary matching session."""
        return self._summaries.get(session_id)

    async def save_session_summary(
        self, session_id: str, summary: MemorySummary
    ) -> None:
        """Caches summary in local map."""
        self._summaries[session_id] = summary
        logger.debug("MemoryMemoryStore summary updated", session=session_id)
