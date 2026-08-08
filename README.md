# CartoonMind AI

CartoonMind AI is an AI-powered cartoon discovery and video intelligence platform. It enables natural-language search, automated YouTube ingestion, semantic transcript vector indexing, structural AI profiling, and grounded conversation QA with timeline citations.

---

## 🎯 Core User Journey

```
Natural Language Search ➔ YouTube Discovery ➔ Video Selection ➔ Ingestion ➔ Transcript Cleaning ➔ Parent-Child Chunking ➔ Vector Indexing ➔ AI Enrichment ➔ Grounded Chat QA ➔ Citations & Video Recommendations
```

---

## 🚀 Key Features

*   **Natural-Language YouTube Discovery**: Search cartoons using conversational queries (e.g., *"popular Tom and Jerry videos"* or *"top 15 cartoon videos over 1.4 million views"*).
*   **Intelligent Query Parsing**: Backend parser strips search terms, views, sorting criteria, and franchises.
*   **Captions Availability Guardrail**: Result cards verify English captions in real time, disabling ingestion and warning users with warning badges if transcripts are missing.
*   **Asynchronous Ingestion Pipeline**: Downloads metadata and extracts/cleans transcripts in background worker jobs.
*   **AI Video Enrichment**: Models video profiles using `gemini-2.0-flash` to extract synopses, characters, topics, keywords, and chronological scene timelines.
*   **Parent-Child Timeline Retrieval**: Child transcript chunks (~3-5 sentences) are vector-indexed for granular matching, while parent timeline contexts are retrieved dynamically from PostgreSQL.
*   **Hybrid Semantic & Lexical Search**: Fuses dense vector similarity (ChromaDB) with BM25 keyword matching (PostgreSQL) using Reciprocal Rank Fusion (RRF).
*   **Grounded Conversational QA**: Generates citations pointing back to source video titles, chunk IDs, and start timestamps (deep-linked directly to YouTube offset players).
*   **Configurable Recommendations**: Suggests similar cartoons using weighted similarity weights (70% vector relevance, 20% title/channel metadata, 10% view popularity).

---

## ⚙️ Tech Stack

*   **Backend**: Python 3.13, FastAPI, SQLAlchemy, LangGraph, yt-dlp, rank-bm25
*   **Frontend**: Next.js 14, React 18, TypeScript, TailwindCSS
*   **Storage**: PostgreSQL, Redis, ChromaDB
*   **AI Models**: Google Gemini 2.0 Flash (`gemini-2.0-flash`), Google Embeddings (`text-embedding-004`)
*   **Containerization**: Docker, Docker Compose

---

## 🏛️ System Architecture

```mermaid
graph TD
    UI[Next.js TypeScript Frontend]
    API[FastAPI Router & Endpoints]
    UseCase[Application Use-Cases]
    Repo[Repositories & Services]
    DB[(PostgreSQL)]
    Vector[(ChromaDB)]
    Cache[(Redis Cache & Queue)]
    Gemini[Google Gemini API]
    YouTube[YouTube metadata & transcript provider]

    UI -->|REST / SSE| API
    API --> UseCase
    UseCase --> Repo
    Repo --> DB
    Repo --> Vector
    Repo --> Cache
    Repo --> Gemini
    Repo --> YouTube
```

---

## 🚀 Getting Started (Running Locally)

### 1. Prerequisites
Ensure you have **Docker** and **Docker Compose** installed.

### 2. Environment Setup
Copy the example environment configuration to `.env`:
```bash
cp .env.example .env
```
Ensure you populate `GOOGLE_API_KEY` (Gemini API access).

### 3. Startup Stack
Start the containerized application services:
```bash
docker compose up -d --build
```
This runs PostgreSQL, Redis, ChromaDB, the FastAPI backend, and Next.js frontend.

*   **Frontend**: `http://localhost:3000`
*   **Backend API**: `http://localhost:8000`
*   **Backend Health Check**: `http://localhost:8000/api/v1/health`

---

## 🧪 Testing & Validation

### Backend Pytest Unit Suite
```bash
docker compose exec -e PYTHONPATH=. backend uv run pytest
```

### Frontend TypeScript Compilation
```bash
cd frontend && npx tsc --noEmit
```

### Live Stack Integration Verification
```bash
python scratch/sprint2_live_test_v2.py
```

---

## 📚 Documentation Index

For in-depth explanations, refer to our detailed documentation:
*   [**System Architecture**](docs/ARCHITECTURE.md): Detailed structural flows and sequence diagrams.
*   [**API Reference**](docs/API.md): Request and response shapes for all major endpoints.
*   [**RAG Architecture**](docs/RAG.md): Chunking, hybrid search, RRF, and citation building.
*   [**AI Enrichment**](docs/AI_ENRICHMENT.md): Structured profiles schema and prefix database parsing.
*   [**Testing & Live Validation**](docs/TESTING.md): Verification suites and output metrics.
*   [**Setup & Troubleshooting**](docs/SETUP.md): Local configurations, vars, and common solutions.
*   [**Technical Demo Guide**](docs/DEMO.md): 5-minute showcase pitch.
*   [**Interview Q&A Guide**](docs/INTERVIEW_GUIDE.md): Answers to 20 core engineering questions.
*   [**Portfolio & Resume Materials**](docs/PORTFOLIO.md): Bullet points and technical summaries.
