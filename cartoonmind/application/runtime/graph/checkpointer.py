"""LangGraph State Checkpointer Abstraction.

Defines the interface for saving, loading, and deleting state checkpoints.
"""

from abc import ABC, abstractmethod
from typing import Any


class IGraphCheckpointer(ABC):
    """Abstract interface contract representing state graph checkpointers."""

    @abstractmethod
    async def save_checkpoint(
        self, thread_id: str, checkpoint_id: str, state: dict[str, Any]
    ) -> None:
        """Saves active state checkpoint records.

        Args:
            thread_id: Unique conversational execution thread index.
            checkpoint_id: Checkpoint identifier.
            state: Serialized state dictionary.
        """
        pass

    @abstractmethod
    async def load_checkpoint(
        self, thread_id: str, checkpoint_id: str | None = None
    ) -> dict[str, Any] | None:
        """Loads targeted checkpoint records.

        Args:
            thread_id: Unique conversational execution thread index.
            checkpoint_id: Optional target checkpoint identifier.

        Returns:
            dict[str, Any]: Stored state updates, or None if missing.
        """
        pass

    @abstractmethod
    async def delete_checkpoint(self, thread_id: str, checkpoint_id: str) -> None:
        """Removes a specific checkpoint record from persistence storage.

        Args:
            thread_id: Unique conversational execution thread index.
            checkpoint_id: Checkpoint identifier.
        """
        pass
