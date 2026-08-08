"""Concrete SQLAlchemy implementation of ITranscriptRepository port.

Manages relational database querying for YouTube transcripts and segment timestamps.
"""

import structlog
from sqlalchemy.future import select

from cartoonmind.application.interfaces.transcripts import ITranscriptRepository
from cartoonmind.domain.models import (
    TimestampRange,
    Transcript,
    TranscriptChunk,
    TranscriptChunkId,
    VideoId,
)
from cartoonmind.infrastructure.database.models import TranscriptChunkTable
from cartoonmind.infrastructure.database.postgres import PostgresConnectionManager

logger = structlog.get_logger()


class TranscriptRepository(ITranscriptRepository):
    """SQLAlchemy implementation of the ITranscriptRepository port."""

    def __init__(self, postgres_manager: PostgresConnectionManager) -> None:
        """Initializes with PostgreSQL connection pool manager.

        Args:
            postgres_manager: PostgreSQL database manager connection.
        """
        self.postgres_manager = postgres_manager

    async def get_transcript(self, video_id: VideoId) -> Transcript | None:
        """Retrieves full transcript collection for a video.

        Args:
            video_id: Domain video identifier.

        Returns:
            Transcript: Domain transcript object containing all chunks, or None.
        """
        logger.debug("TranscriptRepository.get_transcript", video_id=video_id.value)
        chunks = await self.get_transcript_chunks(video_id)
        if not chunks:
            return None
        return Transcript(video_id=video_id, chunks=chunks)

    async def get_transcript_chunks(self, video_id: VideoId) -> list[TranscriptChunk]:
        """Retrieves unstructured raw transcript chunks for a video.

        Args:
            video_id: Domain video identifier.

        Returns:
            list[TranscriptChunk]: Domain transcript chunks.
        """
        logger.debug(
            "TranscriptRepository.get_transcript_chunks", video_id=video_id.value
        )
        if not self.postgres_manager.session_factory:
            raise RuntimeError("Database pool not initialized.")

        async with self.postgres_manager.session_factory() as session:
            stmt = (
                select(TranscriptChunkTable)
                .where(TranscriptChunkTable.video_id == video_id.value)
                .order_by(TranscriptChunkTable.start_seconds)
            )
            result = await session.execute(stmt)
            db_chunks = result.scalars().all()

            return [
                TranscriptChunk(
                    id=TranscriptChunkId(value=db_c.id),
                    video_id=VideoId(value=db_c.video_id),
                    text=db_c.text,
                    timestamps=TimestampRange(
                        start_seconds=db_c.start_seconds,
                        end_seconds=db_c.end_seconds,
                    ),
                )
                for db_c in db_chunks
            ]

    async def parent_child_retrieval(
        self, chunk_id: TranscriptChunkId
    ) -> list[TranscriptChunk]:
        """Expands matching search chunks to fetch surrounding context chunks.

        Args:
            chunk_id: Domain transcript chunk identifier.

        Returns:
            list[TranscriptChunk]: Set of parent-expanded surrounding chunks.
        """
        logger.debug(
            "TranscriptRepository.parent_child_retrieval", chunk_id=chunk_id.value
        )
        if not self.postgres_manager.session_factory:
            raise RuntimeError("Database pool not initialized.")

        async with self.postgres_manager.session_factory() as session:
            # 1. Load target child chunk to fetch its video context
            stmt = select(TranscriptChunkTable).where(
                TranscriptChunkTable.id == chunk_id.value
            )
            result = await session.execute(stmt)
            target = result.scalar_one_or_none()
            if not target:
                return []

            # 2. Load all chunks sorted by timeline to fetch siblings
            stmt = (
                select(TranscriptChunkTable)
                .where(TranscriptChunkTable.video_id == target.video_id)
                .order_by(TranscriptChunkTable.start_seconds)
            )
            result = await session.execute(stmt)
            all_chunks = result.scalars().all()

            # Find matching target index
            target_idx = -1
            for idx, chunk in enumerate(all_chunks):
                if chunk.id == target.id:
                    target_idx = idx
                    break

            if target_idx == -1:
                return []

            # Slice sliding window (expand -1 and +1 offsets sibling chunks)
            start_w = max(0, target_idx - 1)
            end_w = min(len(all_chunks), target_idx + 2)

            return [
                TranscriptChunk(
                    id=TranscriptChunkId(value=db_c.id),
                    video_id=VideoId(value=db_c.video_id),
                    text=db_c.text,
                    timestamps=TimestampRange(
                        start_seconds=db_c.start_seconds,
                        end_seconds=db_c.end_seconds,
                    ),
                )
                for db_c in all_chunks[start_w:end_w]
            ]

    async def timestamp_lookup(
        self, video_id: VideoId, seconds: float
    ) -> TranscriptChunk | None:
        """Retrieves specific transcript segment containing timeline offsets.

        Args:
            video_id: Domain video identifier.
            seconds: Numeric timeline duration offset.

        Returns:
            TranscriptChunk: Matched chunk entity, or None.
        """
        logger.debug(
            "TranscriptRepository.timestamp_lookup",
            video_id=video_id.value,
            seconds=seconds,
        )
        if not self.postgres_manager.session_factory:
            raise RuntimeError("Database pool not initialized.")

        async with self.postgres_manager.session_factory() as session:
            stmt = select(TranscriptChunkTable).where(
                TranscriptChunkTable.video_id == video_id.value,
                TranscriptChunkTable.start_seconds <= seconds,
                TranscriptChunkTable.end_seconds >= seconds,
            )
            result = await session.execute(stmt)
            db_c = result.scalar_one_or_none()

            if not db_c:
                return None

            return TranscriptChunk(
                id=TranscriptChunkId(value=db_c.id),
                video_id=VideoId(value=db_c.video_id),
                text=db_c.text,
                timestamps=TimestampRange(
                    start_seconds=db_c.start_seconds,
                    end_seconds=db_c.end_seconds,
                ),
            )

    async def save_transcript(self, transcript: Transcript) -> None:
        """Persists or updates all transcript chunks for a video.

        Args:
            transcript: Domain Transcript object containing chunks.
        """
        logger.debug(
            "TranscriptRepository.save_transcript",
            video_id=transcript.video_id.value,
            chunk_count=len(transcript.chunks),
        )
        if not self.postgres_manager.session_factory:
            raise RuntimeError("Database pool not initialized.")

        async with self.postgres_manager.session_factory() as session:
            async with session.begin():
                for chunk in transcript.chunks:
                    db_chunk = TranscriptChunkTable(
                        id=chunk.id.value,
                        video_id=chunk.video_id.value,
                        text=chunk.text,
                        start_seconds=chunk.timestamps.start_seconds,
                        end_seconds=chunk.timestamps.end_seconds,
                    )
                    await session.merge(db_chunk)


class MockTranscriptRepository(ITranscriptRepository):
    pass
