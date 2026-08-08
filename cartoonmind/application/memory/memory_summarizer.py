"""Memory Summarizer.

Provides summarization hooks to compress conversation histories.
"""

import structlog

from cartoonmind.application.memory.memory_models import MemoryItem, MemorySummary
from cartoonmind.application.memory.memory_policy import SummarizationPolicy

logger = structlog.get_logger()


class MemorySummarizer:
    """Orchestrates summary generations (preparing for future ModelGateway
    integrations).
    """

    def __init__(self, policy: SummarizationPolicy) -> None:
        """Initializes with policy configurations settings.

        Args:
            policy: Summarization settings rules.
        """
        self.policy = policy

    async def summarize_memories(self, memories: list[MemoryItem]) -> MemorySummary:
        """Aggregates memory contents list into a single paragraph summary.

        Args:
            memories: List of candidate memories.

        Returns:
            MemorySummary: Stored summary text and tokens metric estimation.
        """
        logger.debug(
            "MemorySummarizer summarizing conversation history",
            count=len(memories),
        )

        # Future integration will invoke the ModelGateway summarizer prompts builder.
        # For now, return a placeholder mapping of the top items contents.
        top_items = memories[:3]
        summary_lines = [f"- {m.content}" for m in top_items]
        placeholder_summary = (
            "Conversation History Summary (Mock Placeholder):\n"
            + "\n".join(summary_lines)
        )

        if len(memories) > 3:
            placeholder_summary += (
                f"\n(and {len(memories) - 3} older entries summarized)"
            )

        return MemorySummary(
            summary_text=placeholder_summary,
            token_usage_estimate=len(placeholder_summary) // 4,
        )
