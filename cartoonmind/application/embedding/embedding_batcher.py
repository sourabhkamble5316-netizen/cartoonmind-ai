"""Embedding Batcher.

Slices text collections into configurable batch buckets, manages execution retries,
and reports progression metrics.
"""

import asyncio
from collections.abc import Awaitable, Callable
from typing import Any

import structlog

from cartoonmind.application.common import DEFAULT_BATCH_SIZE, DEFAULT_MAX_RETRIES
from cartoonmind.application.embedding.exceptions import BatchGenerationException

logger = structlog.get_logger()


class EmbeddingBatcher:
    """Batching orchestrator managing list slicing and flight retries."""

    def __init__(
        self,
        batch_size: int = DEFAULT_BATCH_SIZE,
        max_retries: int = DEFAULT_MAX_RETRIES,
    ) -> None:
        """Initializes batch parameters.

        Args:
            batch_size: Slicing count per API request.
            max_retries: Number of retry flights before giving up.
        """
        self.batch_size = batch_size
        self.max_retries = max_retries

    async def execute_batched(
        self,
        items: list[Any],
        process_fn: Callable[[list[Any]], Awaitable[list[Any]]],
    ) -> list[Any]:
        """Slices items and runs process callback asynchronously.

        Args:
            items: Input text records lists.
            process_fn: Async callable generating vectors.

        Returns:
            list[Any]: Compiled results list.

        Raises:
            BatchGenerationException: If retries are exceeded.
        """
        results: list[Any] = []
        total = len(items)

        logger.info(
            "Batcher initialization starting",
            total_items=total,
            batch_size=self.batch_size,
        )

        for i in range(0, total, self.batch_size):
            batch_slice = items[i : i + self.batch_size]
            attempts = 0

            while True:
                try:
                    logger.debug(
                        "Processing batch slot",
                        offset=i,
                        slice_size=len(batch_slice),
                    )
                    batch_results = await process_fn(batch_slice)
                    results.extend(batch_results)
                    break
                except Exception as e:
                    attempts += 1
                    logger.warning(
                        "Batch slot processing failed, retrying",
                        attempt=attempts,
                        max_retries=self.max_retries,
                        error=str(e),
                    )

                    if attempts >= self.max_retries:
                        raise BatchGenerationException(
                            f"Batch processing failed at index {i} after "
                            f"{self.max_retries} attempts."
                        ) from e

                    await asyncio.sleep(0.1 * (2 ** (attempts - 1)))

            progress = min(100.0, ((i + len(batch_slice)) / total) * 100)
            logger.info(
                "Batch pipeline progress status update",
                progress_percent=round(progress, 2),
                completed=(i + len(batch_slice)),
                total=total,
            )

        return results
