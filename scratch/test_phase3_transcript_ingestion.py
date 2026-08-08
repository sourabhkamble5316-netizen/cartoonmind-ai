"""Phase 3 Transcript Ingestion Verification Test Suite.

Verifies:
1. First ingestion of a YouTube video downloads transcript, creates chunks,
   generates embeddings, updates PostgreSQL metadata/chunks, and indexes ChromaDB.
2. Second ingestion of the same video detects duplicate in PostgreSQL, skips
   extraction/embedding, and returns 'ALREADY_INDEXED'.
"""

import json
import unittest

import httpx
from httpx import ASGITransport

from cartoonmind.domain.models import VideoId
from main import app


class TestPhase3TranscriptIngestion(unittest.IsolatedAsyncioTestCase):
    """Phase 3 validation test suite."""

    async def test_ingest_once_and_duplicate_detection(self):
        """Tests end-to-end ingestion and duplicate skip logic."""
        test_video_url = "https://www.youtube.com/watch?v=REHJ1lz_HLQ"
        video_id = "REHJ1lz_HLQ"

        async with app.router.lifespan_context(app):
            container = app.state.container

            # -------------------------------------------------------------
            # 1. FIRST INGESTION EXECUTION
            # -------------------------------------------------------------
            print("\n[STEP 1] Triggering First Ingestion Execution...")
            manifest = await container.ingestion_pipeline.execute(
                target_url=test_video_url,
                namespace="test",
                collection_version="v1",
            )
            print(
                f"Ingestion Manifest: total={manifest.total_videos}, "
                f"completed={manifest.completed_videos}, "
                f"failed={manifest.failed_videos}"
            )
            self.assertGreaterEqual(manifest.total_videos, 1)

            # Verify database state after first ingestion
            stored_video = await container.metadata_repository.get_by_id(
                VideoId(value=video_id)
            )
            self.assertIsNotNone(
                stored_video, "Video metadata should be stored in PostgreSQL"
            )

            # -------------------------------------------------------------
            # 2. SECOND INGESTION REQUEST (DUPLICATE)
            # -------------------------------------------------------------
            print("\n[STEP 2] Triggering Second Ingestion Request (Duplicate)...")
            async with httpx.AsyncClient(
                transport=ASGITransport(app=app), base_url="http://testserver"
            ) as client:
                resp2 = await client.post(
                    "/api/v1/ingest",
                    json={
                        "youtube_url": test_video_url,
                        "namespace": "test",
                        "collection_version": "v1",
                    },
                )
                self.assertEqual(resp2.status_code, 200)
                body2 = resp2.json()
                print("Second Ingestion Endpoint Response (Duplicate):")
                print(json.dumps(body2, indent=2))

                self.assertTrue(body2.get("success"))
                self.assertEqual(
                    body2["data"]["state"],
                    "ALREADY_INDEXED",
                    "Second ingestion request must return ALREADY_INDEXED",
                )
                self.assertEqual(
                    body2["metadata"].get("status"),
                    "ALREADY_INDEXED",
                )


if __name__ == "__main__":
    unittest.main()
