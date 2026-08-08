"""Generator Subsystem Policies.

Defines validation, citation, prompt assembly, and streaming configs.
"""

from pydantic import BaseModel, Field


class PromptPolicy(BaseModel):
    """Governs prompt compiling scopes."""

    include_planner_reasoning: bool = Field(default=True)
    include_history: bool = Field(default=True)
    max_retrieved_documents: int = Field(default=10, ge=1)
    max_history_messages: int = Field(default=10, ge=1)


class StreamingPolicy(BaseModel):
    """Governs streaming response parameters."""

    enable_streaming: bool = Field(default=False)
    chunk_size_tokens: int = Field(default=16, ge=1)


class CitationPolicy(BaseModel):
    """Governs citation output format constraints."""

    require_citations: bool = Field(default=True)
    citation_format: str = Field(default="markdown")


class ValidationPolicy(BaseModel):
    """Governs safety and structural output checks."""

    reject_empty_responses: bool = Field(default=True)
    min_response_length: int = Field(default=5, ge=1)
    verify_citation_alignment: bool = Field(default=True)


class GeneratorPolicy(BaseModel):
    """Aggregated configurations orchestrating the generator pipeline."""

    prompt: PromptPolicy = Field(default_factory=PromptPolicy)
    streaming: StreamingPolicy = Field(default_factory=StreamingPolicy)
    citation: CitationPolicy = Field(default_factory=CitationPolicy)
    validation: ValidationPolicy = Field(default_factory=ValidationPolicy)
