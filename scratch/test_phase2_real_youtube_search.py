"""Phase 2 Real YouTube Search Verification Test Suite.

Verifies:
1. Real YouTube search returns top 10 English cartoon video results.
2. Contains all 5 required fields: title, channel, thumbnail, video_id, views.
3. Tests REST endpoint GET /api/v1/youtube/search.
"""

import unittest

import httpx
from httpx import ASGITransport

from cartoonmind.infrastructure.ingestion.youtube_discovery_service import (
    YouTubeDiscoveryService,
)
from main import app


class TestPhase2RealYouTubeSearch(unittest.IsolatedAsyncioTestCase):
    """Phase 2 validation test suite."""

    async def test_1_youtube_discovery_service_search(self):
        """Verifies YouTubeDiscoveryService search_youtube_cartoons method directly."""
        discovery = YouTubeDiscoveryService()
        results = await discovery.search_youtube_cartoons(
            "Mickey Mouse", max_results=10
        )

        self.assertGreaterEqual(len(results), 1)
        self.assertLessEqual(len(results), 10)

        # Check all 5 required fields on each result item
        for item in results:
            self.assertIn("title", item)
            self.assertIn("channel", item)
            self.assertIn("thumbnail", item)
            self.assertIn("video_id", item)
            self.assertIn("views", item)
            self.assertTrue(len(item["title"]) > 0)
            self.assertTrue(len(item["video_id"]) > 0)

    async def test_2_youtube_search_api_endpoint(self):
        """Verifies GET /api/v1/youtube/search HTTP endpoint."""
        async with app.router.lifespan_context(app):
            async with httpx.AsyncClient(
                transport=ASGITransport(app=app), base_url="http://testserver"
            ) as client:
                resp = await client.get(
                    "/api/v1/youtube/search", params={"q": "Mickey Mouse", "limit": 10}
                )
                self.assertEqual(resp.status_code, 200)
                body = resp.json()

                self.assertTrue(body.get("success"))
                data = body.get("data", [])
                self.assertGreaterEqual(len(data), 1)
                self.assertLessEqual(len(data), 10)

                first = data[0]
                self.assertIn("title", first)
                self.assertIn("channel", first)
                self.assertIn("thumbnail", first)
                self.assertIn("video_id", first)
                self.assertIn("views", first)


if __name__ == "__main__":
    unittest.main()
