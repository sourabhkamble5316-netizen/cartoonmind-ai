"""Guardrails Manager.

Orchestrates the safety validation rules and checks on active requests.
"""

import structlog

from cartoonmind.application.guardrails.guardrails_models import (
    GuardrailRequest,
    GuardrailResult,
)
from cartoonmind.application.guardrails.guardrails_pipeline import GuardrailPipeline

logger = structlog.get_logger()


class GuardrailManager:
    """Manager class executing verification requests against pipelines."""

    def __init__(self, pipeline: GuardrailPipeline) -> None:
        """Initializes manager with the pipeline runner dependency.

        Args:
            pipeline: Pipeline runner instance.
        """
        self.pipeline = pipeline

    async def check_rules(self, request: GuardrailRequest) -> GuardrailResult:
        """Invokes pipeline validation steps.

        Args:
            request: Safety validation request parameters.

        Returns:
            GuardrailResult: Evaluation outcome result.
        """
        logger.debug("GuardrailManager executing check_rules")
        return await self.pipeline.execute_pipeline(request)
