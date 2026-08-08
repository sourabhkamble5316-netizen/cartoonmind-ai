"""Abstract Recommendation Repository interface (Port).

Defines the contract for fetching similar episodes and personalized collections.
"""

from abc import ABC, abstractmethod

from cartoonmind.domain.models import (
    Recommendation,
    UserPreference,
    Video,
    VideoId,
)


class IRecommendationRepository(ABC):
    """Abstract Port representing recommendation retrieval operations."""

    @abstractmethod
    async def get_similar_videos(
        self, video_id: VideoId, limit: int
    ) -> list[Recommendation]:
        """Retrieves videos content-wise similar to the source.

        Args:
            video_id: Source video identifier.
            limit: Maximum count to return.

        Returns:
            list[Recommendation]: Recommended connections matching source.
        """
        pass

    @abstractmethod
    async def get_personalized_recommendations(
        self, user_preferences: UserPreference, limit: int
    ) -> list[Recommendation]:
        """Retrieves personalized recommendations matching user preferences.

        Args:
            user_preferences: Domain user preferences settings.
            limit: Maximum count to return.

        Returns:
            list[Recommendation]: Recommended video items.
        """
        pass

    @abstractmethod
    async def get_continue_watching(
        self, conversation_id: str, limit: int
    ) -> list[Video]:
        """Retrieves videos the user started but did not finish in dialogue.

        Args:
            conversation_id: Target session key.
            limit: Maximum count to return.

        Returns:
            list[Video]: Interactive incomplete video list.
        """
        pass
