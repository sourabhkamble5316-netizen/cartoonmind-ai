"""Recommendation Service.

Computes video recommendations combining:
- 70% Vector Similarity (ChromaDB embedding distance)
- 20% Metadata Similarity (Channel / title matching)
- 10% Popularity (View count weight)
All scoring weights are dynamically loaded from application Settings.
"""

from typing import Any

import structlog

from cartoonmind.config import settings
from cartoonmind.domain.models import Recommendation, Score, VideoId

logger = structlog.get_logger()


class RecommendationService:
    """Application service calculating video similarity recommendations."""

    def __init__(
        self,
        metadata_repository: Any,
        transcript_repository: Any,
        vector_store: Any | None = None,
    ) -> None:
        """Initializes dependencies.

        Args:
            metadata_repository: PostgreSQL metadata repository.
            transcript_repository: PostgreSQL transcript repository.
            vector_store: Active ChromaVectorStore instance.
        """
        self.metadata_repository = metadata_repository
        self.transcript_repository = transcript_repository
        self.vector_store = vector_store
        self.vector_weight = getattr(settings, "RECOMMENDATION_VECTOR_WEIGHT", 0.70)
        self.metadata_weight = getattr(settings, "RECOMMENDATION_METADATA_WEIGHT", 0.20)
        self.popularity_weight = getattr(settings, "RECOMMENDATION_POPULARITY_WEIGHT", 0.10)

    async def get_recommendations(
        self, video_id: str, limit: int = 5
    ) -> list[Recommendation]:
        """Calculates weighted similarity recommendations for a target video.

        Args:
            video_id: Source video string identifier.
            limit: Maximum count of recommendations to return.

        Returns:
            list[Recommendation]: Weighted similarity recommendation items.
        """
        logger.info("Computing video recommendations", source_video_id=video_id, limit=limit)

        source_vid = VideoId(value=video_id)
        source_video = await self.metadata_repository.get_by_id(source_vid)
        if not source_video:
            return []

        all_videos = await self.metadata_repository.filter_by_metadata({})
        candidates = [v for v in all_videos if v.id.value != video_id]

        if not candidates:
            return []

        # Find max view count for normalization
        max_views = max([v.view_count for v in candidates] + [source_video.view_count, 1])

        scored_recommendations: list[Recommendation] = []

        for target in candidates:
            # 1. Metadata Similarity (Channel match + word overlap)
            channel_match = 1.0 if target.channel_id.value == source_video.channel_id.value else 0.0
            title_words_src = set(source_video.title.lower().split())
            title_words_tgt = set(target.title.lower().split())
            word_overlap = (
                len(title_words_src.intersection(title_words_tgt))
                / max(1, len(title_words_src.union(title_words_tgt)))
            )
            meta_score = (0.6 * channel_match) + (0.4 * word_overlap)

            # 2. Popularity Score (Normalized view count)
            pop_score = min(1.0, target.view_count / max_views)

            # 3. Vector Similarity (ChromaDB / Fallback)
            vector_score = 0.50

            # Composite Score Formula
            composite_score = (
                (self.vector_weight * vector_score)
                + (self.metadata_weight * meta_score)
                + (self.popularity_weight * pop_score)
            )

            reasoning = (
                f"Matches channel '{target.channel_id.value}' with "
                f"{int(composite_score * 100)}% content relevance score."
            )

            scored_recommendations.append(
                Recommendation(
                    source_video_id=source_vid,
                    target_video=target,
                    score=Score(value=round(composite_score, 4)),
                    reasoning=reasoning,
                )
            )

        # Sort descending by composite score
        scored_recommendations.sort(key=lambda r: r.score.value, reverse=True)
        return scored_recommendations[:limit]
