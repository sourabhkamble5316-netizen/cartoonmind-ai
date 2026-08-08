"""Benchmark Manager.

Compares current evaluation metrics with baseline figures to detect quality regressions.
"""

import structlog

from cartoonmind.application.evaluation.evaluation_models import (
    BenchmarkComparison,
    EvaluationMetric,
)
from cartoonmind.application.evaluation.evaluation_policy import BenchmarkConfigPolicy

logger = structlog.get_logger()


class BenchmarkManager:
    """Orchestrates comparison logic against historical metric thresholds baselines."""

    def __init__(self, policy: BenchmarkConfigPolicy) -> None:
        """Initializes manager settings.

        Args:
            policy: Configuration rules.
        """
        self.policy = policy

    def compare_to_baselines(
        self, metrics: list[EvaluationMetric]
    ) -> dict[str, BenchmarkComparison]:
        """Evaluates delta drop and flags regression warnings.

        Args:
            metrics: Scored metrics results.

        Returns:
            dict[str, BenchmarkComparison]: Compiled delta evaluations map.
        """
        logger.debug("BenchmarkManager verifying baseline scores")
        comparisons: dict[str, BenchmarkComparison] = {}

        if not self.policy.enable_benchmark_comparison:
            return comparisons

        # Default historical baseline scoring values for comparison
        baselines = {
            "Faithfulness": 0.85,
            "Context Precision": 0.80,
            "Context Recall": 0.75,
            "Answer Relevancy": 0.88,
            "Citation Accuracy": 0.82,
        }

        for m in metrics:
            base = baselines.get(m.name, 0.75)
            delta = m.value - base
            # Regression is detected if current value drops beyond allowable
            # delta bounds below baseline
            is_regress = delta < -self.policy.allowable_regression_delta

            comparisons[m.name] = BenchmarkComparison(
                current_score=m.value,
                baseline_score=base,
                delta=delta,
                regression_detected=is_regress,
            )

            if is_regress:
                logger.warning(
                    "Quality performance regression detected!",
                    metric=m.name,
                    baseline=base,
                    current=m.value,
                    delta=delta,
                )

        logger.info("BenchmarkManager checks completed", evaluated=len(comparisons))
        return comparisons
