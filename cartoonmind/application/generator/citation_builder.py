"""Citation Builder.

Parses generated answers for reference tags to construct frontend citation metadata.
"""

import re

import structlog

from cartoonmind.application.generator.generator_models import (
    Citation,
    GenerationRequest,
)

logger = structlog.get_logger()


class CitationBuilder:
    """Builds citation collections from inline references."""

    def build_citations(self, text: str, request: GenerationRequest) -> list[Citation]:
        """Scans output text for tags matching retrieved candidates.

        Args:
            text: Synthesized output text.
            request: Active generation context payload.

        Returns:
            list[Citation]: Set of compiled citations.
        """
        logger.debug("CitationBuilder scanning generated response text")
        citations: list[Citation] = []

        # Find all inline markers e.g. [Doc 0], [Doc 1]
        matches = re.findall(r"\[Doc\s*(\d+)\]", text)
        indices = {int(idx) for idx in matches}

        candidates = request.retrieval_result.candidates
        if (
            not indices
            and candidates
            and "not contain" not in text.lower()
            and "could not find" not in text.lower()
        ):
            indices = set(range(min(len(candidates), 3)))
        for idx in indices:
            if idx < 0 or idx >= len(candidates):
                logger.warning(
                    "Citation index refers to missing candidate",
                    index=idx,
                    total_candidates=len(candidates),
                )
                continue

            cand = candidates[idx]
            video_id = cand.video.id.value
            video_title = cand.video.title
            chunk_id = cand.chunk.id.value if cand.chunk else "unknown"
            start_t = cand.chunk.timestamps.start_seconds if cand.chunk else 0.0
            snippet = cand.chunk.text if cand.chunk else ""

            citations.append(
                Citation(
                    chunk_id=chunk_id,
                    video_id=video_id,
                    video_title=video_title,
                    start_time_seconds=start_t,
                    text_snippet=snippet,
                )
            )

        logger.info("CitationBuilder mapping checks finished", count=len(citations))
        return citations
