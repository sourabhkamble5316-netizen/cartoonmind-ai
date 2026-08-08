"""Common Type Aliases.

Provides application-wide type annotations for JSON, Vectors, and filters mapping.
"""

from typing import Any

# JSON typings
JSONDict = dict[str, Any]
JSONValue = Any

# Embedding vector typings
Vector = list[float]
Embedding = list[float]

# Metadata mappings
Metadata = dict[str, Any]
FilterMap = dict[str, Any]
