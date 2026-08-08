"""Memory Pruner.

Applies retention thresholds, caps sizes, and filters duplicates from
memory collections.
"""

import hashlib
from datetime import datetime, timedelta

import structlog

from cartoonmind.application.memory.memory_models import MemoryItem
from cartoonmind.application.memory.memory_policy import PruningPolicy

logger = structlog.get_logger()


class MemoryPruner:
    """Enforces pruning limits policies to prevent context footprint blowups."""

    def __init__(self, policy: PruningPolicy) -> None:
        """Initializes with config constraints.

        Args:
            policy: Pruning parameters criteria settings.
        """
        self.policy = policy

    def prune_memories(self, items: list[MemoryItem]) -> list[MemoryItem]:
        """Crops candidate items lists to satisfy size/age parameters constraints.

        Args:
            items: Raw matched candidate memories.

        Returns:
            list[MemoryItem]: Cleaned candidate results.
        """
        logger.debug("MemoryPruner starting pruning pipeline", count=len(items))

        # 1. Remove duplicate items based on SHA256 checksums of normalized content
        filtered = items
        if self.policy.remove_duplicates:
            seen_hashes: set[str] = set()
            unique_items = []
            for item in filtered:
                content_key = item.content.strip().lower().encode("utf-8")
                content_hash = hashlib.sha256(content_key).hexdigest()
                if content_hash not in seen_hashes:
                    seen_hashes.add(content_hash)
                    unique_items.append(item)
            filtered = unique_items

        # 2. Filter out entries exceeding age constraints
        now = datetime.utcnow()
        cutoff_date = now - timedelta(days=self.policy.age_threshold_days)
        filtered = [m for m in filtered if m.created_at >= cutoff_date]

        # 3. Cap total count limits (assumes list is pre-sorted by rank score)
        if len(filtered) > self.policy.max_memories:
            logger.info(
                "MemoryPruner capping memories list length",
                current=len(filtered),
                max_limit=self.policy.max_memories,
            )
            filtered = filtered[: self.policy.max_memories]

        logger.info("MemoryPruner completed pruning sweeps", final_count=len(filtered))
        return filtered
