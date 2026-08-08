"""Smoke test suite for validating CartoonMind AI production infrastructure.

Validates:
1. DI container startup and initialization.
2. PostgreSQL connection check.
3. Redis client connection ping.
4. ChromaDB connection status.
5. Google LLM and Embedding provider connection checks.
6. FastAPI endpoints (/health, /ready, /live) via TestClient.

Completes in under one minute, returns 0 on success, 1 on failure.
"""

import asyncio
import sys
import time

from fastapi.testclient import TestClient

from cartoonmind.config import Settings
from cartoonmind.infrastructure.container import Container
from main import app


async def run_smoke_tests() -> bool:
    print("=== STARTING CARTOONMIND AI INFRASTRUCTURE SMOKE TEST ===")
    start_time = time.time()
    all_passed = True
    results: dict[str, bool] = {}

    settings = Settings()
    container = Container(settings)

    # 1. Test Container Initialization & Startup
    print("\n1. Testing DI Container Startup & Lifecycles...")
    try:
        await container.initialize()
        results["DI Container Init"] = True
        print("[PASS] DI Container successfully initialized.")
    except Exception as e:
        results["DI Container Init"] = False
        print(f"[FAIL] DI Container initialization failed: {e}")
        all_passed = False

    # 2. Test PostgreSQL Connectivity
    if results.get("DI Container Init"):
        print("\n2. Testing PostgreSQL Connectivity...")
        try:
            postgres_healthy = await container.postgres_manager.check_health()
            results["PostgreSQL Conn"] = postgres_healthy
            if postgres_healthy:
                print("[PASS] PostgreSQL connectivity operational.")
            else:
                print("[FAIL] PostgreSQL connectivity is down.")
                all_passed = False
        except Exception as e:
            results["PostgreSQL Conn"] = False
            print(f"[FAIL] PostgreSQL connection failed: {e}")
            all_passed = False

    # 3. Test Redis Connectivity
    if results.get("DI Container Init"):
        print("\n3. Testing Redis Connectivity...")
        try:
            redis_healthy = await container.redis_manager.check_health()
            results["Redis Conn"] = redis_healthy
            if redis_healthy:
                print("[PASS] Redis connectivity operational.")
            else:
                print("[FAIL] Redis connectivity is down.")
                all_passed = False
        except Exception as e:
            results["Redis Conn"] = False
            print(f"[FAIL] Redis ping failed: {e}")
            all_passed = False

    # 4. Test ChromaDB Connectivity
    if results.get("DI Container Init"):
        print("\n4. Testing ChromaDB Connectivity...")
        try:
            chroma_healthy = await container.chroma_vector_store.health()
            results["ChromaDB Conn"] = chroma_healthy
            if chroma_healthy:
                print("[PASS] ChromaDB client heartbeat received.")
            else:
                print("[FAIL] ChromaDB client failed health check.")
                all_passed = False
        except Exception as e:
            results["ChromaDB Conn"] = False
            print(f"[FAIL] ChromaDB heartbeat failed: {e}")
            all_passed = False

    # 5. Test Google LLM Provider Health
    if results.get("DI Container Init"):
        print("\n5. Testing Google LLM Provider Health Check...")
        try:
            prov = container.model_gateway.registry.get("google")
            llm_healthy = await prov.health() if prov else False
            results["Google LLM Health"] = llm_healthy
            if llm_healthy:
                print("[PASS] Google Gemini LLM API online.")
            else:
                print(
                    "[FAIL] Google Gemini LLM API reports degraded or unhealthy status."
                )
                all_passed = False
        except Exception as e:
            results["Google LLM Health"] = False
            print(f"[FAIL] Google Gemini LLM health check failed: {e}")
            all_passed = False

    # 6. Test Google Embedding Provider Health
    if results.get("DI Container Init"):
        print("\n6. Testing Google Embedding Provider Health Check...")
        try:
            prov = container.embedding_service.registry.get("google")
            emb_healthy = await prov.health() if prov else False
            results["Google Embedding Health"] = emb_healthy
            if emb_healthy:
                print("[PASS] Google embedding provider online.")
            else:
                print(
                    "[FAIL] Google embedding provider reports degraded or"
                    " unhealthy status."
                )
                all_passed = False
        except Exception as e:
            results["Google Embedding Health"] = False
            print(f"[FAIL] Google embedding provider health check failed: {e}")
            all_passed = False

    # Clean up DI Container references
    await container.shutdown()

    # 7. Test FastAPI Endpoints (/health, /ready, /live) via TestClient
    print("\n7. Testing FastAPI REST Health Probe Endpoints...")
    try:
        with TestClient(app) as client:
            # /live
            resp_live = client.get("/live")
            results["/live Endpoint"] = resp_live.status_code == 200
            if resp_live.status_code == 200:
                print("[PASS] /live returned 200 OK.")
            else:
                print(f"[FAIL] /live returned status {resp_live.status_code}.")
                all_passed = False

            # /ready
            resp_ready = client.get("/ready")
            results["/ready Endpoint"] = resp_ready.status_code == 200
            if resp_ready.status_code == 200:
                print("[PASS] /ready returned 200 OK.")
            else:
                print(f"[FAIL] /ready returned status {resp_ready.status_code}.")
                all_passed = False

            # /health
            resp_health = client.get("/health")
            results["/health Endpoint"] = resp_health.status_code == 200
            if resp_health.status_code == 200:
                print("[PASS] /health returned 200 OK.")
            else:
                print(f"[FAIL] /health returned status {resp_health.status_code}.")
                all_passed = False
    except Exception as e:
        results["FastAPI Endpoints"] = False
        print(f"[FAIL] FastAPI endpoints smoke validation error: {e}")
        all_passed = False

    duration = time.time() - start_time
    print("\n=== SMOKE TEST SUMMARY ===")
    print(f"Elapsed Time: {duration:.2f}s")
    for check, ok in results.items():
        status = "PASS" if ok else "FAIL"
        print(f" - {check:30}: {status}")

    print("=========================================================")
    return all_passed


if __name__ == "__main__":
    success = asyncio.run(run_smoke_tests())
    sys.exit(0 if success else 1)
