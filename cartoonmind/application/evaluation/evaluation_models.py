"""Evaluation Domain Models.

Defines Pydantic models for evaluation requests, metric scoring, benchmark deltas,
performance statistics, and evaluation result envelopes.
"""

from typing import Any

from pydantic import BaseModel, Field

from cartoonmind.application.common import ApplicationResult


class EvaluationRequest(BaseModel):
    """Input properties initiating a pipeline evaluation check."""

    query: str = Field(min_length=1)
    context_documents: list[str] = Field(default_factory=list)
    answer: str = Field(min_length=1)
    ground_truth: str | None = Field(default=None)


class EvaluationContext(BaseModel):
    """Payload carrying active context details for evaluation pipelines."""

    request: EvaluationRequest
    session_id: str = Field(min_length=1)
    metadata: dict[str, Any] = Field(default_factory=dict)


class EvaluationMetric(BaseModel):
    """Scoring metrics outputs evaluating RAG accuracy."""

    name: str = Field(min_length=1)
    value: float = Field(default=0.0, ge=0.0, le=1.0)
    threshold: float = Field(default=0.7, ge=0.0, le=1.0)
    passed: bool = Field(default=True)
    reasoning: str = Field(default="")


class MetricScore(BaseModel):
    """Wraps a list of calculated evaluation metrics."""

    scores: dict[str, EvaluationMetric] = Field(default_factory=dict)


class BenchmarkComparison(BaseModel):
    """Compares current scoring against past baselines to check regressions."""

    current_score: float = Field(ge=0.0, le=1.0)
    baseline_score: float = Field(ge=0.0, le=1.0)
    delta: float = Field(default=0.0)
    regression_detected: bool = Field(default=False)


class EvaluationStatistics(BaseModel):
    """Latency and calculations statistics logs."""

    execution_latency_seconds: float = Field(default=0.0, ge=0.0)
    passed_count: int = Field(default=0, ge=0)
    failed_count: int = Field(default=0, ge=0)
    cache_hit: bool = Field(default=False)


class EvaluationMetadata(BaseModel):
    """Metadata describing evaluation pipelines runs."""

    model_used: str = Field(min_length=1)
    statistics: EvaluationStatistics


class EvaluationResult(ApplicationResult):
    """Final output object returned by the Evaluation Service."""

    metrics: list[EvaluationMetric] = Field(default_factory=list)
    benchmarks: dict[str, BenchmarkComparison] = Field(default_factory=dict)
    metadata: EvaluationMetadata
