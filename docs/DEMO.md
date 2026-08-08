# CartoonMind AI — 5-Minute Technical Demo Script

This script outlines a chronological 5-minute technical walkthrough to present CartoonMind AI to interviewers or on a portfolio site.

---

## ⏱️ Timeline & Script Steps

### 0:00–0:30 — Problem Statement & Solution Overview
*   **Action**: Open the landing page of CartoonMind AI (`http://localhost:3000`).
*   **Talking Points**:
    *   *“YouTube has vast cartoon content, but finding specific narrative moments or analyzing transcripts is difficult. CartoonMind AI solves this by integrating YouTube real-time discovery with automated RAG indexing, semantic segment timeline search, and grounded Gemini dialogue QA.”*
    *   Showcase the clean, responsive user interface, the active search box, and the system's availability status check indicator.

---

### 0:30–1:15 — Natural Language Discovery (Basic)
*   **Action**: In the search bar, type `"top 10 cartoon videos"` and hit enter.
*   **Talking Points**:
    *   *“Instead of raw YouTube queries, our backend utilizes a natural language query parser. Notice the interpreted search chips that appear: the system parsed the query, detected a limit filter of `10` videos, and isolated `cartoon` as the core search term.”*
    *   Highlight the search result cards: they render duration badges, real-time views count, and a `Captions Available` status badge.

---

### 1:15–2:00 — Advanced Search Filters & Parsing
*   **Action**: Replace the search query with `"top 15 cartoon videos over 1.4 million views"` and hit enter.
*   **Talking Points**:
    *   *“Let's push it further with multi-parameter filter strings. The backend parsed this complex query, extracted a limit of `15` videos, and applied a view-count filter of `1,400,000` views. The active interpreted filters update instantly in the UI. If a video does not have English captions available, the Ingest button is disabled with a `No Captions` warning tooltip, protecting the ingestion pipeline from captionless failures.”*

---

### 2:00–3:00 — Select & Ingest a Video
*   **Action**: Click `Ingest` on a cartoon search result card. Open the ingestion dashboard.
*   **Talking Points**:
    *   *“Once we ingest a video, an asynchronous background job is triggered. Let's watch the progress tracker: it transitions from PENDING to RUNNING. The background worker downloads metadata, extracts captions, cleans transcripts, computes embeddings, indexes vectors in ChromaDB, and indexes relation schemas in PostgreSQL. Upon completion, a primary CTA redirects us directly to the Video Intelligence page.”*

---

### 3:00–4:00 — Ask AI Grounded QA
*   **Action**: Click the `Ask AI` button on the ingested video. Type a specific question (e.g. *"What happens to Henry?"*). Click submit.
*   **Talking Points**:
    *   *“When we ask questions, our pipeline executes a hybrid retriever combining dense vector search and sparse keyword lookup (BM25) fused via Reciprocal Rank Fusion. The retrieved child chunks expand to parent sibling chunks to merge adjacent timestamps. Notice that the Gemini-generated response contains precise citations: clickable timestamp badges that redirect us directly to the corresponding second in the YouTube cartoon video player. If the context does not contain the answer, the model is strictly grounded to state that the answer is unavailable rather than hallucinating.”*

---

### 4:00–5:00 — Recommendations & Tech Architecture Wrap-up
*   **Action**: Show the Video Recommendations tab.
*   **Talking Points**:
    *   *“Similar video recommendations are computed using configurable weights defined in settings: Vector Similarity (70%), Channel/Title Metadata Matching (20%), and View Count Popularity (10%).”*
    *   *“This stack combines Next.js TypeScript, FastAPI, PostgreSQL, Redis, ChromaDB, and Google Gemini API, creating a robust, interview-ready, reproducible AI platform.”*
