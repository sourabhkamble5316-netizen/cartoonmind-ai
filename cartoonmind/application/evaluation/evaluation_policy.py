"""Evaluation Subsystem Policies.

Defines configurable metric thresholds, regression limits, and benchmark settings.
"""

from pydantic import BaseModel, Field


class MetricThresholdsPolicy(BaseModel):
    """Governs target metric passing limits values."""

    faithfulness_threshold: float = Field(default=0.75, ge=0.0, le=1.0)
    context_precision_threshold: float = Field(default=0.70, ge=0.0, le=1.0)
    context_recall_threshold: float = Field(default=0.70, ge=0.0, le=1.0)
    answer_relevancy_threshold: float = Field(default=0.80, ge=0.0, le=1.0)
    groundedness_threshold: float = Field(default=0.75, ge=0.0, le=1.0)
    citation_accuracy_threshold: float = Field(default=0.80, ge=0.0, le=1.0)


class BenchmarkConfigPolicy(BaseModel):
    """Governs regression checks rules."""

    allowable_regression_delta: float = Field(default=0.05, ge=0.0, le=0.5)
    enable_benchmark_comparison: bool = Field(default=True)


class EvaluationPolicy(BaseModel):
    """Aggregated settings coordinating evaluation run parameters."""

    thresholds: MetricThresholdsPolicy = Field(default_factory=MetricThresholdsPolicy)
    benchmark: BenchmarkConfigPolicy = Field(default_factory=BenchmarkConfigPolicy)
