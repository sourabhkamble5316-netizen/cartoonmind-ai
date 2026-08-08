"""Memory Management Policies.

Defines configurable rules governing candidate scoring, pruning limit bounds,
and summarization triggers.
"""

from pydantic import BaseModel, Field


class RankingPolicy(BaseModel):
    """Weight metrics coefficients used to score and rank retrieved memories."""

    recency_weight: float = Field(default=0.4, ge=0.0, le=1.0)
    relevance_weight: float = Field(default=0.4, ge=0.0, le=1.0)
    importance_weight: float = Field(default=0.2, ge=0.0, le=1.0)
    semantic_threshold: float = Field(default=0.7, ge=0.0, le=1.0)


class PruningPolicy(BaseModel):
    """Constraints variables applied to crop excessive memory sets sizes."""

    max_memories: int = Field(default=20, ge=1)
    max_tokens: int = Field(default=2048, ge=64)
    age_threshold_days: int = Field(default=30, ge=1)
    remove_duplicates: bool = Field(default=True)


class SummarizationPolicy(BaseModel):
    """Trigger configurations for aggregating session histories summaries."""

    summary_trigger_threshold: int = Field(default=5, ge=1)
    max_summary_tokens: int = Field(default=512, ge=32)


class MemoryPolicy(BaseModel):
    """Aggregated policy boundaries orchestrating memory lifecycles."""

    ranking: RankingPolicy = Field(default_factory=RankingPolicy)
    pruning: PruningPolicy = Field(default_factory=PruningPolicy)
    summarization: SummarizationPolicy = Field(default_factory=SummarizationPolicy)
    retention_days: int = Field(default=90, ge=1)
