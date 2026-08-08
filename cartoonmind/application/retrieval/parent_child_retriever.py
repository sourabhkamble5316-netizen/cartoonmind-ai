"""Parent-Child Context Expansion Retriever.

Fetches adjacent timeline segment sibling chunks from SQL databases,
merging overlapping context windows.
"""

import time

import structlog

from cartoonmind.application.common.chroma_config import PARENT_CHILD_WINDOW
from cartoonmind.application.interfaces.transcripts import ITranscriptRepository
from cartoonmind.application.retrieval.retrieval_models import RetrievalCandidate
from cartoonmind.domain.models import (
    TimestampRange,
    TranscriptChunk,
    TranscriptChunkId,
)

logger = structlog.get_logger()


class ParentChildRetriever:
    """Orchestrates context expansion details for search chunks."""

    def __init__(
        self,
        transcript_repository: ITranscriptRepository,
        context_window: int = PARENT_CHILD_WINDOW,
    ) -> None:
        """Initializes dependencies.

        Args:
            transcript_repository: Sibling context repository.
            context_window: Sibling counts to fetch from both offsets.
        """
        self.transcript_repository = transcript_repository
        self.context_window = context_window

    async def expand_candidates(
        self, candidates: list[RetrievalCandidate]
    ) -> list[RetrievalCandidate]:
        """Expands candidate segments with adjacent parent timelines.

        Merges overlapping timelines for the same video and preserves
        original scores.
        """
        start_time = time.time()
        logger.debug(
            "ParentChildRetriever expanding chunk timelines",
            count=len(candidates),
            window_size=self.context_window,
        )

        if not candidates:
            return []

        # Group candidates by video_id
        video_groups: dict[str, list[RetrievalCandidate]] = {}
        for cand in candidates:
            if not cand.chunk:
                continue
            video_id = cand.chunk.video_id.value
            video_groups.setdefault(video_id, []).append(cand)

        expanded_candidates: list[RetrievalCandidate] = []

        for video_id, group in video_groups.items():
            # 1. Fetch all chunks chronologically for this video
            # VideoId value wrapper matching interface signature
            from cartoonmind.domain.models import VideoId

            all_chunks = await self.transcript_repository.get_transcript_chunks(
                VideoId(value=video_id)
            )
            if not all_chunks:
                # Fallback to returning original group
                expanded_candidates.extend(group)
                continue

            # Sort chunks by start seconds for safety
            all_chunks.sort(key=lambda c: c.timestamps.start_seconds)

            # Map chunk IDs to their index positions
            chunk_index_map = {
                chunk.id.value: idx for idx, chunk in enumerate(all_chunks)
            }

            # Generate context windows [start_idx, end_idx] for each candidate
            intervals = []
            for cand in group:
                if not cand.chunk:
                    continue
                chunk_id = cand.chunk.id.value
                if chunk_id not in chunk_index_map:
                    continue
                c_idx = chunk_index_map[chunk_id]
                start_w = max(0, c_idx - self.context_window)
                end_w = min(len(all_chunks) - 1, c_idx + self.context_window)
                intervals.append((start_w, end_w, cand))

            if not intervals:
                expanded_candidates.extend(group)
                continue

            # 2. Merge overlapping or adjacent intervals
            intervals.sort(key=lambda x: x[0])
            merged_intervals = []
            current_start, current_end, current_cand = intervals[0]

            for next_start, next_end, next_cand in intervals[1:]:
                # If overlap or adjacent (touching)
                if next_start <= current_end + 1:
                    current_end = max(current_end, next_end)
                    # Resolve score merge (take maximum scores)
                    if next_cand.original_score > current_cand.original_score:
                        current_cand = next_cand
                else:
                    merged_intervals.append((current_start, current_end, current_cand))
                    current_start, current_end, current_cand = (
                        next_start,
                        next_end,
                        next_cand,
                    )
            merged_intervals.append((current_start, current_end, current_cand))

            # 3. Construct expanded chunks
            for start_idx, end_idx, base_cand in merged_intervals:
                sliced_chunks = all_chunks[start_idx : end_idx + 1]

                # Merge chunk text paylods chronologically
                merged_text = " ".join(c.text for c in sliced_chunks)

                # Expand timestamp range
                timestamp = TimestampRange(
                    start_seconds=sliced_chunks[0].timestamps.start_seconds,
                    end_seconds=sliced_chunks[-1].timestamps.end_seconds,
                )

                # Reconstruct chunk entity
                # Construct combined chunk id
                min_id = sliced_chunks[0].id.value
                max_id = sliced_chunks[-1].id.value
                combined_id = (
                    min_id if min_id == max_id else f"parent_expanded_{min_id}_{max_id}"
                )

                merged_chunk = TranscriptChunk(
                    id=TranscriptChunkId(value=combined_id),
                    video_id=VideoId(value=video_id),
                    text=merged_text,
                    timestamps=timestamp,
                )

                # Create copy of candidate with merged chunk
                expanded_cand = base_cand.model_copy()
                expanded_cand.chunk = merged_chunk

                # Capture timing metadata
                latency = time.time() - start_time
                expanded_cand.metadata.update(
                    {
                        "parent_child_expansion_latency_seconds": latency,
                    }
                )

                expanded_candidates.append(expanded_cand)

        return expanded_candidates
