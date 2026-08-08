"""Retrieval package index.

Exposes retrievers, fusions, filters, caches, exception models, and coordinators.
"""

from cartoonmind.application.retrieval.bm25_retriever import BM25Retriever
from cartoonmind.application.retrieval.dense_retriever import DenseRetriever
from cartoonmind.application.retrieval.exceptions import (
    FilterValidationException,
    FusionException,
    RerankingException,
    RetrievalException,
)
from cartoonmind.application.retrieval.filters import MetadataFilterCriteria
from cartoonmind.application.retrieval.fusion import ReciprocalRankFusion
from cartoonmind.application.retrieval.hybrid_retriever import HybridRetriever
from cartoonmind.application.retrieval.metadata_retriever import MetadataRetriever
from cartoonmind.application.retrieval.parent_child_retriever import (
    ParentChildRetriever,
)
from cartoonmind.application.retrieval.query_rewriter import QueryRewriter
from cartoonmind.application.retrieval.reranker import Reranker
from cartoonmind.application.retrieval.retrieval_cache import (
    IRetrievalCache,
    MemoryRetrievalCache,
)
from cartoonmind.application.retrieval.retrieval_models import (
    RetrievalCandidate,
    RetrievalMetadata,
    RetrievalResult,
    RetrievalStatistics,
    RetrievalTrace,
)
from cartoonmind.application.retrieval.retrieval_service import RetrievalService

__all__ = [
    # Core Services & Coordinators
    "RetrievalService",
    "HybridRetriever",
    # Candidate Retrievers
    "MetadataRetriever",
    "BM25Retriever",
    "DenseRetriever",
    "ParentChildRetriever",
    # Processing Stages
    "ReciprocalRankFusion",
    "Reranker",
    "QueryRewriter",
    # Caches & Filters
    "MetadataFilterCriteria",
    "IRetrievalCache",
    "MemoryRetrievalCache",
    # Models
    "RetrievalCandidate",
    "RetrievalResult",
    "RetrievalMetadata",
    "RetrievalStatistics",
    "RetrievalTrace",
    # Exceptions
    "RetrievalException",
    "FusionException",
    "RerankingException",
    "FilterValidationException",
]
"""Mock handle mapping references during module evaluations."""


class RetrievalServiceRef:
    pass
