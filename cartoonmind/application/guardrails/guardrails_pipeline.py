"""Guardrails Pipeline.

Coordinates input/output safety moderation and cartoon topic filtering.
"""

import structlog

from cartoonmind.application.common import time_execution
from cartoonmind.application.guardrails.exceptions import (
    SafetyViolationError,
    TopicValidationError,
)
from cartoonmind.application.guardrails.guardrails_models import (
    GuardrailMetadata,
    GuardrailRequest,
    GuardrailResult,
    GuardrailStatistics,
    ModerationResult,
)
from cartoonmind.application.guardrails.input_moderator import InputModerator
from cartoonmind.application.guardrails.output_moderator import OutputModerator
from cartoonmind.application.guardrails.topic_filter import TopicFilter

logger = structlog.get_logger()


class GuardrailPipeline:
    """Manages sequential evaluation rules (moderation + topic filtering)."""

    def __init__(
        self,
        input_moderator: InputModerator,
        output_moderator: OutputModerator,
        topic_filter: TopicFilter,
    ) -> None:
        """Initializes with safety node dependencies.

        Args:
            input_moderator: Input content moderator.
            output_moderator: Output content moderator.
            topic_filter: Topic classifier.
        """
        self.input_moderator = input_moderator
        self.output_moderator = output_moderator
        self.topic_filter = topic_filter

    async def execute_pipeline(self, request: GuardrailRequest) -> GuardrailResult:
        """Executes verification rules, throwing exceptions on violations.

        Args:
            request: Active request content context.

        Returns:
            GuardrailResult: Evaluation statistics.

        Raises:
            SafetyViolationError: If blocked keywords are triggered.
            TopicValidationError: If query text falls out of cartoon scope.
        """
        logger.debug(
            "GuardrailPipeline initiating checks",
            stage=request.stage,
            text_len=len(request.text),
        )

        with time_execution() as timing:
            # 1. Moderation Check depending on execution stage
            if request.stage == "input_moderation":
                safety_eval = self.input_moderator.moderate_input(request.text)
                topic_eval = self.topic_filter.verify_topic(request.text)
            else:
                safety_eval = self.output_moderator.moderate_output(request.text)
                # Output text is assumed to be domain-aligned; verify topic
                # checks leniently
                topic_eval = self.topic_filter.verify_topic(request.text)

            is_allowed = safety_eval.is_safe and topic_eval.is_cartoon_related

            # Strict policy enforcement: throw exception if verification fails
            if not safety_eval.is_safe:
                raise SafetyViolationError(
                    f"Safety check rejected: {safety_eval.reasoning}"
                )
            if not topic_eval.is_cartoon_related:
                raise TopicValidationError(
                    f"Topic check rejected: {topic_eval.reasoning}"
                )

            moderation = ModerationResult(
                is_allowed=is_allowed, safety=safety_eval, topic=topic_eval
            )

        stats = GuardrailStatistics(
            execution_latency_seconds=timing["duration_seconds"],
            rules_checked=2,
            rules_flagged=0 if is_allowed else 1,
            cache_hit=False,
        )

        metadata = GuardrailMetadata(
            model_used="local_rule_moderator",
            statistics=stats,
        )

        return GuardrailResult(
            success=True,
            duration_seconds=timing["duration_seconds"],
            moderation=moderation,
            metadata=metadata,
        )
