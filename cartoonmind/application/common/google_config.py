"""Google SDK Centralized Configurations.

Defines default models, timeout settings, batch sizes, concurrency limits,
and retry policies.
"""

DEFAULT_LLM_MODEL = "gemini-2.0-flash"
DEFAULT_EMBEDDING_MODEL = "gemini-embedding-001"

DEFAULT_TIMEOUT_SECONDS = 30.0
MAX_BATCH_SIZE = 100
MAX_CONCURRENCY = 5

DEFAULT_MAX_RETRIES = 3
INITIAL_RETRY_BACKOFF_SECONDS = 1.0
