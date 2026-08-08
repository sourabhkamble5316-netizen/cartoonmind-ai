"""Generator Builder.

Creational builder assembling GeneratorService with all required pipeline nodes.
"""

import structlog

from cartoonmind.application.generator.citation_builder import CitationBuilder
from cartoonmind.application.generator.generator_cache import MemoryGeneratorCache
from cartoonmind.application.generator.generator_manager import GeneratorManager
from cartoonmind.application.generator.generator_pipeline import GeneratorPipeline
from cartoonmind.application.generator.generator_policy import GeneratorPolicy
from cartoonmind.application.generator.generator_service import GeneratorService
from cartoonmind.application.generator.prompt_builder import PromptBuilder
from cartoonmind.application.generator.response_formatter import ResponseFormatter
from cartoonmind.application.generator.response_validator import ResponseValidator
from cartoonmind.application.interfaces.llm import IModelGateway

logger = structlog.get_logger()


class GeneratorBuilder:
    """Builder assembling final response generator subsystems."""

    @staticmethod
    def build_service(
        model_gateway: IModelGateway, policy: GeneratorPolicy
    ) -> GeneratorService:
        """Assembles generator pipeline steps with injected Model Gateway adapter.

        Args:
            model_gateway: Injected gateway port.
            policy: Configured subsystem policies.

        Returns:
            GeneratorService: Assembled service coordinator.
        """
        logger.debug("GeneratorBuilder assembling service pipeline nodes")

        p_builder = PromptBuilder(policy=policy.prompt)
        validator = ResponseValidator(policy=policy.validation)
        c_builder = CitationBuilder()
        formatter = ResponseFormatter()

        pipeline = GeneratorPipeline(
            model_gateway=model_gateway,
            prompt_builder=p_builder,
            validator=validator,
            citation_builder=c_builder,
            formatter=formatter,
        )

        manager = GeneratorManager(pipeline=pipeline)
        cache = MemoryGeneratorCache()

        return GeneratorService(manager=manager, cache=cache)
