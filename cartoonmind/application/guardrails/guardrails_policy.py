"""Guardrails Subsystem Policies.

Defines safety blocks, toxicity limits, and cartoon topic classification criteria.
"""

from pydantic import BaseModel, Field


class SafetyPolicy(BaseModel):
    """Governs toxicity checks and blocked keywords parameters."""

    blocked_keywords: list[str] = Field(
        default_factory=lambda: [
            "explicit content",
            "hate speech",
            "offensive slur",
            "harmful instructions",
        ]
    )
    toxicity_threshold: float = Field(default=0.5, ge=0.0, le=1.0)
    enable_input_safety: bool = Field(default=True)
    enable_output_safety: bool = Field(default=True)


class TopicPolicy(BaseModel):
    """Governs cartoon classification rules and boundaries."""

    required_keywords: list[str] = Field(
        default_factory=lambda: [
            "cartoon",
            "anime",
            "character",
            "episode",
            "animation",
            "season",
            "show",
            "series",
            "mickey",
            "mouse",
            "tom",
            "jerry",
            "disney",
            "video",
            "clip",
        ]
    )
    strict_topic_filtering: bool = Field(default=False)
    topic_confidence_threshold: float = Field(default=0.1, ge=0.0, le=1.0)


class GuardrailsPolicy(BaseModel):
    """Aggregated configurations coordinating safety checks."""

    safety: SafetyPolicy = Field(default_factory=SafetyPolicy)
    topic: TopicPolicy = Field(default_factory=TopicPolicy)
