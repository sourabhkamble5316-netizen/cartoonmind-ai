"""Guardrails Domain Models.

Defines Pydantic models for structured safety check requests, evaluations,
moderation statuses, execution timings, and service results.
"""

from typing import Any

from pydantic import BaseModel, Field

from cartoonmind.application.common import ApplicationResult


class GuardrailRequest(BaseModel):
    """Input properties initiating a safety moderations analysis checks."""

    text: str = Field(min_length=1)
    user_id: str | None = Field(default=None)
    session_id: str = Field(min_length=1)
    stage: str = Field(
        description=("Active validation pipeline stage (e.g. input_moderation).")
    )


class GuardrailContext(BaseModel):
    """Consolidated execution context payload."""

    request: GuardrailRequest
    config_overrides: dict[str, Any] = Field(default_factory=dict)


class SafetyEvaluation(BaseModel):
    """Outcomes from scanning toxicity content profiles."""

    is_safe: bool = Field(default=True)
    flagged_keywords: list[str] = Field(default_factory=list)
    toxicity_score: float = Field(default=0.0, ge=0.0, le=1.0)
    reasoning: str = Field(default="")


class TopicCheck(BaseModel):
    """Outcomes verifying domain scopes boundaries."""

    is_cartoon_related: bool = Field(default=True)
    confidence_score: float = Field(default=1.0, ge=0.0, le=1.0)
    detected_topics: list[str] = Field(default_factory=list)
    reasoning: str = Field(default="")


class ModerationResult(BaseModel):
    """Aggregated safety moderation outcomes."""

    is_allowed: bool = Field(default=True)
    safety: SafetyEvaluation
    topic: TopicCheck


class GuardrailStatistics(BaseModel):
    """Timings and performance metrics logs."""

    execution_latency_seconds: float = Field(default=0.0, ge=0.0)
    rules_checked: int = Field(default=0, ge=0)
    rules_flagged: int = Field(default=0, ge=0)
    cache_hit: bool = Field(default=False)


class GuardrailMetadata(BaseModel):
    """Metadata context describing safety evaluations execution details."""

    model_used: str = Field(min_length=1)
    statistics: GuardrailStatistics


class GuardrailResult(ApplicationResult):
    """Final output object returned by the Guardrails Service."""

    moderation: ModerationResult
    metadata: GuardrailMetadata
