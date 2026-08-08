"""Generator Domain Models.

Defines Pydantic models for structured generation contexts, prompt blocks,
citations, streaming pieces, and service results.
"""

from typing import Any

from pydantic import BaseModel, Field

from cartoonmind.application.common import ApplicationResult
from cartoonmind.application.memory.memory_models import MemoryResult
from cartoonmind.application.planner.planner_models import PlannerResult
from cartoonmind.application.retrieval.retrieval_models import RetrievalResult


class GenerationRequest(BaseModel):
    """Input parameters initiating response generations."""

    query: str = Field(min_length=1)
    planner_result: PlannerResult
    retrieval_result: RetrievalResult
    memory_result: MemoryResult
    runtime_config: dict[str, Any] = Field(default_factory=dict)


class GenerationContext(BaseModel):
    """Execution payload consolidating structured inputs."""

    request: GenerationRequest
    session_id: str = Field(min_length=1)
    user_id: str | None = Field(default=None)


class PromptSection(BaseModel):
    """A segment block within compiled prompts."""

    header: str = Field(min_length=1)
    content: str = Field(default="")


class PromptContext(BaseModel):
    """Structured sections array passed to templates."""

    sections: list[PromptSection] = Field(default_factory=list)

    def compile_text(self) -> str:
        """Concatenates prompt blocks cleanly.

        Returns:
            str: Full instruction context string.
        """
        lines = []
        for sec in self.sections:
            lines.append(f"### {sec.header} ###")
            lines.append(sec.content)
            lines.append("")
        return "\n".join(lines).strip()


class Citation(BaseModel):
    """A transcript segment citation reference matching source video."""

    chunk_id: str = Field(min_length=1)
    video_id: str = Field(min_length=1)
    video_title: str = Field(min_length=1)
    start_time_seconds: float = Field(default=0.0, ge=0.0)
    text_snippet: str = Field(min_length=1)


class CitationGroup(BaseModel):
    """Aggregates a set of citation details."""

    citations: list[Citation] = Field(default_factory=list)


class GeneratedAnswer(BaseModel):
    """AI answer payload mapping format details and citations."""

    raw_content: str = Field(min_length=1)
    formatted_content: str = Field(min_length=1)
    citations: list[Citation] = Field(default_factory=list)


class StreamingChunk(BaseModel):
    """Partial streaming token chunk data."""

    chunk_text: str
    is_final: bool = Field(default=False)
    metrics: dict[str, Any] = Field(default_factory=dict)


class GeneratorStatistics(BaseModel):
    """Timings metrics tracking response synthesis."""

    prompt_tokens: int = Field(default=0, ge=0)
    completion_tokens: int = Field(default=0, ge=0)
    latency_seconds: float = Field(default=0.0, ge=0.0)
    cache_hit: bool = Field(default=False)


class GeneratorMetadata(BaseModel):
    """Metadata logs describing generation pipeline parameters."""

    query: str = Field(min_length=1)
    model_name: str = Field(min_length=1)
    statistics: GeneratorStatistics


class GeneratorResult(ApplicationResult):
    """Final output object returned by the Generator Service."""

    answer: GeneratedAnswer
    metadata: GeneratorMetadata
