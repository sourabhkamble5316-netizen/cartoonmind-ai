"""Generator Pipeline.

Coordinates prompt construction, ModelGateway calling, validation,
citations, and formatting.
"""

import structlog

from cartoonmind.application.common import time_execution
from cartoonmind.application.generator.citation_builder import CitationBuilder
from cartoonmind.application.generator.generator_models import (
    GeneratedAnswer,
    GenerationRequest,
    GeneratorMetadata,
    GeneratorResult,
    GeneratorStatistics,
)
from cartoonmind.application.generator.prompt_builder import PromptBuilder
from cartoonmind.application.generator.response_formatter import ResponseFormatter
from cartoonmind.application.generator.response_validator import ResponseValidator
from cartoonmind.application.interfaces.llm import IModelGateway
from cartoonmind.domain.models import ConversationMessage, ConversationRole

logger = structlog.get_logger()


class GeneratorPipeline:
    """Manages structural stages to generate answers from inputs context."""

    def __init__(
        self,
        model_gateway: IModelGateway,
        prompt_builder: PromptBuilder,
        validator: ResponseValidator,
        citation_builder: CitationBuilder,
        formatter: ResponseFormatter,
    ) -> None:
        """Initializes dependencies.

        Args:
            model_gateway: LLM provider gateway.
            prompt_builder: Structured prompt compiler.
            validator: Syntax checks validator.
            citation_builder: Reference citations creator.
            formatter: Formatter template.
        """
        self.model_gateway = model_gateway
        self.prompt_builder = prompt_builder
        self.validator = validator
        self.citation_builder = citation_builder
        self.formatter = formatter

    async def execute_pipeline(self, request: GenerationRequest) -> GeneratorResult:
        """Executes the pipeline stages.

        Flow: Prompt -> Invoke -> Validate -> Citation -> Format.

        Args:
            request: Active generation request configuration.

        Returns:
            GeneratorResult: Output model answer and metadata.
        """
        logger.debug("GeneratorPipeline executing generation flow")

        with time_execution() as timing:
            # 1. Build structured prompt
            prompt_ctx = self.prompt_builder.build_prompt(request)
            compiled_prompt = prompt_ctx.compile_text()

            # 2. Invoke model gateway interface
            messages = [
                ConversationMessage(
                    role=ConversationRole.SYSTEM, content=compiled_prompt
                ),
                ConversationMessage(role=ConversationRole.USER, content=request.query),
            ]

            # In a real run, temperature & limits will be loaded from policies
            completion = await self.model_gateway.generate_chat_completion(
                messages=messages,
                temperature=0.2,
            )
            raw_text = completion.content

            # 3. Validate raw output text
            self.validator.validate_response(raw_text)

            # 4. Extract references & compile citations
            citations = self.citation_builder.build_citations(raw_text, request)

            # 5. Format response into presentation layouts
            formatted_text = self.formatter.format_markdown(raw_text, citations)

            answer = GeneratedAnswer(
                raw_content=raw_text,
                formatted_content=formatted_text,
                citations=citations,
            )

        # Estimate tokens usages (roughly 4 chars per token)
        prompt_t = len(compiled_prompt) // 4
        comp_t = len(raw_text) // 4

        stats = GeneratorStatistics(
            prompt_tokens=prompt_t,
            completion_tokens=comp_t,
            latency_seconds=timing["duration_seconds"],
            cache_hit=False,
        )

        metadata = GeneratorMetadata(
            query=request.query,
            model_name="gemini-1.5-flash",
            statistics=stats,
        )

        return GeneratorResult(
            success=True,
            duration_seconds=timing["duration_seconds"],
            answer=answer,
            metadata=metadata,
        )
