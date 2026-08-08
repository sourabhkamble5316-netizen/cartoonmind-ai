"""Concrete TranscriptChunker implementing IDocumentProcessor port.

Provides streaming chunking with timing boundary calculations.
"""

from collections.abc import AsyncGenerator
from typing import Any

import structlog

from cartoonmind.application.ingestion.ingestion_models import ChunkingStrategy
from cartoonmind.application.interfaces.document_processor import IDocumentProcessor
from cartoonmind.domain.models import (
    TimestampRange,
    TranscriptChunk,
    TranscriptChunkId,
    VideoId,
)

logger = structlog.get_logger()


class TranscriptChunker(IDocumentProcessor):
    """Document processor chunking transcripts into TranscriptChunk streams."""

    def __init__(
        self,
        default_chunk_size: int = 500,
        default_overlap: int = 50,
        default_strategy: ChunkingStrategy = ChunkingStrategy.SLIDING_WINDOW,
    ) -> None:
        """Initializes chunker parameters.

        Args:
            default_chunk_size: Default maximum character length per chunk.
            default_overlap: Default overlap character count between adjacent chunks.
            default_strategy: Default ChunkingStrategy policy.
        """
        self.default_chunk_size = default_chunk_size
        self.default_overlap = default_overlap
        self.default_strategy = default_strategy

    async def process_document(
        self,
        raw_content: Any,
        video_id: VideoId,
        options: dict[str, Any] | None = None,
    ) -> AsyncGenerator[TranscriptChunk]:
        """Asynchronously streams chunks from input snippet list.

        Args:
            raw_content: List of timestamp snippet dicts.
            video_id: Target Video domain identifier.
            options: Optional strategy, chunk_size, and overlap overrides.

        Yields:
            TranscriptChunk: Sequentially generated domain chunk objects.
        """
        if not raw_content or not isinstance(raw_content, list):
            return

        opts = options or {}
        chunk_size = int(opts.get("chunk_size", self.default_chunk_size))
        overlap = int(opts.get("overlap", self.default_overlap))
        strategy_raw = opts.get("strategy", self.default_strategy)

        if isinstance(strategy_raw, str):
            try:
                strategy = ChunkingStrategy(strategy_raw.upper())
            except ValueError:
                strategy = self.default_strategy
        else:
            strategy = strategy_raw

        logger.debug(
            "Starting transcript streaming chunking flight",
            video_id=video_id.value,
            strategy=strategy.value,
            chunk_size=chunk_size,
            overlap=overlap,
            snippets_count=len(raw_content),
        )

        chunk_index = 0
        current_text_parts: list[str] = []
        current_length = 0
        start_seconds: float | None = None
        end_seconds: float = 0.0

        for snippet in raw_content:
            text = str(snippet.get("text", "")).strip()
            if not text:
                continue

            snippet_start = float(snippet.get("start_seconds", 0.0))
            snippet_end = float(snippet.get("end_seconds", snippet_start + 1.0))

            if start_seconds is None:
                start_seconds = snippet_start

            current_text_parts.append(text)
            current_length += len(text) + 1  # include space character
            end_seconds = max(end_seconds, snippet_end)

            if current_length >= chunk_size:
                combined_text = " ".join(current_text_parts)
                chunk_id_val = f"{video_id.value}_chunk_{chunk_index}"

                yield TranscriptChunk(
                    id=TranscriptChunkId(value=chunk_id_val),
                    video_id=video_id,
                    text=combined_text,
                    timestamps=TimestampRange(
                        start_seconds=max(0.0, start_seconds),
                        end_seconds=max(start_seconds, end_seconds),
                    ),
                )

                chunk_index += 1

                # Calculate sliding window overlap
                if overlap > 0 and len(combined_text) > overlap:
                    overlap_text = combined_text[-overlap:]
                    current_text_parts = [overlap_text]
                    current_length = len(overlap_text)
                    start_seconds = snippet_start
                else:
                    current_text_parts = []
                    current_length = 0
                    start_seconds = None

        # Emit final remaining trailing chunk if non-empty
        if current_text_parts and start_seconds is not None:
            combined_text = " ".join(current_text_parts)
            chunk_id_val = f"{video_id.value}_chunk_{chunk_index}"

            yield TranscriptChunk(
                id=TranscriptChunkId(value=chunk_id_val),
                video_id=video_id,
                text=combined_text,
                timestamps=TimestampRange(
                    start_seconds=max(0.0, start_seconds),
                    end_seconds=max(start_seconds, end_seconds),
                ),
            )
