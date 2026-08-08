"""Dense Semantic Retriever Strategy.

Semantic vector search candidate retriever using IEmbeddingService and IVectorStore.
"""

import time
from datetime import datetime
from typing import Any

import structlog

from cartoonmind.application.common.tracing import correlation_id_var, request_id_var
from cartoonmind.application.interfaces.embeddings import IEmbeddingService
from cartoonmind.application.interfaces.vector_store import IVectorStore
from cartoonmind.application.retrieval.filters import MetadataFilterCriteria
from cartoonmind.application.retrieval.retrieval_models import RetrievalCandidate
from cartoonmind.application.retrieval.retrieval_strategy import IRetrievalStrategy
from cartoonmind.domain.models import (
    ChannelId,
    TimestampRange,
    TranscriptChunk,
    TranscriptChunkId,
    Video,
    VideoId,
)

logger = structlog.get_logger()


class DenseRetriever(IRetrievalStrategy):
    """Semantic vector search strategy using IEmbeddingService and IVectorStore."""

    def __init__(
        self, embedding_service: IEmbeddingService, vector_store: IVectorStore
    ) -> None:
        """Initializes with injected embedding service and vector store port.

        Args:
            embedding_service: Text float coordinates generator interface.
            vector_store: Abstract vector store interface.
        """
        self.embedding_service = embedding_service
        self.vector_store = vector_store

    async def retrieve(
        self, query: str, filters: MetadataFilterCriteria
    ) -> list[RetrievalCandidate]:
        """Runs vector semantic lookup against active versioned collection.

        Args:
            query: Input prompt string.
            filters: Structured metadata criteria rules.

        Returns:
            list[RetrievalCandidate]: Matching candidate search hits.
        """
        request_id = request_id_var.get()
        correlation_id = correlation_id_var.get()

        logger.debug(
            "DenseRetriever executing semantic vector lookup flight",
            query=query,
            request_id=request_id,
            correlation_id=correlation_id,
        )

        filter_start = time.time()
        where_clause = filters.to_chroma_filter()
        filter_latency = time.time() - filter_start

        # 1. Embed query search text
        embed_start = time.time()
        query_vector = await self.embedding_service.embed_query(query)
        embed_latency = time.time() - embed_start

        # 2. Get active collection name
        active_col = await self.vector_store.get_active_collection_name()

        # 3. Query Vector Database
        query_start = time.time()
        raw_results = await self.vector_store.query(
            collection_name=active_col,
            query_embeddings=[query_vector],
            n_results=filters.top_k,
            where=where_clause,
        )
        query_latency = time.time() - query_start

        candidates: list[RetrievalCandidate] = []

        # Parse Chroma query outputs
        if not raw_results or "ids" not in raw_results or not raw_results["ids"]:
            return candidates

        # Chroma returns lists of lists for batch queries. We are querying 1 item.
        ids = raw_results["ids"][0]
        distances = raw_results.get("distances", [[]])[0]
        metadatas = raw_results.get("metadatas", [[]])[0]
        documents = raw_results.get("documents", [[]])[0]

        for idx, item_id in enumerate(ids):
            meta = metadatas[idx] or {}
            doc_text = documents[idx] or ""
            # For cosine distance, similarity = 1.0 - distance
            distance = distances[idx] if idx < len(distances) else 0.0
            similarity_score = max(0.0, 1.0 - distance)

            # Reconstruct domain Video
            video_pub = meta.get("upload_date")
            if video_pub:
                try:
                    published_at = datetime.fromisoformat(video_pub)
                except Exception:
                    published_at = datetime.utcnow()
            else:
                published_at = datetime.utcnow()

            video = Video(
                id=VideoId(value=meta.get("video_id", "")),
                channel_id=ChannelId(value=meta.get("channel_id", "")),
                title=meta.get("video_title", "Unknown Video"),
                duration_seconds=int(meta.get("duration", 60)),
                view_count=int(meta.get("views", 0)),
                published_at=published_at,
                thumbnail_url=meta.get("video_thumbnail_url", "https://example.com"),
                description=meta.get("video_description", ""),
            )

            # Reconstruct domain TranscriptChunk
            chunk = TranscriptChunk(
                id=TranscriptChunkId(value=meta.get("chunk_id", item_id)),
                video_id=VideoId(value=meta.get("video_id", "")),
                text=doc_text,
                timestamps=TimestampRange(
                    start_seconds=float(meta.get("start_seconds", 0.0)),
                    end_seconds=float(meta.get("end_seconds", 0.0)),
                ),
            )

            # Build candidate with rich observability metadata
            cand_meta: dict[str, Any] = {
                "collection_name": active_col,
                "vector_search_latency_seconds": query_latency,
                "embedding_latency_seconds": embed_latency,
                "filter_latency_seconds": filter_latency,
                "request_id": request_id,
                "correlation_id": correlation_id,
                "distance": distance,
            }

            candidate = RetrievalCandidate(
                video=video,
                chunk=chunk,
                retrieval_source="dense",
                original_score=similarity_score,
                normalized_score=similarity_score,
                metadata=cand_meta,
            )
            candidates.append(candidate)

        return candidates
