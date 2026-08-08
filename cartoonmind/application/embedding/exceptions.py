"""Embedding Service Exceptions.

Defines standard exceptions representing failures inside the Embedding Service layer.
"""


class EmbeddingException(Exception):
    """Base exception for all embedding-related operations failures."""

    pass


class BatchGenerationException(EmbeddingException):
    """Exception raised when document processing fails inside batch slicing."""

    pass


class ProviderTimeoutException(EmbeddingException):
    """Exception raised when connection timeouts hit provider endpoints."""

    pass


class NormalizationException(EmbeddingException):
    """Exception raised when vector normalization operations fail checks."""

    pass
