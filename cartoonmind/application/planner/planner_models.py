"""Planner Domain Models.

Defines Pydantic models for structured planning outputs returned by the AI planner node.
"""

from typing import Any

from pydantic import Field

from cartoonmind.application.common import ApplicationResult
from cartoonmind.domain.models import RetrievalType, Score, SearchType


class PlannerResult(ApplicationResult):
    """Structured execution plan output produced by the AI Planner Node."""

    intent: str = Field(
        description=(
            "Core intent classification of the user request "
            "(e.g. search, recommendation, chat)."
        )
    )
    search_type: SearchType = Field(
        default=SearchType.HYBRID, description="The target query routing strategy."
    )
    metadata_filters: dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Relational database query filters "
            "(e.g. views count thresholds, duration range)."
        ),
    )
    transcript_filters: dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Vector search transcript query constraints (e.g. topic matching, tags)."
        ),
    )
    recommendation_required: bool = Field(
        default=False,
        description="If True, indicates the query requires recommendations.",
    )
    memory_required: bool = Field(
        default=True,
        description="If True, indicates context state history is required.",
    )
    retrieval_strategy: RetrievalType = Field(
        default=RetrievalType.VECTOR,
        description="Core database engine retrieval routing.",
    )
    top_k: int = Field(default=10, ge=1, le=100, description="Max items return limits.")
    hybrid_alpha: float = Field(
        default=0.5,
        ge=0.0,
        le=1.0,
        description="Relative blending weight for hybrid search fusion.",
    )
    query_rewrite: str = Field(
        description="Rewritten query string optimized for semantic search retrieval."
    )
    confidence: Score = Field(description="Planner confidence matching score.")
    reasoning: str = Field(
        description=(
            "Step-by-step logic explain details explaining "
            "intent classification and planning."
        )
    )
    execution_plan: list[str] = Field(
        default_factory=list,
        description="Sequential list of stages and tasks mapped to resolve this query.",
    )
