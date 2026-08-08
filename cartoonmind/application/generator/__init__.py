"""Generator Node Subsystem Package.

Exposes response generator coordinators, policies, cache layers, prompts, and mappers.
"""

from cartoonmind.application.generator.citation_builder import CitationBuilder
from cartoonmind.application.generator.exceptions import (
    CitationError,
    GeneratorException,
    PromptBuildError,
    ValidationError,
)
from cartoonmind.application.generator.generator_builder import GeneratorBuilder
from cartoonmind.application.generator.generator_cache import (
    IGeneratorCache,
    MemoryGeneratorCache,
)
from cartoonmind.application.generator.generator_manager import GeneratorManager
from cartoonmind.application.generator.generator_models import (
    Citation,
    CitationGroup,
    GeneratedAnswer,
    GenerationContext,
    GenerationRequest,
    GeneratorMetadata,
    GeneratorResult,
    GeneratorStatistics,
    PromptContext,
    PromptSection,
    StreamingChunk,
)
from cartoonmind.application.generator.generator_pipeline import GeneratorPipeline
from cartoonmind.application.generator.generator_policy import (
    CitationPolicy,
    GeneratorPolicy,
    PromptPolicy,
    StreamingPolicy,
    ValidationPolicy,
)
from cartoonmind.application.generator.generator_service import GeneratorService
from cartoonmind.application.generator.prompt_builder import PromptBuilder
from cartoonmind.application.generator.response_formatter import ResponseFormatter
from cartoonmind.application.generator.response_validator import ResponseValidator
from cartoonmind.application.generator.stream_manager import StreamManager

__all__ = [
    # Core Services & Coordinators
    "GeneratorService",
    "GeneratorManager",
    "GeneratorPipeline",
    "GeneratorBuilder",
    # Builders, Formatter, Validator & Streamer
    "PromptBuilder",
    "ResponseValidator",
    "CitationBuilder",
    "ResponseFormatter",
    "StreamManager",
    # Cache & Policies
    "IGeneratorCache",
    "MemoryGeneratorCache",
    "GeneratorPolicy",
    "PromptPolicy",
    "StreamingPolicy",
    "CitationPolicy",
    "ValidationPolicy",
    # Models
    "GenerationRequest",
    "GenerationContext",
    "PromptSection",
    "PromptContext",
    "Citation",
    "CitationGroup",
    "GeneratedAnswer",
    "StreamingChunk",
    "GeneratorStatistics",
    "GeneratorMetadata",
    "GeneratorResult",
    # Exceptions
    "GeneratorException",
    "PromptBuildError",
    "ValidationError",
    "CitationError",
]
"""Mock handle mapping references during module evaluations."""


class GeneratorServiceRef:
    pass
