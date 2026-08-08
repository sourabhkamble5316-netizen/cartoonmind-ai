"""Evaluation Manager.

Coordinates invocation tasks inside the evaluation pipeline execution thread.
"""

import structlog

from cartoonmind.application.evaluation.evaluation_models import (
    EvaluationRequest,
    EvaluationResult,
)
from cartoonmind.application.evaluation.evaluation_pipeline import EvaluationPipeline

logger = structlog.get_logger()


class EvaluationManager:
    """Manager class executing calculations requests against pipelines."""

    def __init__(self, pipeline: EvaluationPipeline) -> None:
        """Initializes manager.

        Args:
            pipeline: Pipeline runner instance.
        """
        self.pipeline = pipeline

    async def evaluate_run(self, request: EvaluationRequest) -> EvaluationResult:
        """Invokes pipeline check.

        Args:
            request: Consolidated check context properties.

        Returns:
            EvaluationResult: Evaluation outcome result.
        """
        logger.debug("EvaluationManager executing evaluate_run")
        return await self.pipeline.execute_pipeline(request)
