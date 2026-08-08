"""Discovery Query Parser.

Parses natural language discovery search prompts into structured DiscoveryQuery objects.
Extensible for filters such as trending, classic, popular, minimum views, and duration.
"""

import re
from dataclasses import dataclass, field
from typing import Any


@dataclass
class DiscoveryQuery:
    """Structured search criteria representation."""

    search_term: str
    limit: int = 10
    min_views: int | None = None
    sort_by: str = "relevance"  # "views", "date", "relevance"
    filter_type: str | None = None  # "trending", "classic", "latest", "popular"
    franchise: str | None = None  # e.g., "Tom and Jerry", "Disney", "Looney Tunes"
    channel: str | None = None
    min_duration_seconds: int | None = None
    max_duration_seconds: int | None = None
    extra_filters: dict[str, Any] = field(default_factory=dict)


class DiscoveryQueryParser:
    """Centralized natural language discovery query parser."""

    FRANCHISES = ["Tom and Jerry", "Mickey Mouse", "Disney", "Looney Tunes", "SpongeBob", "Bugs Bunny", "Donald Duck"]

    def parse(self, prompt: str) -> DiscoveryQuery:
        """Parses a natural language query string into a structured DiscoveryQuery object.

        Args:
            prompt: User input search text string.

        Returns:
            DiscoveryQuery: Structured query object containing limits and filters.
        """
        clean = prompt.strip()
        if not clean:
            return DiscoveryQuery(search_term="cartoon english")

        limit = 10
        min_views = None
        sort_by = "relevance"
        filter_type = None
        franchise = None

        # 1. Extract numerical limit (e.g. "Top 15", "5 best")
        limit_match = re.search(r"\b(?:top|best|first)\s+(\d+)\b", clean, re.IGNORECASE)
        if limit_match:
            limit = min(50, max(1, int(limit_match.group(1))))

        # 2. Extract view count thresholds (e.g. "over 1.4 million views", "> 500k views")
        views_match = re.search(
            r"(?:over|>|more than)\s+(\d+(?:\.\d+)?)\s*(million|m|k|thousand)?\s*views",
            clean,
            re.IGNORECASE,
        )
        if views_match:
            val = float(views_match.group(1))
            unit = (views_match.group(2) or "").lower()
            if unit in ("million", "m"):
                min_views = int(val * 1_000_000)
            elif unit in ("k", "thousand"):
                min_views = int(val * 1_000)
            else:
                min_views = int(val)
            # View thresholds imply popularity ordering (not YouTube "trending" API).
            sort_by = "views"

        # 3. Detect sort order and intent flags
        lower_prompt = clean.lower()
        if "most viewed" in lower_prompt or "popular" in lower_prompt:
            sort_by = "views"
            filter_type = "popular"
        elif "trending" in lower_prompt:
            # yt-dlp search has no real-time trending feed; use view-based ordering.
            sort_by = "views"
            filter_type = "trending"
        elif "classic" in lower_prompt or "old" in lower_prompt:
            filter_type = "classic"
        elif "latest" in lower_prompt or "newest" in lower_prompt:
            sort_by = "date"
            filter_type = "latest"

        # 4. Extract franchise entity if present
        for f in self.FRANCHISES:
            if f.lower() in lower_prompt:
                franchise = f
                break

        # 5. Clean up search term by removing extracted command keywords
        search_term = clean
        search_term = re.sub(r"\b(?:top|best|first)\s+\d+\b", "", search_term, flags=re.IGNORECASE)
        search_term = re.sub(
            r"(?:over|>|more than)\s+\d+(?:\.\d+)?\s*(?:million|m|k|thousand)?\s*views",
            "",
            search_term,
            flags=re.IGNORECASE,
        )
        search_term = re.sub(r"\b(?:trending|most viewed|popular|classic|latest|newest)\b", "", search_term, flags=re.IGNORECASE)
        # Remove "top/best" when not paired with a number (e.g. "top Tom and Jerry videos").
        search_term = re.sub(
            r"\b(?:top|best|first)\b(?!\s+\d)",
            "",
            search_term,
            flags=re.IGNORECASE,
        )
        search_term = re.sub(r"\b(?:videos?|cartoons?|with)\b", "", search_term, flags=re.IGNORECASE)
        # Remove leading intent phrases like "show me", "find me", "get", "give me", "the"
        search_term = re.sub(
            r"^\s*(?:show\s+me|find\s+me?|give\s+me|get|find|show|search\s+for|look\s+for|the)\s+",
            "",
            search_term,
            flags=re.IGNORECASE,
        )
        search_term = re.sub(r"\s+", " ", search_term).strip()
        # Strip isolated stopwords left after cleanup (e.g. lone "the", "a", "me")
        search_term = re.sub(r"^\s*\b(?:the|a|an|me)\b\s*$", "", search_term, flags=re.IGNORECASE).strip()

        if not search_term:
            search_term = franchise or "cartoon english"
        elif franchise and franchise.lower() not in search_term.lower():
            search_term = f"{franchise} {search_term}".strip()

        return DiscoveryQuery(
            search_term=search_term,
            limit=limit,
            min_views=min_views,
            sort_by=sort_by,
            filter_type=filter_type,
            franchise=franchise,
        )
