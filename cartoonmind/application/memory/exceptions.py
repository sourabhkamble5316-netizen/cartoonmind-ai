"""Memory Subsystem Exceptions.

Defines custom exception classes representing failures inside the Memory Service layer.
"""


class MemoryException(Exception):
    """Base exception for all memory subsystem operation failures."""

    pass


class MemoryRetrievalError(MemoryException):
    """Exception raised when candidate memories retrieval fails."""

    pass


class PruningError(MemoryException):
    """Exception raised when memory list pruning operations hit limits failures."""

    pass


class RankingError(MemoryException):
    """Exception raised when scoring or rank calculations fail checks."""

    pass
