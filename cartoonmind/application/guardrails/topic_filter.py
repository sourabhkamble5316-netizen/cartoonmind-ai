"""Topic Filter.

Verifies user queries are cartoon-related or filters out off-topic questions.
"""

import structlog

from cartoonmind.application.guardrails.guardrails_models import TopicCheck
from cartoonmind.application.guardrails.guardrails_policy import TopicPolicy

logger = structlog.get_logger()


class TopicFilter:
    """Filters off-topic user queries using keyword classification heuristics."""

    def __init__(self, policy: TopicPolicy) -> None:
        """Initializes with topic classification options.

        Args:
            policy: Topic rules configs.
        """
        self.policy = policy

    def verify_topic(self, text: str) -> TopicCheck:
        """Evaluates whether text aligns with YouTube cartoon discovery.

        Args:
            text: Raw input query.

        Returns:
            TopicCheck: Classification outcomes.
        """
        logger.debug("TopicFilter executing verify", query=text)

        if not self.policy.strict_topic_filtering:
            return TopicCheck(
                is_cartoon_related=True,
                confidence_score=1.0,
                detected_topics=[],
                reasoning="Strict topic filtering disabled.",
            )

        normalized = text.lower()
        matched: list[str] = []

        for kw in self.policy.required_keywords:
            if kw in normalized:
                matched.append(kw)

        # Allow basic greetings and general assistant support queries
        conversational_triggers = ("hello", "hi", "hey", "help", "who are you")
        is_greet = any(trigger in normalized for trigger in conversational_triggers)

        is_related = len(matched) > 0 or is_greet
        confidence = 0.95 if is_related else 0.15

        is_cartoon_related = confidence >= self.policy.topic_confidence_threshold
        reasoning = (
            f"Detected cartoon references: {matched}"
            if is_cartoon_related
            else "Query is out of scope (not cartoon related)."
        )

        logger.info(
            "TopicFilter check completed",
            is_related=is_cartoon_related,
            confidence=confidence,
        )
        return TopicCheck(
            is_cartoon_related=is_cartoon_related,
            confidence_score=confidence,
            detected_topics=matched,
            reasoning=reasoning,
        )
