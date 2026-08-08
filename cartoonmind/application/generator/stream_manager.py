"""Streaming Manager.

Wraps and yields incremental generation outputs for SSE or WebSocket channels.
"""

import time
from collections.abc import Generator

import structlog

from cartoonmind.application.generator.generator_models import StreamingChunk

logger = structlog.get_logger()


class StreamManager:
    """Orchestrates streaming token chunks generation workflows."""

    def prepare_chunks(self, full_text: str) -> Generator[StreamingChunk]:
        """Splits response text string into incremental words stream.

        Args:
            full_text: Synthesized full answer text.

        Yields:
            StreamingChunk: Enveloped text chunk.
        """
        logger.debug(
            "StreamManager starting chunk partitioning", text_len=len(full_text)
        )

        words = full_text.split(" ")
        total = len(words)

        for idx, word in enumerate(words):
            spacing = " " if idx < total - 1 else ""
            yield StreamingChunk(
                chunk_text=f"{word}{spacing}",
                is_final=False,
                metrics={
                    "index": idx,
                    "total": total,
                    "timestamp": time.time(),
                },
            )

        # Final terminating chunk signaling stream end
        yield StreamingChunk(
            chunk_text="",
            is_final=True,
            metrics={
                "index": total,
                "total": total,
                "timestamp": time.time(),
                "done": True,
            },
        )
        logger.info("StreamManager finished yielding all chunks")
