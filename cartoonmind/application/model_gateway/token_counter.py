"""Token Accounting Service.

Manages calculations of prompt/completion tokens, tracking session totals
and daily total metrics.
"""

import structlog

from cartoonmind.application.common import TokenUsage

logger = structlog.get_logger()


class TokenCounter:
    """Class managing running totals for session and daily token metrics."""

    def __init__(self) -> None:
        """Initializes internal counters."""
        self._session_usage = TokenUsage()
        self._daily_usage = TokenUsage()

    def record_usage(self, usage: TokenUsage) -> None:
        """Accumulates token usage details.

        Args:
            usage: Operation token stats.
        """
        self._session_usage.prompt_tokens += usage.prompt_tokens
        self._session_usage.completion_tokens += usage.completion_tokens
        self._session_usage.cached_tokens += usage.cached_tokens
        self._session_usage.total_tokens += usage.total_tokens

        self._daily_usage.prompt_tokens += usage.prompt_tokens
        self._daily_usage.completion_tokens += usage.completion_tokens
        self._daily_usage.cached_tokens += usage.cached_tokens
        self._daily_usage.total_tokens += usage.total_tokens

        logger.debug(
            "Accumulated token usage totals",
            op_total=usage.total_tokens,
            session_total=self._session_usage.total_tokens,
        )

    def get_session_totals(self) -> TokenUsage:
        """Retrieves session totals.

        Returns:
            TokenUsage: Accumulated session token counters.
        """
        return self._session_usage

    def get_daily_totals(self) -> TokenUsage:
        """Retrieves daily totals.

        Returns:
            TokenUsage: Accumulated daily token counters.
        """
        return self._daily_usage
