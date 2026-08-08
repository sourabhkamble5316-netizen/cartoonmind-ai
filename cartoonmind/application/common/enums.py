"""Shared Application Enums.

Provides centralized string enums for status keys, log levels, task definitions,
and provider modes.
"""

from enum import StrEnum


class CacheStatus(StrEnum):
    """Caching lookup outcomes statuses."""

    HIT = "hit"
    MISS = "miss"
    EXPIRED = "expired"
    BYPASS = "bypass"


class ExecutionStatus(StrEnum):
    """Pipeline execution tracking status flags."""

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class RetrievalSource(StrEnum):
    """Retriever engine candidate sources."""

    DENSE = "dense"
    SPARSE = "sparse"
    METADATA = "metadata"
    HYBRID = "hybrid"


class ProviderType(StrEnum):
    """Supported LLM/Embedding API providers."""

    GOOGLE = "google"
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    LOCAL = "local"


class ModelTask(StrEnum):
    """Identifies LLM invocation task context categories."""

    PLANNER = "planner"
    GENERATOR = "generator"
    EVALUATOR = "evaluator"
    GUARDRAILS = "guardrails"
    SUMMARIZER = "summarizer"
    QUERY_REWRITER = "query_rewriter"


class PipelineStageType(StrEnum):
    """Execution stages of the AI processing pipeline."""

    INITIALIZE = "initialize"
    LOAD_MEMORY = "load_memory"
    PLAN = "plan"
    RETRIEVE = "retrieve"
    RERANK = "rerank"
    GENERATE = "generate"
    EVALUATE = "evaluate"
    FINALIZE = "finalize"


class MemoryType(StrEnum):
    """Supported conversational memory storage types."""

    SESSION = "session"
    SEMANTIC = "semantic"


class LogLevel(StrEnum):
    """LogLevel configurations."""

    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"
