"""Hybrid Retriever.

Orchestrates candidate generation sweeps across sparse, dense, and metadata retrievers,
running reciprocal rank fusion (RRF) and context timeline expansion.
"""

import structlog

from cartoonmind.application.retrieval.bm25_retriever import BM25Retriever
from cartoonmind.application.retrieval.dense_retriever import DenseRetriever
from cartoonmind.application.retrieval.filters import MetadataFilterCriteria
from cartoonmind.application.retrieval.fusion import ReciprocalRankFusion
from cartoonmind.application.retrieval.metadata_retriever import MetadataRetriever
from cartoonmind.application.retrieval.parent_child_retriever import (
    ParentChildRetriever,
)
from cartoonmind.application.retrieval.reranker import Reranker
from cartoonmind.application.retrieval.retrieval_models import RetrievalCandidate

logger = structlog.get_logger()


class HybridRetriever:
    """Coordination engine matching strategies runs, RRF fusion, and reranking."""

    def __init__(
        self,
        metadata_retriever: MetadataRetriever,
        bm25_retriever: BM25Retriever,
        dense_retriever: DenseRetriever,
        parent_child_retriever: ParentChildRetriever,
        fusion: ReciprocalRankFusion,
        reranker: Reranker,
    ) -> None:
        """Initializes dependencies.

        Args:
            metadata_retriever: Metadata relational retriever.
            bm25_retriever: Sparse keyword retriever.
            dense_retriever: Semantic dense retriever.
            parent_child_retriever: Context expansion retriever.
            fusion: Reciprocal Rank Fusion component.
            reranker: Document reranking component.
        """
        self.metadata_retriever = metadata_retriever
        self.bm25_retriever = bm25_retriever
        self.dense_retriever = dense_retriever
        self.parent_child_retriever = parent_child_retriever
        self.fusion = fusion
        self.reranker = reranker

    async def retrieve_candidates(
        self, query: str, filters: MetadataFilterCriteria, strategy: str
    ) -> list[RetrievalCandidate]:
        """Runs search execution matching query constraints and strategies.

        Args:
            query: Input prompt string.
            filters: Structured metadata criteria rules.
            strategy: Routing strategy identifier (e.g. 'hybrid', 'semantic').

        Returns:
            list[RetrievalCandidate]: Fully fused, expanded, and reranked candidates.
        """
        runs: dict[str, list[RetrievalCandidate]] = {}
        norm_strategy = strategy.strip().lower()

        # 1. Fetch dense candidates
        if norm_strategy in ("hybrid", "semantic", "dense"):
            dense_res = await self.dense_retriever.retrieve(query, filters)
            runs["dense"] = dense_res

        # 2. Fetch sparse candidates
        if norm_strategy in ("hybrid", "keyword", "sparse"):
            sparse_res = await self.bm25_retriever.retrieve(query, filters)
            runs["sparse"] = sparse_res

        # 3. Fallback/Direct metadata filter candidate lookup
        if norm_strategy == "metadata" or not runs:
            meta_res = await self.metadata_retriever.retrieve(query, filters)
            runs["metadata"] = meta_res

        # 4. Fuse candidate outputs using Reciprocal Rank Fusion (RRF)
        fused_list = self.fusion.fuse(runs)

        # 5. Expand adjacent context blocks (parent-child retrieval)
        expanded_list = await self.parent_child_retriever.expand_candidates(fused_list)

        # 6. Apply Reranking models overrides
        final_list = await self.reranker.rerank(query, expanded_list)

        return final_list
