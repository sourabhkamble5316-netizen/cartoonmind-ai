"""Retrieval Service.

Implements the public entry point for search candidates querying, mapping
PlannerResults, query rewrites, search execution, and caching metrics.
"""

from datetime import datetime

import structlog

from cartoonmind.application.common import DEFAULT_RETRIEVAL_TTL
from cartoonmind.application.planner.planner_models import PlannerResult
from cartoonmind.application.retrieval.filters import MetadataFilterCriteria
from cartoonmind.application.retrieval.hybrid_retriever import HybridRetriever
from cartoonmind.application.retrieval.query_rewriter import QueryRewriter
from cartoonmind.application.retrieval.retrieval_cache import IRetrievalCache
from cartoonmind.application.retrieval.retrieval_models import (
    RetrievalMetadata,
    RetrievalResult,
    RetrievalStatistics,
    RetrievalTrace,
)

logger = structlog.get_logger()


class RetrievalService:
    """Orchestrator pipeline service called by the AI Runtime to search videos."""

    def __init__(
        self,
        query_rewriter: QueryRewriter,
        hybrid_retriever: HybridRetriever,
        cache: IRetrievalCache,
    ) -> None:
        """Initializes components.

        Args:
            query_rewriter: Text query rewriter.
            hybrid_retriever: Core candidate aggregator retriever.
            cache: Cache store interface.
        """
        self.query_rewriter = query_rewriter
        self.hybrid_retriever = hybrid_retriever
        self.cache = cache

    async def retrieve(self, query: str, plan: PlannerResult) -> RetrievalResult:
        """Runs the search pipeline matching query constraints and strategy maps.

        Args:
            query: User search text query.
            plan: PlannerResult matching query.

        Returns:
            RetrievalResult: Fused search outputs candidates list and stats.
        """
        start_time = datetime.utcnow()
        traces: list[RetrievalTrace] = []

        # 1. Transform Planner filters into MetadataFilterCriteria
        filters = MetadataFilterCriteria(
            views_min=plan.metadata_filters.get("views_min"),
            views_max=plan.metadata_filters.get("views_max"),
            duration_min_seconds=plan.metadata_filters.get("duration_min_seconds"),
            duration_max_seconds=plan.metadata_filters.get("duration_max_seconds"),
            language=plan.metadata_filters.get("language"),
            channel_id=plan.metadata_filters.get("channel_id"),
            cartoon_name=plan.metadata_filters.get("cartoon_name"),
            top_k=plan.top_k,
        )

        # 2. Check Cache
        cache_key = self.cache.generate_key(query, filters, str(plan.search_type))
        cached_result = await self.cache.get(cache_key)
        if cached_result:
            copied = cached_result.model_copy()
            copied.metadata.statistics.cache_hit = True
            return copied

        # 3. Query Rewrite
        rw_start = datetime.utcnow()
        rewritten_query = await self.query_rewriter.rewrite(plan.query_rewrite or query)
        traces.append(
            RetrievalTrace(
                stage="query_rewrite",
                duration_seconds=(datetime.utcnow() - rw_start).total_seconds(),
                action="rewrote query search text",
            )
        )

        # 4. Fetch Candidates via HybridRetriever
        search_start = datetime.utcnow()
        candidates = await self.hybrid_retriever.retrieve_candidates(
            rewritten_query, filters, str(plan.search_type)
        )
        traces.append(
            RetrievalTrace(
                stage="hybrid_retrieval",
                duration_seconds=(datetime.utcnow() - search_start).total_seconds(),
                action="retrieved fused ranked candidate matches",
            )
        )

        # 5. Populate Statistics
        total_latency = (datetime.utcnow() - start_time).total_seconds()
        dense_count = sum(1 for c in candidates if c.retrieval_source == "dense")
        sparse_count = sum(1 for c in candidates if c.retrieval_source == "sparse")

        stats = RetrievalStatistics(
            total_candidates=len(candidates),
            dense_candidates=dense_count,
            sparse_candidates=sparse_count,
            latency_seconds=total_latency,
            cache_hit=False,
        )

        meta = RetrievalMetadata(
            query=query,
            statistics=stats,
            traces=traces,
        )

        result = RetrievalResult(candidates=candidates, metadata=meta)

        # 6. Save in Cache
        await self.cache.set(cache_key, result, ttl_seconds=DEFAULT_RETRIEVAL_TTL)

        return result
