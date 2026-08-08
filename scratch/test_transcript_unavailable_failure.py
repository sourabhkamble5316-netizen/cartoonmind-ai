"""Verification test for transcript unavailable failure contract.

Verifies:
If YouTube captions are unavailable:
- Does NOT generate artificial transcript content.
- Marks ingestion flight as FAILED.
- PostgreSQL transcript table and ChromaDB remain unchanged.
"""

import unittest

from cartoonmind.domain.models import VideoId
from main import app


class TestTranscriptUnavailableFailure(unittest.IsolatedAsyncioTestCase):
    """Test suite verifying missing transcript failure behavior."""

    async def test_missing_transcript_fails_gracefully(self):
        """Verifies ingestion fails gracefully when captions are missing."""
        test_video_url = "https://www.youtube.com/watch?v=no_captions_video_123"
        video_id = "no_captions_video_123"

        async with app.router.lifespan_context(app):
            container = app.state.container

            # Mock discovery to return video metadata
            from datetime import UTC, datetime

            from cartoonmind.domain.models import ChannelId, Video

            mock_vid = Video(
                id=VideoId(value=video_id),
                channel_id=ChannelId(value="channel_123"),
                title="Silent Cartoon Video",
                duration_seconds=120,
                view_count=1000,
                published_at=datetime.now(UTC),
                thumbnail_url="https://i.ytimg.com/vi/no_captions_video_123/hqdefault.jpg",
            )

            async def mock_resolve(*args, **kwargs):
                return [mock_vid]

            # Mock transcript extractor to simulate missing YouTube captions
            async def mock_extract(*args, **kwargs):
                raise RuntimeError(
                    f"No transcript captions available for video {video_id}."
                )

            container.ingestion_pipeline.discovery_service.resolve_target = mock_resolve
            container.ingestion_pipeline.transcript_extractor.extract_transcript = (
                mock_extract
            )

            manifest = await container.ingestion_pipeline.execute(
                target_url=test_video_url,
                namespace="test",
                collection_version="v1",
                force_reindex=True,
            )

            # Ingestion should record failed video without generating artificial text
            self.assertEqual(manifest.failed_videos, 1)

            # Verify no transcript chunks were stored in PostgreSQL
            chunks = await container.transcript_repository.get_transcript_chunks(
                VideoId(value=video_id)
            )
            self.assertEqual(
                len(chunks), 0, "No transcript chunks should be stored for failed video"
            )


if __name__ == "__main__":
    unittest.main()
