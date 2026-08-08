"""Reciprocal Rank Fusion (RRF).

Implements the RRF algorithm to fuse and rank candidate runs from sparse (BM25)
and dense (vector) retrievers.
"""

import structlog

from cartoonmind.application.common import DEFAULT_RRF_K
from cartoonmind.application.retrieval.retrieval_models import RetrievalCandidate

logger = structlog.get_logger()


class ReciprocalRankFusion:
    """Fuses multi-run retrieval candidates using reciprocal rank equations.

    Filters duplicates and updates rank indices.
    """

    def __init__(
        self,
        k: int = DEFAULT_RRF_K,
        weights: dict[str, float] | None = None,
    ) -> None:
        """Initializes RRF bounds.

        Args:
            k: RRF constant dampening low rankings (default 60).
            weights: Optional float weights per retrieval source (sparse vs dense).
        """
        self.k = k
        self.weights = weights or {}

    def fuse(
        self, runs: dict[str, list[RetrievalCandidate]]
    ) -> list[RetrievalCandidate]:
        """Blends candidate listings, resolving duplicates.

        Args:
            runs: Mappings of source names (e.g., 'dense', 'sparse') to candidate hits.

            list[RetrievalCandidate]: Deduplicated, fused candidate list
                sorted by score.
        """
        scores: dict[str, float] = {}
        candidates_map: dict[str, RetrievalCandidate] = {}

        # Resolver lookup helper to identify duplicates
        def get_unique_key(candidate: RetrievalCandidate) -> str:
            if candidate.chunk:
                return candidate.chunk.id.value
            return candidate.video.id.value

        for source_name, candidate_list in runs.items():
            weight = self.weights.get(source_name, 1.0)

            for rank_idx, candidate in enumerate(candidate_list, start=1):
                key = get_unique_key(candidate)

                # Compute RRF score contribution: weight / (k + rank)
                rrf_contrib = weight / (self.k + rank_idx)
                scores[key] = scores.get(key, 0.0) + rrf_contrib

                if key not in candidates_map:
                    candidates_map[key] = candidate

        # Populate scores and prepare sort
        fused_candidates: list[RetrievalCandidate] = []
        for key, rrf_score in scores.items():
            candidate = candidates_map[key]
            copied_candidate = candidate.model_copy()
            copied_candidate.rrf_score = rrf_score
            fused_candidates.append(copied_candidate)

        # Sort candidates descending by computed RRF score
        fused_candidates.sort(key=lambda x: x.rrf_score, reverse=True)

        # Apply final rank assignments
        for rank_idx, candidate in enumerate(fused_candidates, start=1):
            candidate.rank = rank_idx

        logger.debug(
            "RRF fusion blending completed successfully",
            runs_sizes={k: len(v) for k, v in runs.items()},
            fused_total=len(fused_candidates),
        )
        return fused_candidates
