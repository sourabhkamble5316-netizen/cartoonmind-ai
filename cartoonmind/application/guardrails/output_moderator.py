"""Output Moderator.

Scans generated answer text for safety violations and blocked phrases before return.
"""

import structlog

from cartoonmind.application.guardrails.guardrails_models import SafetyEvaluation
from cartoonmind.application.guardrails.guardrails_policy import SafetyPolicy

logger = structlog.get_logger()


class OutputModerator:
    """Moderator checking safety profiles on generated outputs."""

    def __init__(self, policy: SafetyPolicy) -> None:
        """Initializes with safety policy configurations.

        Args:
            policy: Safety policy parameters.
        """
        self.policy = policy

    def moderate_output(self, text: str) -> SafetyEvaluation:
        """Checks output text against blocked keywords lists.

        Args:
            text: Synthesized answer string.

        Returns:
            SafetyEvaluation: Evaluation outcomes.
        """
        logger.debug("OutputModerator scanning text", text_len=len(text))

        if not self.policy.enable_output_safety:
            return SafetyEvaluation(
                is_safe=True, reasoning="Output safety moderation disabled by policy."
            )

        flagged: list[str] = []
        normalized = text.lower()

        # Execute simple keyword-based scans matching blocked words
        for kw in self.policy.blocked_keywords:
            if kw in normalized:
                flagged.append(kw)

        is_safe = len(flagged) == 0
        toxicity = 0.98 if not is_safe else 0.01
        reasoning = (
            f"Flagged blocked terms: {flagged}"
            if flagged
            else "Output response is clean and safe."
        )

        logger.info(
            "OutputModerator scan finished", is_safe=is_safe, flagged=len(flagged)
        )
        return SafetyEvaluation(
            is_safe=is_safe,
            flagged_keywords=flagged,
            toxicity_score=toxicity,
            reasoning=reasoning,
        )
