"""End-to-End Integration Validation for CartoonMind AI.

Executes a thread-safe, single-event-loop async integration workflow using
httpx.AsyncClient and unittest.IsolatedAsyncioTestCase:

1. Verifies health endpoints (/health, /ready, /live).
2. Validates Redis client state storage, reading, and cleanup.
3. Patches the ingestion pipeline discovery/extraction layers & AI services.
4. Submits an ingestion request and polls job state until COMPLETED.
5. Verifies PostgreSQL persistence of metadata and transcript chunks.
6. Verifies ChromaDB collection count.
7. Performs semantic search validation.
8. Performs chat query validation (validating citations, metrics, request_id, etc.).
9. Performs streaming (SSE) chat event stream validation.
"""

import asyncio
import unittest
from datetime import datetime
from unittest.mock import AsyncMock, MagicMock

import httpx
from httpx import ASGITransport

from cartoonmind.domain.models import ChannelId, Video, VideoId
from main import app


class TestEndToEndIntegration(unittest.IsolatedAsyncioTestCase):
    """End-to-End integration test validating real system components."""

    async def test_complete_application_flow(self) -> None:
        print("\n=== STARTING END-TO-END FLOW VALIDATION ===")

        # Trigger FastAPI app startup lifespan manually to initialize DI container
        async with app.router.lifespan_context(app):
            container = app.state.container
            pipeline = container.ingestion_pipeline

            async with httpx.AsyncClient(
                transport=ASGITransport(app=app), base_url="http://testserver"
            ) as client:
                # 1. Health Probe Check at the beginning of the integration suite
                print("\n1. Validating health, ready, and live endpoints...")
                resp_live = await client.get("/live")
                self.assertEqual(resp_live.status_code, 200)
                resp_ready = await client.get("/ready")
                self.assertEqual(resp_ready.status_code, 200)
                resp_health = await client.get("/health")
                self.assertEqual(resp_health.status_code, 200)
                print(
                    "[PASS] System health, ready, and live probes validated"
                    " successfully."
                )

                # 2. Validate Redis client state persistence and cleanup
                print("\n2. Validating Redis caching state persistence and cleanup...")
                redis_client = await container.redis_manager.get_client()
                await redis_client.set("e2e_test_redis_key", "active_session")
                val = await redis_client.get("e2e_test_redis_key")
                val_str = val.decode("utf-8") if isinstance(val, bytes) else val
                self.assertEqual(val_str, "active_session")
                await redis_client.delete("e2e_test_redis_key")
                val_after = await redis_client.get("e2e_test_redis_key")
                self.assertIsNone(val_after)
                print("[PASS] Redis state write, read, and deletion cleanup validated.")

                # 3. Mocks for network and LLM layers
                print("\n3. Setting up mocked dependencies...")
                mock_video = Video(
                    id=VideoId(value="v_e2e_test_001"),
                    channel_id=ChannelId(value="ch_e2e_test_001"),
                    title="E2E Mickey Mouse Steamboat Willie Demo",
                    duration_seconds=180,
                    view_count=1000,
                    published_at=datetime.utcnow(),
                    thumbnail_url="https://thumb.yt/e2e.png",
                    description="End-to-End integration test video asset",
                )

                # Keep references to restore later
                original_discovery = pipeline.discovery_service
                original_extractor = pipeline.transcript_extractor
                original_planner_plan = container.planner_service.plan
                original_generate_response = (
                    container.generator_service.generate_response
                )
                original_evaluate_run = container.evaluation_service.evaluate_run

                # Setup Mock discovery and transcript extractor
                pipeline.discovery_service = MagicMock()
                pipeline.discovery_service.validate_target_url.return_value = True
                pipeline.discovery_service.resolve_target = AsyncMock(
                    return_value=[mock_video]
                )

                pipeline.transcript_extractor = MagicMock()
                pipeline.transcript_extractor.extract_transcript = AsyncMock(
                    return_value=(
                        [
                            {
                                "text": ("Mickey Mouse whistles and sails the boat."),
                                "start_seconds": 0.0,
                                "end_seconds": 5.0,
                            },
                            {
                                "text": "Pete tells him to leave the deck.",
                                "start_seconds": 5.0,
                                "end_seconds": 10.0,
                            },
                        ],
                        "MockProvider",
                    )
                )

                # Patch PlannerService.plan
                from cartoonmind.application.planner.planner_models import (
                    PlannerResult,
                )
                from cartoonmind.domain.models import (
                    RetrievalType,
                    Score,
                    SearchType,
                )

                mock_plan = PlannerResult(
                    success=True,
                    intent="chat",
                    search_type=SearchType.HYBRID,
                    retrieval_strategy=RetrievalType.VECTOR,
                    query_rewrite="Who whistles on the boat?",
                    top_k=3,
                    confidence=Score(value=1.0),
                    reasoning="E2E test plan.",
                )
                container.planner_service.plan = AsyncMock(return_value=mock_plan)

                # Patch GeneratorService.generate_response
                from cartoonmind.application.generator.generator_models import (
                    Citation,
                    GeneratedAnswer,
                    GeneratorMetadata,
                    GeneratorResult,
                    GeneratorStatistics,
                )

                mock_citation = Citation(
                    chunk_id="chunk_abc_123",
                    video_id="v_e2e_test_001",
                    video_title="E2E Mickey Mouse Steamboat Willie Demo",
                    start_time_seconds=2.5,
                    text_snippet="Mickey Mouse whistles and sails the boat.",
                )
                mock_gen_result = GeneratorResult(
                    success=True,
                    answer=GeneratedAnswer(
                        raw_content="Mickey Mouse whistles and sails the boat.",
                        formatted_content=("Mickey Mouse whistles and sails the boat."),
                        citations=[mock_citation],
                    ),
                    metadata=GeneratorMetadata(
                        query="Who whistles on the boat?",
                        model_name="gemini-2.0-flash",
                        statistics=GeneratorStatistics(
                            prompt_tokens=100,
                            completion_tokens=10,
                            latency_seconds=0.1,
                            cache_hit=False,
                        ),
                    ),
                )
                container.generator_service.generate_response = AsyncMock(
                    return_value=mock_gen_result
                )

                # Patch EvaluationService.evaluate_run to avoid rate limit checks
                from cartoonmind.application.evaluation.evaluation_models import (
                    EvaluationMetadata,
                    EvaluationMetric,
                    EvaluationResult,
                    EvaluationStatistics,
                )

                mock_eval_result = EvaluationResult(
                    success=True,
                    metrics=[
                        EvaluationMetric(
                            name="faithfulness",
                            value=0.9,
                            threshold=0.7,
                            passed=True,
                            reasoning="Good alignment",
                        ),
                        EvaluationMetric(
                            name="answer_relevance",
                            value=0.85,
                            threshold=0.7,
                            passed=True,
                            reasoning="Highly relevant",
                        ),
                    ],
                    benchmarks={},
                    metadata=EvaluationMetadata(
                        model_used="gemini-2.0-flash",
                        statistics=EvaluationStatistics(
                            execution_latency_seconds=0.05,
                            passed_count=2,
                            failed_count=0,
                            cache_hit=False,
                        ),
                    ),
                )
                mock_eval_dump = mock_eval_result.model_dump()
                mock_eval_dump["scores"] = {
                    "faithfulness": 0.9,
                    "answer_relevance": 0.85,
                    "context_precision": 0.82,
                }
                mock_eval_obj = MagicMock()
                mock_eval_obj.model_dump.return_value = mock_eval_dump
                container.evaluation_service.evaluate_run = AsyncMock(
                    return_value=mock_eval_obj
                )

                try:
                    # 4. Trigger Ingestion via POST /api/v1/ingest
                    print("\n4. Submitting Ingestion request...")
                    ingest_resp = await client.post(
                        "/api/v1/ingest",
                        json={
                            "youtube_url": (
                                "https://www.youtube.com/watch?v=v_e2e_test_001"
                            ),
                            "namespace": "e2e_test",
                            "collection_version": "v1",
                        },
                    )
                    self.assertEqual(ingest_resp.status_code, 200)
                    ingest_body = ingest_resp.json()
                    self.assertTrue(ingest_body["success"])
                    job_id = ingest_body["data"]["job_id"]
                    print(f"[PASS] Ingestion job submitted: {job_id}")

                    # 5. Poll job status until complete
                    print("\n5. Polling ingestion job status...")
                    completed = False
                    for _ in range(30):  # Poll for up to 15 seconds
                        status_resp = await client.get(f"/api/v1/jobs/{job_id}")
                        self.assertEqual(status_resp.status_code, 200)
                        status_body = status_resp.json()
                        self.assertTrue(status_body["success"])
                        state = status_body["data"]["state"]
                        print(f" - Job State: {state}")
                        if state.upper() == "COMPLETED":
                            completed = True
                            break
                        elif state.upper() in ("FAILED", "CANCELLED"):
                            self.fail(
                                f"Job finished in state: {state}. Error:"
                                f" {status_body['data'].get('error_message')}"
                            )
                        await asyncio.sleep(0.5)

                    self.assertTrue(completed, "Ingestion job timed out.")
                    print("[PASS] Ingestion job completed successfully.")

                    # Verify job manager task cleanup
                    self.assertNotIn(
                        job_id, container.background_job_manager._active_tasks
                    )
                    print("[PASS] Background job task cleanup validated.")

                    # 6. Verify PostgreSQL persistence of videos and transcript chunks
                    print("\n6. Verifying PostgreSQL persistence...")
                    video_res = await container.metadata_repository.get_by_id(
                        VideoId(value="v_e2e_test_001")
                    )
                    self.assertIsNotNone(video_res)
                    self.assertEqual(
                        video_res.title,
                        "E2E Mickey Mouse Steamboat Willie Demo",
                    )

                    chunks_res = (
                        await container.transcript_repository.get_transcript_chunks(
                            VideoId(value="v_e2e_test_001")
                        )
                    )
                    self.assertGreater(len(chunks_res), 0)
                    self.assertIn(
                        "Mickey Mouse whistles and sails the boat.",
                        chunks_res[0].text,
                    )
                    print(
                        "[PASS] Video metadata and transcript chunks persisted"
                        " in PostgreSQL."
                    )

                    # 7. Verify ChromaDB vector counts after indexing
                    print("\n7. Verifying ChromaDB vector counts...")
                    active_col = (
                        await container.chroma_vector_store.get_active_collection_name()
                    )
                    count = await container.chroma_vector_store.count(active_col)
                    self.assertGreater(count, 0)
                    print(f" - Active Collection '{active_col}' count: {count}")
                    print("[PASS] Vector indexing count validation complete.")

                    # 8. Vector Index Assertions (Semantic Search)
                    print("\n8. Verifying ChromaDB Semantic Retrieval...")
                    search_results = await client.post(
                        "/api/v1/search",
                        json={
                            "query": "Mickey Mouse sails the boat",
                            "top_k": 3,
                        },
                    )
                    self.assertEqual(search_results.status_code, 200)
                    search_body = search_results.json()
                    self.assertTrue(search_body["success"])
                    self.assertGreater(len(search_body["data"]), 0)
                    best_match = search_body["data"][0]
                    print(
                        " [PASS] Semantic search match found:"
                        f" '{best_match['text_snippet']}' (Score:"
                        f" {best_match['score']:.4f})"
                    )

                    # 9. Chat Generation and LangGraph Pipeline
                    # (Non-streaming validation)
                    print("\n9. Verifying Chat Assistant & LangGraph Pipeline...")
                    chat_response = await client.post(
                        "/api/v1/chat",
                        json={
                            "query": "Who whistles on the boat?",
                            "history": [],
                            "stream": False,
                            "conversation_id": "e2e_conv_1",
                        },
                    )
                    self.assertEqual(chat_response.status_code, 200)
                    chat_body = chat_response.json()
                    self.assertTrue(chat_body["success"])
                    self.assertIsNotNone(chat_body["request_id"])
                    self.assertIsNotNone(chat_body["correlation_id"])
                    self.assertIsNotNone(chat_body["data"]["answer"])

                    # Validate citations
                    self.assertGreater(len(chat_body["data"]["citations"]), 0)
                    citation = chat_body["data"]["citations"][0]
                    self.assertEqual(citation["chunk_id"], "chunk_abc_123")
                    self.assertEqual(citation["video_id"], "v_e2e_test_001")

                    # Validate evaluation metrics
                    self.assertGreater(
                        chat_body["data"]["evaluation_metrics"]["faithfulness"],
                        0.0,
                    )

                    print(
                        "[PASS] Non-streaming chat answer, citations, metrics,"
                        " and tracking IDs validated."
                    )

                    # 10. Add streaming (SSE) chat validation
                    print("\n10. Verifying Streaming (SSE) Chat Event Stream...")
                    async with client.stream(
                        "POST",
                        "/api/v1/chat",
                        json={
                            "query": "Who whistles on the boat?",
                            "history": [],
                            "stream": True,
                            "conversation_id": "e2e_conv_1",
                        },
                    ) as chat_stream:
                        self.assertEqual(chat_stream.status_code, 200)
                        events = []
                        async for line in chat_stream.aiter_lines():
                            if line.startswith("event:"):
                                events.append(line)

                        # Verify we got the pipeline events
                        self.assertTrue(any("stage_started" in ev for ev in events))
                        self.assertTrue(any("stage_completed" in ev for ev in events))
                        self.assertTrue(any("runtime_completed" in ev for ev in events))
                        print(
                            "[PASS] Streaming SSE chat event flow validated"
                            " successfully."
                        )

                finally:
                    # Restore original dependencies to keep container clean
                    # in all circumstances
                    pipeline.discovery_service = original_discovery
                    pipeline.transcript_extractor = original_extractor
                    container.planner_service.plan = original_planner_plan
                    container.generator_service.generate_response = (
                        original_generate_response
                    )
                    container.evaluation_service.evaluate_run = original_evaluate_run
                    print(
                        "\n=== CLEANUP COMPLETE: Patched dependencies"
                        " successfully restored ==="
                    )


if __name__ == "__main__":
    unittest.main()
