"""Generator Manager.

Coordinates the invocation of prompt building and generator pipelines.
"""

import structlog

from cartoonmind.application.generator.generator_models import (
    GenerationRequest,
    GeneratorResult,
)
from cartoonmind.application.generator.generator_pipeline import GeneratorPipeline

logger = structlog.get_logger()


class GeneratorManager:
    """Manager orchestrating pipeline operations for final answers synthesis."""

    def __init__(self, pipeline: GeneratorPipeline) -> None:
        """Initializes manager with the pipeline runner dependency.

        Args:
            pipeline: Pipeline runner instance.
        """
        self.pipeline = pipeline

    async def generate_response(self, request: GenerationRequest) -> GeneratorResult:
        """Invokes pipeline to synthesize responses.

        Args:
            request: Consolidated request context properties.

        Returns:
            GeneratorResult: Scored output answer context.
        """
        logger.debug("GeneratorManager executing generation requests")
        return await self.pipeline.execute_pipeline(request)


class GeneratorBuilder:
    pass
