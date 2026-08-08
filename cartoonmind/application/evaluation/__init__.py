"""RAG Evaluation Node Subsystem Package.

Exposes accuracy score calculators, metrics engines, and benchmark managers.
"""

from cartoonmind.application.evaluation.benchmark_manager import BenchmarkManager
from cartoonmind.application.evaluation.evaluation_cache import (
    IEvaluationCache,
    MemoryEvaluationCache,
)
from cartoonmind.application.evaluation.evaluation_manager import EvaluationManager
from cartoonmind.application.evaluation.evaluation_models import (
    BenchmarkComparison,
    EvaluationContext,
    EvaluationMetadata,
    EvaluationMetric,
    EvaluationRequest,
    EvaluationResult,
    EvaluationStatistics,
    MetricScore,
)
from cartoonmind.application.evaluation.evaluation_pipeline import EvaluationPipeline
from cartoonmind.application.evaluation.evaluation_policy import (
    BenchmarkConfigPolicy,
    EvaluationPolicy,
    MetricThresholdsPolicy,
)
from cartoonmind.application.evaluation.evaluation_service import EvaluationService
from cartoonmind.application.evaluation.exceptions import (
    BenchmarkError,
    EvaluationException,
    MetricCalculationError,
    ScoreValidationError,
)
from cartoonmind.application.evaluation.metrics_engine import MetricsEngine

__all__ = [
    # Core Services & Coordinators
    "EvaluationService",
    "EvaluationManager",
    "EvaluationPipeline",
    # Calculators & Managers
    "MetricsEngine",
    "BenchmarkManager",
    # Cache & Policies
    "IEvaluationCache",
    "MemoryEvaluationCache",
    "EvaluationPolicy",
    "MetricThresholdsPolicy",
    "BenchmarkConfigPolicy",
    # Models
    "EvaluationRequest",
    "EvaluationContext",
    "EvaluationMetric",
    "MetricScore",
    "BenchmarkComparison",
    "EvaluationStatistics",
    "EvaluationMetadata",
    "EvaluationResult",
    # Exceptions
    "EvaluationException",
    "MetricCalculationError",
    "ScoreValidationError",
    "BenchmarkError",
]
"""Mock handle mapping references during module evaluations."""


class EvaluationServiceRef:
    pass
