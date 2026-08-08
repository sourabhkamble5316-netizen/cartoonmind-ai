"""Abstract Database Repository interfaces (Ports).

Defines structural contracts for accessing relational video metadata
and conversation state memory.
"""

from abc import ABC, abstractmethod
from typing import Any

from cartoonmind.domain.models import (
    Channel,
    ChannelId,
    Conversation,
    MemoryRecord,
    SearchQuery,
    Video,
    VideoId,
)


class IMetadataRepository(ABC):
    """Abstract Port representing relational query operations for cartoon
    video metadata.
    """

    @abstractmethod
    async def get_by_id(self, video_id: VideoId) -> Video | None:
        """Retrieves a specific video record.

        Args:
            video_id: Unique Video domain identifier.

        Returns:
            Video: Domain video entity, or None if not found.
        """
        pass

    @abstractmethod
    async def search_videos(self, query: SearchQuery) -> list[Video]:
        """Searches videos by text matching.

        Args:
            query: The domain search query request.

        Returns:
            list[Video]: Matching domain video entities.
        """
        pass

    @abstractmethod
    async def filter_by_metadata(self, filters: dict[str, Any]) -> list[Video]:
        """Applies exact structured filters against properties.

        Args:
            filters: Key-value filters dictionary.

        Returns:
            list[Video]: Matching domain video entities.
        """
        pass

    @abstractmethod
    async def channel_lookup(self, channel_id: ChannelId) -> Channel | None:
        """Lookup channel metadata properties.

        Args:
            channel_id: Unique Channel domain identifier.

        Returns:
            Channel: Domain channel details, or None if not found.
        """
        pass

    @abstractmethod
    async def get_trending_videos(self, limit: int) -> list[Video]:
        """Retrieves the most viewed cartoon video records.

        Args:
            limit: Maximum number of records to return.

        Returns:
            list[Video]: Top viewed domain video entities.
        """

    @abstractmethod
    async def save_channel(self, channel: Channel) -> None:
        """Persists or updates a Channel record.

        Args:
            channel: Domain Channel object.
        """
        pass

    @abstractmethod
    async def save_video(self, video: Video) -> None:
        """Persists or updates a Video record.

        Args:
            video: Domain Video object.
        """
        pass


class IMemoryRepository(ABC):
    """Abstract Port representing database read/writes for short and
    long term memory.
    """

    @abstractmethod
    async def store_conversation(self, conversation: Conversation) -> None:
        """Saves active conversation state context.

        Args:
            conversation: Domain conversation thread.
        """
        pass

    @abstractmethod
    async def retrieve_conversation(self, conversation_id: str) -> Conversation | None:
        """Retrieves conversation dialogue messages thread.

        Args:
            conversation_id: Target conversation session key.

        Returns:
            Conversation: The stored thread, or None if not found.
        """
        pass

    @abstractmethod
    async def store_semantic_memory(self, record: MemoryRecord) -> None:
        """Saves long-term semantic user facts into memory database.

        Args:
            record: Context memory record.
        """
        pass

    @abstractmethod
    async def retrieve_semantic_memory(
        self, conversation_id: str, query: str, limit: int
    ) -> list[MemoryRecord]:
        """Retrieves relevant semantic user memory contexts.

        Args:
            conversation_id: Target conversation session key.
            query: Semantic query pattern string.
            limit: Maximum count matching logs to return.

        Returns:
            list[MemoryRecord]: Matching domain memory records.
        """
        pass
