"""Settings Configurations Package.

Centralizes default settings parameters governing execution behaviors of subsystems.
"""

from cartoonmind.application.common.config.evaluation import (
    DEFAULT_EVALUATION_METRICS,
    EVALUATION_PASSING_THRESHOLDS,
)
from cartoonmind.application.common.config.generation import (
    DEFAULT_MAX_OUTPUT_TOKENS,
    DEFAULT_TEMPERATURE,
)
from cartoonmind.application.common.config.memory import (
    MAX_MEMORIES_COUNT,
    MEMORIES_SUMMARY_THRESHOLD,
    SEMANTIC_SIMILARITY_THRESHOLD,
)
from cartoonmind.application.common.config.planner import (
    DEFAULT_CONFIDENCE_THRESHOLD,
    DEFAULT_QUERY_REWRITE_THRESHOLD,
)
from cartoonmind.application.common.config.retrieval import (
    DEFAULT_HYBRID_ALPHA,
    DEFAULT_PARENT_CHILD_WINDOW,
    DEFAULT_RRF_K,
    DEFAULT_TOP_K,
    MAX_TOP_K,
)
from cartoonmind.application.common.config.runtime import (
    DEFAULT_BACKOFF_FACTOR,
    DEFAULT_RETRY_COUNT,
    DEFAULT_TIMEOUT_SECONDS,
)

__all__ = [
    # Planner
    "DEFAULT_CONFIDENCE_THRESHOLD",
    "DEFAULT_QUERY_REWRITE_THRESHOLD",
    # Retrieval
    "DEFAULT_TOP_K",
    "MAX_TOP_K",
    "DEFAULT_HYBRID_ALPHA",
    "DEFAULT_RRF_K",
    "DEFAULT_PARENT_CHILD_WINDOW",
    # Generation
    "DEFAULT_TEMPERATURE",
    "DEFAULT_MAX_OUTPUT_TOKENS",
    # Memory
    "SEMANTIC_SIMILARITY_THRESHOLD",
    "MAX_MEMORIES_COUNT",
    "MEMORIES_SUMMARY_THRESHOLD",
    # Evaluation
    "DEFAULT_EVALUATION_METRICS",
    "EVALUATION_PASSING_THRESHOLDS",
    # Runtime
    "DEFAULT_RETRY_COUNT",
    "DEFAULT_TIMEOUT_SECONDS",
    "DEFAULT_BACKOFF_FACTOR",
]
