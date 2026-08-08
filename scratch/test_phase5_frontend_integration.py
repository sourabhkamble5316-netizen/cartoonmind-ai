"""Phase 5 Frontend API Connection End-to-End Test Suite.

Verifies:
1. Search Page Flow: GET /api/v1/youtube/search returns top videos.
2. Ingest Page Flow: POST /api/v1/ingest handles duplicate indexing.
3. Chat Page Flow: POST /api/v1/chat returns grounded answer & provider.
"""

import json
import unittest

import httpx
from httpx import ASGITransport

from main import app


class TestPhase5FrontendIntegration(unittest.IsolatedAsyncioTestCase):
    """Phase 5 Frontend API integration test suite."""

    async def test_frontend_user_flows(self):
        """Executes all 3 required frontend user flows end-to-end."""
        async with app.router.lifespan_context(app):
            async with httpx.AsyncClient(
                transport=ASGITransport(app=app), base_url="http://testserver"
            ) as client:
                # -------------------------------------------------------------
                # FLOW 1: SEARCH PAGE (GET /api/v1/youtube/search)
                # -------------------------------------------------------------
                print("\n[FLOW 1] Executing Search Page Flow...")
                search_resp = await client.get(
                    "/api/v1/youtube/search?q=Mickey+Mouse&limit=5"
                )
                self.assertEqual(search_resp.status_code, 200)
                search_body = search_resp.json()
                print("YouTube Search Results Count:", len(search_body.get("data", [])))
                self.assertTrue(search_body.get("success"))
                self.assertTrue(len(search_body.get("data", [])) > 0)

                first_video = search_body["data"][0]
                video_id = first_video["video_id"]
                clean_title = first_video["title"].encode("ascii", "ignore").decode()
                print(f"Selected Video: '{clean_title}' (ID: {video_id})")

                # -------------------------------------------------------------
                # FLOW 2: INGEST PAGE (POST /api/v1/ingest)
                # -------------------------------------------------------------
                print(f"\n[FLOW 2] Executing Ingestion Flow for video '{video_id}'...")
                ingest_resp = await client.post(
                    "/api/v1/ingest",
                    json={
                        "youtube_url": video_id,
                        "namespace": "dev",
                        "collection_version": "v1",
                    },
                )
                self.assertEqual(ingest_resp.status_code, 200)
                ingest_body = ingest_resp.json()
                print("Ingestion Response:")
                print(json.dumps(ingest_body, indent=2))
                self.assertTrue(ingest_body.get("success"))
                self.assertIn(
                    ingest_body["data"]["state"],
                    ["PENDING", "COMPLETED", "ALREADY_INDEXED"],
                )

                # -------------------------------------------------------------
                # FLOW 3: CHAT PAGE (POST /api/v1/chat)
                # -------------------------------------------------------------
                print("\n[FLOW 3] Executing Chat Page Flow: POST /api/v1/chat...")
                chat_resp = await client.post(
                    "/api/v1/chat",
                    json={
                        "query": "What happens in the video?",
                        "conversation_id": "conv_frontend_phase5_test",
                    },
                )
                self.assertEqual(chat_resp.status_code, 200)
                chat_body = chat_resp.json()
                print("Chat Response Payload:")
                print(json.dumps(chat_body, indent=2))

                self.assertTrue(chat_body.get("success"))
                data = chat_body.get("data", {})
                self.assertTrue(len(data.get("answer", "")) > 0)
                self.assertIn("citations", data)

                meta = chat_body.get("metadata", {})
                self.assertIn("provider_used", meta)
                print(f"Provider Used: {meta.get('provider_used')}")
                print(f"Citations Count: {len(data.get('citations', []))}")


if __name__ == "__main__":
    unittest.main()
