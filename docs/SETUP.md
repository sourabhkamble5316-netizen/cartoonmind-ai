# CartoonMind AI — Setup & Execution Guide

This document describes the prerequisites, installation steps, configuration settings, and execution commands required to run CartoonMind AI locally.

---

## 📋 Prerequisites

To run the application, you must have the following installed on your system:
*   **Docker** (v24.0.0 or higher) and **Docker Compose** (v2.0.0 or higher)
*   **Node.js** (v18.0.0 or higher, optional for running frontend outside container)
*   **Python** (v3.11 or higher, optional for running scripts outside container)

---

## ⚙️ Environment Variables

Copy the `.env.example` file to `.env` in the root directory:
```bash
cp .env.example .env
```
Ensure the following variables are configured (names only, do not commit raw keys):

### Backend Configuration
*   `DATABASE_URL`: Connection string for PostgreSQL (supports local container or cloud databases like Neon).
*   `GOOGLE_API_KEY`: API credential for Google Gemini (required for embedding generation and QA dialogue).
*   `REDIS_URL`: Endpoint for Redis caching and queue operations.
*   `CHROMADB_HOST` & `CHROMADB_PORT`: Connection details for vector storage.
*   `RECOMMENDATION_VECTOR_WEIGHT`: Weight for vector similarity in recommendations.
*   `RECOMMENDATION_METADATA_WEIGHT`: Weight for keyword matching in recommendations.
*   `RECOMMENDATION_POPULARITY_WEIGHT`: Weight for view-count popularity in recommendations.

### Frontend Configuration
*   `NEXT_PUBLIC_API_URL`: Backend REST API base url (typically `http://localhost:8000/api/v1`).

---

## 🚀 Startup & Execution

CartoonMind AI runs as a containerized stack. To build and start all services, run:

```bash
# Build and start in background
docker compose up -d --build
```

This starts the following services:
*   **postgres**: Database server running on port `5432`
*   **redis**: In-memory store running on port `6379`
*   **chromadb**: Vector store running on port `8000` (internal network)
*   **backend**: FastAPI application running on port `8000`
*   **frontend**: Next.js application running on port `3000`

---

## 🔍 Verification & Health Checks

Once the containers are running, verify the status of all components:

1.  **Access Health Endpoint**: Open `http://localhost:8000/api/v1/health` in your browser. All components should report `"healthy"`.
2.  **Access UI**: Open `http://localhost:3000` to view the search dashboard.
3.  **Run Integration Verification**:
    ```bash
    python scratch/sprint2_live_test_v2.py
    ```

---

## 🛑 Shutdown Commands

To stop all services and remove containers, run:

```bash
# Stop containers
docker compose down

# Stop containers and remove volumes (clears local databases)
docker compose down -v
```

---

## 🛠️ Troubleshooting

### 1. Ingestion Failures (`Metadata extraction error`)
*   **Cause**: YouTube scraping utilities (`yt-dlp`) might be blocked in the running environment, or the video is private/geo-restricted.
*   **Resolution**: The application handles this gracefully by attempting ingestion on next candidate. If all fail, the live verification script falls back to mock indexed videos (`xal2shaFnS8` or `LvPrj6jZBAE`).

### 2. Local Database Connection Issues
*   **Cause**: Docker network initialization delays.
*   **Resolution**: Check container logs using `docker compose logs backend` or `docker compose logs postgres`. Ensure postgres displays `database system is ready to accept connections`.
