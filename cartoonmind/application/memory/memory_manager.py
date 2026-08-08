"""Memory Manager.

Consolidated orchestrator coordinating selection, retrieval, ranking, summarization,
and pruning steps in the memory pipeline.
"""

import structlog

from cartoonmind.application.memory.memory_models import (
    MemoryItem,
    MemoryQuery,
    MemorySummary,
)
from cartoonmind.application.memory.memory_pruner import MemoryPruner
from cartoonmind.application.memory.memory_ranker import MemoryRanker
from cartoonmind.application.memory.memory_retriever import MemoryRetriever
from cartoonmind.application.memory.memory_selector import MemorySelector
from cartoonmind.application.memory.memory_summarizer import MemorySummarizer

logger = structlog.get_logger()


class MemoryManager:
    """Manager class executing sequential processing tasks within memory retrieval."""

    def __init__(
        self,
        selector: MemorySelector,
        retriever: MemoryRetriever,
        ranker: MemoryRanker,
        summarizer: MemorySummarizer,
        pruner: MemoryPruner,
    ) -> None:
        """Initializes dependencies.

        Args:
            selector: Intent-based memory types selector.
            retriever: Store candidates resolver.
            ranker: Candidate composite ranker.
            summarizer: Session histories summarizer.
            pruner: Payload size cropping tool.
        """
        self.selector = selector
        self.retriever = retriever
        self.ranker = ranker
        self.summarizer = summarizer
        self.pruner = pruner

    async def retrieve_memories(
        self, query: MemoryQuery
    ) -> tuple[list[MemoryItem], MemorySummary | None]:
        """Coordinates memory pipeline execution stages.

        Flow: Selection -> Retrieval -> Ranking -> Pruning -> Summary.

        Args:
            query: Input memory parameters.

        Returns:
            tuple: Scored/pruned items list and optional history summary.
        """
        # 1. Selection
        selected_types = self.selector.select_memory_types(query)
        if not selected_types:
            return [], None

        # 2. Retrieval
        candidates = await self.retriever.retrieve_candidates(query, selected_types)
        if not candidates:
            return [], None

        # 3. Ranking
        ranked_list = self.ranker.rank_memories(candidates)

        # 4. Pruning
        pruned_list = self.pruner.prune_memories(ranked_list)

        # 5. Summarization (exceeding trigger threshold)
        summary = None
        short_term_items = [m for m in pruned_list if m.memory_type == "short_term"]
        threshold = self.summarizer.policy.summary_trigger_threshold
        if short_term_items and len(short_term_items) >= threshold:
            summary = await self.summarizer.summarize_memories(short_term_items)

        return pruned_list, summary
