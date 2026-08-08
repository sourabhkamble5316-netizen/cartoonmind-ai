"""Input Moderator.

Scans user prompt input text for safety violations and blocked phrases.
"""

import structlog

from cartoonmind.application.guardrails.guardrails_models import SafetyEvaluation
from cartoonmind.application.guardrails.guardrails_policy import SafetyPolicy

logger = structlog.get_logger()


class InputModerator:
    """Moderator checking safety profiles on user prompts before LLM runs."""

    def __init__(self, policy: SafetyPolicy) -> None:
        """Initializes with safety policy configurations.

        Args:
            policy: Safety policy parameters.
        """
        self.policy = policy

    def moderate_input(self, text: str) -> SafetyEvaluation:
        """Checks prompt text against blocked keywords lists.

        Args:
            text: Raw user prompt string.

        Returns:
            SafetyEvaluation: Evaluation outcomes.
        """
        logger.debug("InputModerator scanning prompt", prompt_len=len(text))

        if not self.policy.enable_input_safety:
            return SafetyEvaluation(
                is_safe=True, reasoning="Input safety moderation disabled by policy."
            )

        flagged: list[str] = []
        normalized = text.lower()

        # Execute simple keyword-based scans matching blocked words
        for kw in self.policy.blocked_keywords:
            if kw in normalized:
                flagged.append(kw)

        is_safe = len(flagged) == 0
        toxicity = 0.95 if not is_safe else 0.02
        reasoning = (
            f"Flagged blocked terms: {flagged}"
            if flagged
            else "Input query is clean and safe."
        )

        logger.info(
            "InputModerator scan finished", is_safe=is_safe, flagged=len(flagged)
        )
        return SafetyEvaluation(
            is_safe=is_safe,
            flagged_keywords=flagged,
            toxicity_score=toxicity,
            reasoning=reasoning,
        )
