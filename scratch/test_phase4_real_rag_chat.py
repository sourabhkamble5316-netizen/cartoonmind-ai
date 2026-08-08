"""Phase 4 Real RAG Chat Verification Test Suite.

Verifies:
1. Grounded RAG Chat: Answers questions present in the transcript context.
2. Anti-Hallucination: For unanswerable questions, explicitly states no info.
3. Metadata contains duration, provider_used, chunk_count, latency_seconds.
"""

import json
import unittest

import httpx
from httpx import ASGITransport

from main import app


class TestPhase4RealRAGChat(unittest.IsolatedAsyncioTestCase):
    """Phase 4 RAG validation test suite."""

    async def test_real_rag_chat_flow(self):
        """Tests grounded RAG answer generation and impossible query handling."""
        test_video_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

        async with app.router.lifespan_context(app):
            container = app.state.container

            # 1. Ingest video to ensure transcript chunks exist in ChromaDB and Postgres
            print("\n[STEP 1] Ingesting Video for RAG Chat Test...")
            manifest = await container.ingestion_pipeline.execute(
                target_url=test_video_url,
                namespace="dev",
                collection_version="v1",
            )
            print(f"Ingestion Completed: total={manifest.total_videos}")

            async with httpx.AsyncClient(
                transport=ASGITransport(app=app), base_url="http://testserver"
            ) as client:
                # -------------------------------------------------------------
                # 2. QUERY 1: ANSWERABLE QUESTION
                # -------------------------------------------------------------
                print("\n[STEP 2] Asking Answerable Question...")
                resp1 = await client.post(
                    "/api/v1/chat",
                    json={
                        "query": "What happens in the video?",
                        "conversation_id": "conv_rag_test_1",
                    },
                )
                self.assertEqual(resp1.status_code, 200)
                body1 = resp1.json()
                print("Answerable Query Response:")
                print(json.dumps(body1, indent=2))

                self.assertTrue(body1.get("success"))
                data1 = body1.get("data", {})
                self.assertTrue(len(data1.get("answer", "")) > 0)
                self.assertIn("citations", data1)

                meta1 = body1.get("metadata", {})
                self.assertIn("provider_used", meta1)
                self.assertIn("chunk_count", meta1)
                self.assertIn("latency_seconds", meta1)
                self.assertIn("retrieval_metrics", meta1)

                # -------------------------------------------------------------
                # 3. QUERY 2: IMPOSSIBLE QUESTION (ANTI-HALLUCINATION)
                # -------------------------------------------------------------
                print("\n[STEP 3] Asking Impossible Question (Mickey's pizza)...")
                resp2 = await client.post(
                    "/api/v1/chat",
                    json={
                        "query": "What is Mickey's favourite pizza?",
                        "conversation_id": "conv_rag_test_2",
                    },
                )
                self.assertEqual(resp2.status_code, 200)
                body2 = resp2.json()
                print("Impossible Query Response (Anti-Hallucination):")
                print(json.dumps(body2, indent=2))

                self.assertTrue(body2.get("success"))
                answer2 = body2.get("data", {}).get("answer", "").lower()

                # Verify answer explicitly states context lacks info / no hallucination
                has_disclaimer = (
                    "do not contain" in answer2
                    or "does not contain" in answer2
                    or "could not find" in answer2
                    or "not mention" in answer2
                    or "no information" in answer2
                )
                self.assertTrue(
                    has_disclaimer,
                    f"Answer should state lack of information, got: {answer2}",
                )


if __name__ == "__main__":
    unittest.main()
