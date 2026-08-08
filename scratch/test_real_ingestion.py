"""Real Ingestion Integration Test for Neon PostgreSQL & asyncpg compatibility.

Exercises:
1. FastAPI startup & Container initialization.
2. Real POST /api/v1/ingest request using YouTube video target URL.
3. Polling job status until completion or failure.
4. Verifying metadata persistence in PostgreSQL database.
"""

import asyncio
import sys

import httpx
from httpx import ASGITransport

from cartoonmind.domain.models import VideoId
from main import app


async def main():
    print("=== STARTING REAL YOUTUBE INGESTION TEST ===")

    async with app.router.lifespan_context(app):
        container = app.state.container

        async with httpx.AsyncClient(
            transport=ASGITransport(app=app), base_url="http://testserver"
        ) as client:
            # 1. Health check
            resp = await client.get("/ready")
            print(f"Health Status: {resp.status_code} {resp.json()}")

            # 2. Trigger Real Ingestion
            # Me at the zoo (19s)
            test_url = "https://www.youtube.com/watch?v=jNQXAC9IVRw"
            print(f"Submitting ingestion for: {test_url}")

            ingest_resp = await client.post(
                "/api/v1/ingest",
                json={
                    "youtube_url": test_url,
                    "namespace": "real_test",
                    "collection_version": "v1",
                    "force_reindex": True,
                },
            )
            print(f"Ingest API Response Status: {ingest_resp.status_code}")
            ingest_body = ingest_resp.json()
            print(f"Ingest Body: {ingest_body}")

            if not ingest_body.get("success"):
                print(f"[FAIL] Ingestion submission failed: {ingest_body}")
                sys.exit(1)

            job_id = ingest_body["data"]["job_id"]
            print(f"Job ID: {job_id}. Polling status...")

            # 3. Poll job status
            completed = False
            for _ in range(60):  # Poll up to 30 seconds
                status_resp = await client.get(f"/api/v1/jobs/{job_id}")
                status_body = status_resp.json()
                state = status_body["data"]["state"]
                stage = status_body["data"]["current_stage"]
                print(f" - State: {state} | Stage: {stage}")

                if state.upper() == "COMPLETED":
                    completed = True
                    break
                elif state.upper() in ("FAILED", "CANCELLED"):
                    err = status_body["data"].get("error_message")
                    print(
                        f"\n[PIPELINE FAILURE] Ingestion job failed at stage"
                        f" '{stage}'. Error: {err}"
                    )
                    break
                await asyncio.sleep(0.5)

            # 4. Verify PostgreSQL persistence if video metadata was processed
            print("\nChecking PostgreSQL database persistence...")
            try:
                video_res = await container.metadata_repository.get_by_id(
                    VideoId(value="jNQXAC9IVRw")
                )
                if video_res:
                    print("[PASS] Video metadata successfully persisted in PostgreSQL!")
                    print(f" - Video Title: {video_res.title}")
                    print(f" - Channel ID: {video_res.channel_id.value}")
                else:
                    print("[INFO] Video metadata not found in DB yet.")
            except Exception as ex:
                print(f"[FAIL] Error querying PostgreSQL metadata repository: {ex}")
                raise ex

            if completed:
                print("\n=== REAL INGESTION TEST PASSED COMPLETELY ===")
            else:
                print("\n=== REAL INGESTION TEST HALTED AT FAILURE STAGE ===")


if __name__ == "__main__":
    asyncio.run(main())
