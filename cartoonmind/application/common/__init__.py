"""Shared Application Common Package.

Centralizes reusable enums, type definitions, performance metrics, profiling traces,
constants, configurations settings, system prompts, results bases,
and utility functions used across all application subsystems.
"""

from cartoonmind.application.common.cache import CacheEntry, CachePolicy, TTLConfig
from cartoonmind.application.common.config import (
    DEFAULT_CONFIDENCE_THRESHOLD,
    DEFAULT_HYBRID_ALPHA,
    DEFAULT_MAX_OUTPUT_TOKENS,
    DEFAULT_PARENT_CHILD_WINDOW,
    DEFAULT_QUERY_REWRITE_THRESHOLD,
    DEFAULT_RETRY_COUNT,
    DEFAULT_RRF_K,
    DEFAULT_TEMPERATURE,
    DEFAULT_TIMEOUT_SECONDS,
    DEFAULT_TOP_K,
    MAX_TOP_K,
)
from cartoonmind.application.common.constants import (
    DEFAULT_BATCH_SIZE,
    DEFAULT_CACHE_TTL,
    DEFAULT_EMBEDDING_TTL,
    DEFAULT_MAX_RETRIES,
    DEFAULT_RETRIEVAL_TTL,
    MAX_BATCH_SIZE,
    MAX_RETRY_DELAY,
)
from cartoonmind.application.common.enums import (
    CacheStatus,
    ExecutionStatus,
    LogLevel,
    MemoryType,
    ModelTask,
    PipelineStageType,
    ProviderType,
    RetrievalSource,
)
from cartoonmind.application.common.metrics import (
    DurationMetrics,
    ExecutionMetrics,
    LatencyMetrics,
    TokenUsage,
)
from cartoonmind.application.common.models import RequestMetadata, ResponseMetadata
from cartoonmind.application.common.prompts import (
    EVALUATION_SYSTEM_PROMPT,
    GENERATOR_SYSTEM_PROMPT,
    GUARDRAILS_SYSTEM_PROMPT,
    MEMORY_SYSTEM_PROMPT,
    PLANNER_SYSTEM_PROMPT,
    QUERY_REWRITER_SYSTEM_PROMPT,
    SUMMARIZER_SYSTEM_PROMPT,
    SYSTEM_SYSTEM_PROMPT,
    build_evaluation_prompt,
    build_generator_prompt,
    build_guardrail_prompt,
    build_memory_prompt,
    build_planner_prompt,
    build_query_rewriter_prompt,
    build_summarizer_prompt,
    build_system_prompt,
)
from cartoonmind.application.common.results import ApplicationResult
from cartoonmind.application.common.tracing import (
    ExecutionTrace,
    StageMetrics,
    TraceEvent,
    TraceStep,
)
from cartoonmind.application.common.types import (
    Embedding,
    FilterMap,
    JSONDict,
    JSONValue,
    Metadata,
    Vector,
)
from cartoonmind.application.common.utils import (
    generate_checksum,
    generate_sha256_hash,
    generate_uuid,
    get_utc_now,
    time_execution,
)

__all__ = [
    # Types
    "JSONDict",
    "JSONValue",
    "Vector",
    "Embedding",
    "Metadata",
    "FilterMap",
    # Constants
    "DEFAULT_CACHE_TTL",
    "DEFAULT_EMBEDDING_TTL",
    "DEFAULT_RETRIEVAL_TTL",
    "DEFAULT_BATCH_SIZE",
    "MAX_BATCH_SIZE",
    "DEFAULT_MAX_RETRIES",
    "MAX_RETRY_DELAY",
    # Config
    "DEFAULT_CONFIDENCE_THRESHOLD",
    "DEFAULT_QUERY_REWRITE_THRESHOLD",
    "DEFAULT_TOP_K",
    "MAX_TOP_K",
    "DEFAULT_HYBRID_ALPHA",
    "DEFAULT_RRF_K",
    "DEFAULT_PARENT_CHILD_WINDOW",
    "DEFAULT_TEMPERATURE",
    "DEFAULT_MAX_OUTPUT_TOKENS",
    "DEFAULT_RETRY_COUNT",
    "DEFAULT_TIMEOUT_SECONDS",
    # Enums
    "CacheStatus",
    "ExecutionStatus",
    "RetrievalSource",
    "ProviderType",
    "ModelTask",
    "PipelineStageType",
    "MemoryType",
    "LogLevel",
    # Metrics
    "TokenUsage",
    "DurationMetrics",
    "LatencyMetrics",
    "ExecutionMetrics",
    # Tracing
    "TraceEvent",
    "TraceStep",
    "ExecutionTrace",
    "StageMetrics",
    # Cache Policy
    "CachePolicy",
    "TTLConfig",
    "CacheEntry",
    # Models & Results
    "RequestMetadata",
    "ResponseMetadata",
    "ApplicationResult",
    # Prompts
    "PLANNER_SYSTEM_PROMPT",
    "GENERATOR_SYSTEM_PROMPT",
    "MEMORY_SYSTEM_PROMPT",
    "GUARDRAILS_SYSTEM_PROMPT",
    "EVALUATION_SYSTEM_PROMPT",
    "QUERY_REWRITER_SYSTEM_PROMPT",
    "SUMMARIZER_SYSTEM_PROMPT",
    "SYSTEM_SYSTEM_PROMPT",
    "build_planner_prompt",
    "build_generator_prompt",
    "build_memory_prompt",
    "build_guardrail_prompt",
    "build_evaluation_prompt",
    "build_query_rewriter_prompt",
    "build_summarizer_prompt",
    "build_system_prompt",
    # Utilities
    "get_utc_now",
    "generate_uuid",
    "generate_sha256_hash",
    "generate_checksum",
    "time_execution",
]
