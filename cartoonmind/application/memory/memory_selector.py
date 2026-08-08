"""Memory Selector.

Determines which memory types are required based on search keywords or intent.
"""

import structlog

from cartoonmind.application.memory.memory_models import MemoryQuery

logger = structlog.get_logger()


class MemorySelector:
    """Selects memory types list (e.g. working, semantic) matching user intent."""

    def select_memory_types(self, query: MemoryQuery) -> list[str]:
        """Examines text query parameters to select target memory scopes.

        Args:
            query: Current request query envelope details.

        Returns:
            list[str]: Selected target memory source strings list.
        """
        if query.memory_types:
            logger.debug(
                "MemorySelector using explicit query partitions config",
                types=query.memory_types,
            )
            return query.memory_types

        # Default working and short-term conversation context
        selected = ["working", "short_term"]
        text = (query.query_text or "").strip().lower()

        # Check for user preferences markers
        preference_triggers = (
            "like",
            "dislike",
            "prefer",
            "favorite",
            "my name",
            "love",
            "hate",
        )
        if any(keyword in text for keyword in preference_triggers):
            selected.append("user_preference")

        # Check for historical memory references
        history_triggers = (
            "remember",
            "recall",
            "past",
            "yesterday",
            "before",
            "last time",
            "told you",
        )
        if any(keyword in text for keyword in history_triggers):
            selected.append("semantic")

        logger.info("MemorySelector selected memory targets", selected_types=selected)
        return selected
