"""Application Constants.

Centralizes default settings, batch bounds, limits, and configurations.
"""

# Caching TTL constants in seconds
DEFAULT_CACHE_TTL = 300
DEFAULT_EMBEDDING_TTL = 86400
DEFAULT_RETRIEVAL_TTL = 300

# Embedding defaults
DEFAULT_BATCH_SIZE = 100
MAX_BATCH_SIZE = 1000

# Retrieval default configurations
DEFAULT_TOP_K = 10
MAX_TOP_K = 100
DEFAULT_HYBRID_ALPHA = 0.5
DEFAULT_RRF_K = 60

# Execution Orchestrations
DEFAULT_MAX_RETRIES = 3
MAX_RETRY_DELAY = 10.0
