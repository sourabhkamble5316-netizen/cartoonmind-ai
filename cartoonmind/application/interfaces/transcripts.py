"""Abstract Transcript Repository interface (Port).

Defines the contract for retrieving transcript text segments and timing coordinates.
"""

from abc import ABC, abstractmethod

from cartoonmind.domain.models import (
    Transcript,
    TranscriptChunk,
    TranscriptChunkId,
    VideoId,
)


class ITranscriptRepository(ABC):
    """Abstract Port representing retrieval operations for video transcript
    structures.
    """

    @abstractmethod
    async def get_transcript(self, video_id: VideoId) -> Transcript | None:
        """Retrieves full transcript collection for a video.

        Args:
            video_id: Domain video identifier.

        Returns:
            Transcript: Domain transcript object containing all chunks, or None.
        """
        pass

    @abstractmethod
    async def get_transcript_chunks(self, video_id: VideoId) -> list[TranscriptChunk]:
        """Retrieves unstructured raw transcript chunks for a video.

        Args:
            video_id: Domain video identifier.

        Returns:
            list[TranscriptChunk]: Domain transcript chunks.
        """
        pass

    @abstractmethod
    async def parent_child_retrieval(
        self, chunk_id: TranscriptChunkId
    ) -> list[TranscriptChunk]:
        """Expands matching search chunks to fetch surrounding context chunks.

        Used to prevent context starvation in LLM synthesis.

        Args:
            chunk_id: Domain transcript chunk identifier.

        Returns:
            list[TranscriptChunk]: Set of parent-expanded surrounding chunks.
        """
        pass

    @abstractmethod
    async def timestamp_lookup(
        self, video_id: VideoId, seconds: float
    ) -> TranscriptChunk | None:
        """Retrieves specific transcript segment containing timeline offsets.

        Args:
            video_id: Domain video identifier.
            seconds: Numeric timeline duration offset.

        Returns:
            TranscriptChunk: Matched chunk entity, or None.
        """
        pass

    @abstractmethod
    async def save_transcript(self, transcript: Transcript) -> None:
        """Persists or updates all transcript chunks for a video.

        Args:
            transcript: Domain Transcript object containing chunks.
        """
        pass
