"""Retrieval Service Exceptions.

Defines standard exception objects representing Hybrid Retrieval Engine failures.
"""


class RetrievalException(Exception):
    """Base exception for all retrieval-related operation failures."""

    pass


class FusionException(RetrievalException):
    """Exception raised when candidate fusion (RRF) operations fail."""

    pass


class RerankingException(RetrievalException):
    """Exception raised when document reranking operations fail."""

    pass


class FilterValidationException(RetrievalException):
    """Exception raised when metadata filtering criteria fail validation."""

    pass
