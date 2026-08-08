# CartoonMind AI — System Architecture

This document describes the high-level architecture, pipeline flows, and component responsibilities of CartoonMind AI.

---

## Overall Architecture

CartoonMind AI uses a **Clean Architecture** pattern to separate domain logic, application use-cases, interfaces, and infrastructure adapters.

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

## Pipeline Flows

### 1. YouTube Discovery Flow

Parses natural-language queries to isolate filters (limit, min views, sorting, franchise) and queries YouTube for matches.

```mermaid
sequenceDiagram
    autonumber
    User->>Frontend: Search query (e.g. "top 10 Tom and Jerry videos")
    Frontend->>API: GET /youtube/search?q=...
    API->>DiscoveryService: search_youtube_cartoons(query)
    DiscoveryService->>QueryParser: parse(query)
    QueryParser-->>DiscoveryService: DiscoveryQuery(limit=10, franchise="Tom & Jerry", sort="views")
    DiscoveryService->>YouTube: Fetch search results
    DiscoveryService->>PostgreSQL: Cross-reference already-ingested videos
    DiscoveryService-->>API: Filtered & sorted video results
    API-->>Frontend: HTTP 200 with parsed_query metadata + items
    Frontend-->>User: Render results list with interpreted filter chips
```

### 2. Video Ingestion Pipeline

Downloads video metadata, extracts and cleans captions, chunks transcripts, generates embeddings, indexes vectors, and runs AI enrichment.

```mermaid
sequenceDiagram
    autonumber
    User->>Frontend: Ingest Video ID
    Frontend->>API: POST /ingest
    API->>BackgroundQueue: submit_job(ingest_video, video_id)
    API-->>Frontend: Job ID launched
    Note over BackgroundQueue: Background Worker runs job
    BackgroundQueue->>YouTube: Download metadata & captions
    BackgroundQueue->>TranscriptCleaner: Clean & formatting
    BackgroundQueue->>Chunker: Split transcripts (Parent-Child chunking)
    BackgroundQueue->>EmbeddingService: Generate embeddings (text-embedding-004)
    BackgroundQueue->>ChromaDB: Index vector embeddings
    BackgroundQueue->>PostgreSQL: Save video metadata & transcript chunks
    BackgroundQueue->>VideoEnricher: Trigger Gemini AI Enrichment
    VideoEnricher->>Gemini: Generate structured JSON summary, topics, timeline
    VideoEnricher->>PostgreSQL: Save JSON string to video.description prefix
    BackgroundQueue->>BackgroundQueue: Mark job COMPLETED
```

### 3. RAG / Retrieval Pipeline

Uses hybrid retrieval (vector similarity + keyword BM25) and reciprocal rank fusion (RRF) to retrieve parent sentences for context grounding.

```mermaid
graph TD
    Query[User Query] --> Planner[Planner: Query rewrite]
    Planner --> Dense[Dense Vector Search: ChromaDB]
    Planner --> Sparse[Sparse Search: BM25 on PostgreSQL]
    Dense --> Fusion[Reciprocal Rank Fusion - RRF]
    Sparse --> Fusion
    Fusion --> Rerank[Reranker Similarity Filter]
    Rerank --> ParentFetch[ParentChildRetriever: Fetch parent sentences]
    ParentFetch --> Context[Assembled Grounding Context]
```

### 4. Grounded QA & Chat Flow

Queries the LangGraph pipeline with real-time SSE execution events and compiles citations.

```mermaid
sequenceDiagram
    autonumber
    User->>Frontend: Enter chat message
    Frontend->>API: POST /chat
    API->>AIRuntime: run(query, conversation)
    Note over AIRuntime: LangGraph workflow nodes execute
    AIRuntime->>PlannerNode: Decompose query & rewrite
    AIRuntime->>RetrieveNode: Run Hybrid Retriever
    AIRuntime->>RerankNode: Run Reranker
    AIRuntime->>GenerateNode: Assembles prompt & query Gemini
    GenerateNode->>Gemini: Grounded generation
    Gemini-->>GenerateNode: Formatted markdown answer
    AIRuntime->>OutputGuardrailsNode: Moderates answer safety
    AIRuntime->>EvaluateNode: Compute faithfulness scores
    AIRuntime-->>API: Final generation state
    API-->>Frontend: HTTP 200 with answer + citations list
```

### 5. Recommendation Flow

Computes similar videos using a configurable composite scoring algorithm.

```mermaid
graph TD
    V[Target Video] --> CandidateList[Filter Candidate Videos]
    CandidateList --> VectorScore[Vector Similarity - ChromaDB: 70%]
    CandidateList --> MetaScore[Metadata Similarity - Channel & Title: 20%]
    CandidateList --> PopScore[Popularity - View count: 10%]
    VectorScore --> Composite[Composite Weighted Score]
    MetaScore --> Composite
    PopScore --> Composite
    Composite --> Sort[Sort Descending & Top N]
```

---

## Data Storage & Services

1.  **PostgreSQL**: Stores structured relational data including `videos`, `channel` details, and `transcript_chunks`. It also holds background job metadata and user history.
2.  **Redis**: Handles API rate-limiting thresholds and session cache locks.
3.  **ChromaDB**: Manages transcript vector index segments for semantic retrieval.
4.  **Google Gemini API**: Utilized for grounded conversational QA (`gemini-2.0-flash`), vector embeddings (`text-embedding-004`), and video profiling enrichment.
