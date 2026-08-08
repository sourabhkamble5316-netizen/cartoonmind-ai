"""Evaluation Pipeline.

Coordinates the evaluation request execution flow across metrics engine
and benchmark manager.
"""

import structlog

from cartoonmind.application.common import time_execution
from cartoonmind.application.evaluation.benchmark_manager import BenchmarkManager
from cartoonmind.application.evaluation.evaluation_models import (
    EvaluationMetadata,
    EvaluationRequest,
    EvaluationResult,
    EvaluationStatistics,
)
from cartoonmind.application.evaluation.metrics_engine import MetricsEngine

logger = structlog.get_logger()


class EvaluationPipeline:
    """Manages structural stages to evaluate precision and grounding ratios."""

    def __init__(
        self, metrics_engine: MetricsEngine, benchmark_manager: BenchmarkManager
    ) -> None:
        """Initializes with metrics and benchmarking coordinators.

        Args:
            metrics_engine: Score calculations engine.
            benchmark_manager: Historical comparisons engine.
        """
        self.metrics_engine = metrics_engine
        self.benchmark_manager = benchmark_manager

    async def execute_pipeline(self, request: EvaluationRequest) -> EvaluationResult:
        """Runs validation sequence.

        Flow: Calculate Metrics -> Compare Baselines -> Aggregates.

        Args:
            request: Active evaluation parameters.

        Returns:
            EvaluationResult: Consolidated evaluation details.
        """
        logger.debug("EvaluationPipeline starting run")

        with time_execution() as timing:
            # 1. Run Metrics Engine calculation checks
            metrics_list = self.metrics_engine.calculate_metrics(request)

            # 2. Run Benchmark comparison regressions
            benchmarks_map = self.benchmark_manager.compare_to_baselines(metrics_list)

            passed = sum(1 for m in metrics_list if m.passed)
            failed = len(metrics_list) - passed

        stats = EvaluationStatistics(
            execution_latency_seconds=timing["duration_seconds"],
            passed_count=passed,
            failed_count=failed,
            cache_hit=False,
        )

        metadata = EvaluationMetadata(
            model_used="local_eval_moderator",
            statistics=stats,
        )

        return EvaluationResult(
            success=True,
            duration_seconds=timing["duration_seconds"],
            metrics=metrics_list,
            benchmarks=benchmarks_map,
            metadata=metadata,
        )
