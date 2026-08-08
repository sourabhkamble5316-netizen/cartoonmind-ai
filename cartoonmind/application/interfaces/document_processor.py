"""Abstract Document Processor interface (Port).

Defines the contract for parsing raw documents (transcripts, PDFs, Markdown) into
streaming chunk generators.
"""

from abc import ABC, abstractmethod
from collections.abc import AsyncGenerator
from typing import Any

from cartoonmind.domain.models import TranscriptChunk, VideoId


class IDocumentProcessor(ABC):
    """Abstract Port for streaming document chunking processors."""

    @abstractmethod
    def process_document(
        self,
        raw_content: Any,
        video_id: VideoId,
        options: dict[str, Any] | None = None,
    ) -> AsyncGenerator[TranscriptChunk]:
        """Asynchronously streams chunks from input content.

        Args:
            raw_content: Raw source document/transcript content.
            video_id: Target Video domain identifier.
            options: Optional chunking parameters (strategy, size, overlap).

        Yields:
            TranscriptChunk: Generated domain chunk objects sequentially.
        """
        pass
