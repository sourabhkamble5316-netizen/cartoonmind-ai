"""Abstract Sparse Search Engine Interface (Port).

Defines the contract for keyword-based sparse search backends.
"""

from abc import ABC

from cartoonmind.application.retrieval.retrieval_strategy import IRetrievalStrategy


class ISearchEngine(IRetrievalStrategy, ABC):
    """Abstract application port for sparse/keyword search engines (like BM25)."""

    pass
