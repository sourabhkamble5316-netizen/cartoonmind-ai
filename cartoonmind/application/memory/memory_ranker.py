"""Memory Ranker.

Ranks memory items based on recency, relevance, and importance scores.
"""

import structlog

from cartoonmind.application.memory.memory_models import MemoryItem
from cartoonmind.application.memory.memory_policy import RankingPolicy

logger = structlog.get_logger()


class MemoryRanker:
    """Scores candidate memories using a composite weighted equation."""

    def __init__(self, policy: RankingPolicy) -> None:
        """Initializes with ranking configs.

        Args:
            policy: Configuration weight metrics coefficients.
        """
        self.policy = policy

    def rank_memories(self, items: list[MemoryItem]) -> list[MemoryItem]:
        """Calculates composite scores and sorts items descending.

        Args:
            items: Candidate memories list.

        Returns:
            list[MemoryItem]: Sorted items.
        """
        logger.debug("MemoryRanker scoring candidates", count=len(items))

        ranked: list[MemoryItem] = []
        for item in items:
            # Composite Score: (w_rec * rec) + (w_rel * rel) + (w_imp * imp)
            score = (
                self.policy.recency_weight * item.recency
                + self.policy.relevance_weight * item.relevance
                + self.policy.importance_weight * item.importance
            )
            copied = item.model_copy()
            copied.composite_score = score
            ranked.append(copied)

        # Sort descending by composite score
        ranked.sort(key=lambda x: x.composite_score, reverse=True)

        logger.info(
            "MemoryRanker scoring checks completed",
            highest_score=(ranked[0].composite_score if ranked else 0.0),
        )
        return ranked
