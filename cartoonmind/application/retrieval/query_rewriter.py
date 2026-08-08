"""Query Rewriter.

Placeholder for semantic and keyword expansion query rewriting.
"""

import structlog

logger = structlog.get_logger()


class QueryRewriter:
    """Prepares search inputs by rewriting terms to maximize semantic density.

    Placeholder for future ModelGateway completions rewriter.
    """

    async def rewrite(self, query: str) -> str:
        """Runs query rewrite placeholder.

        Args:
            query: Raw query text.

        Returns:
            str: Input query text unchanged.
        """
        logger.debug("QueryRewriter running placeholder check", query=query)
        # Placeholder returns input unchanged
        return query
