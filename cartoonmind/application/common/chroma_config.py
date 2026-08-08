"""ChromaDB configurations and default settings.

Contains default model mapping, collection prefix version names, and tolerances.
"""

COLLECTION_PREFIX = "cartoonmind"
DEFAULT_VERSION = "v1"
SCHEMA_VERSION = "1.0"
SIMILARITY_SPACE = "cosine"

MAX_BATCH_SIZE = 100
MAX_CONCURRENCY = 5

PARENT_CHILD_WINDOW = 1
DEFAULT_TOP_K = 5
SIMILARITY_THRESHOLD = 0.7
