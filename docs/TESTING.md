# CartoonMind AI — Testing & Live Validation

This document describes the test harness, TypeScript checks, and live verification suites for CartoonMind AI.

---

## 1. Test Architecture

The project maintains three testing scopes:
1.  **Unit Tests**: Validate parsing, ranking, and business logic offline (uses mocks where needed).
2.  **TypeScript Static Compilation**: Validates typesafety across all Next.js page components, stores, and API definitions.
3.  **Live Integration Validation**: An end-to-end automated script validating the live container stack.

---

## 2. Running the Test Suites

### Unit Tests
Execute backend pytest suites inside the Docker container:
```bash
docker compose exec -e PYTHONPATH=. backend uv run pytest
```
*   **Discovery Query Parser tests**: Verifies intent phrase stripping, lone stopword cleanup, limit filters, and franchise matching.
*   **YouTube Discovery Search tests**: Verifies sorting, limiting, and caching logic.

### TypeScript Compilation Checks
Verify frontend Next.js compilation:
```bash
cmd /c "cd frontend && npx tsc --noEmit"
```
*   Ensures zero typescript errors exist before builds.

### Live Integration Suite
Verify the running containerized application stack:
```bash
python -u scratch/sprint2_live_test_v2.py
```
This runs 9 phases of integration tests against the live `http://localhost:8000` REST API.

---

## 3. Live Integration Test Phases

The live test script executes the following assertions:

1.  **PHASE 1: HEALTH CHECKS (`GET /health`)**
    *   Verifies Postgres, Redis, ChromaDB, and Google Gemini API health statuses.
2.  **PHASE 2: DISCOVERY SEARCH (`GET /youtube/search`)**
    *   Assures natural-language query parameter mapping (`limit`, `min_views`, `sort`, `franchise`) works.
3.  **PHASE 3: ASYNCHRONOUS INGESTION (`POST /ingest`)**
    *   Submits video IDs and monitors progress percentages through `GET /jobs/{id}`.
    *   Gracefully handles geo-blocked or restricted YouTube downloads by using database fallbacks.
4.  **PHASE 4: VIDEOS LIST (`GET /videos`)**
    *   Ensures newly indexed videos appear in the catalog.
5.  **PHASE 5: VIDEO DETAIL & AI ENRICHMENT (`GET /videos/{id}`)**
    *   Checks JSON schema extraction and parsing inside `description`.
6.  **PHASE 6: SEMANTIC SEARCH (`POST /search`)**
    *   Tests cosine vector similarity and segment offsets lookup in ChromaDB.
7.  **PHASE 7: RECOMMENDATIONS (`GET /videos/{id}/recommendations`)**
    *   Assures similar video suggestions are returned with scores and matching reasons.
8.  **PHASE 8: GROUNDED CHAT QA (`POST /chat`)**
    *   Checks LLM response grounding and structured citation metadata.
9.  **PHASE 9: ANALYTICS (`GET /analytics/dashboard`)**
    *   Verifies aggregate calculation query metrics.

---

## 4. Current Validated Verification Results

As reported in the Sprint 2.5 completion report, all live validation checks passed:

*   **Pytest Unit Tests**: `15/15` backend tests passed.
*   **Next.js Type-checks**: `0` compiler errors.
*   **Live Integration Suite (`sprint2_live_test_v2.py`)**:
    *   **TOTAL ASSERTIONS**: `86`
    *   **PASSED**: `86`
    *   **FAILED**: `0`
    *   **STATUS**: `ALL LIVE API TESTS PASSED`
