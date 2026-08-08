# CartoonMind AI — RAG (Retrieval-Augmented Generation) Architecture

This document outlines the design, implementation, and technical rationale of CartoonMind AI's Retrieval-Augmented Generation (RAG) pipeline.

---

## 1. Data Ingestion & Preprocessing

```mermaid
graph LR
    YT[YouTube Video] --> Meta[Download Metadata]
    YT --> Caps[Extract English Captions]
    Caps --> Clean[Transcript Cleaning]
    Clean --> Chunk[Parent-Child Chunking]
    Chunk --> Embed[Generate Embeddings]
    Embed --> Chroma[(ChromaDB)]
    Chunk --> Postgres[(PostgreSQL)]
```

### Transcript Extraction & Cleaning
The pipeline uses `youtube-transcript-api` to pull English captions/transcripts. The raw text transcript is normalized:
*   Standardizes capitalization, cleans HTML layout formatting, and standardizes spacing.
*   Converts transcript text into structured semantic blocks.

### Parent-Child Chunking Strategy
Instead of simple sliding character splits, CartoonMind AI uses **Parent-Child Timeline Chunking**:
1.  **Child Chunks**: Sentences are grouped into small granular timeline segments (~3-5 sentences) with micro timestamp ranges (start and end seconds). These small chunks are embedded for highly precise vector lookup.
2.  **Parent Chunks**: When a child chunk is retrieved during search, the `ParentChildRetriever` queries PostgreSQL to expand context window parameters (fetching `PARENT_CHILD_WINDOW` adjacent chunks chronologically). This merges neighboring segments into a coherent context block, providing the LLM with full context without dilution.

---

## 2. Embeddings & Storage

*   **Embedding Model**: Google's `text-embedding-004` (768 dimensions).
*   **Vector Store**: **ChromaDB** stores the child chunk embeddings and references back to the target video IDs and chunk IDs.
*   **Relational Storage**: **PostgreSQL** stores the source videos, channel profiles, background task job records, and chronological `transcript_chunks` metadata (including start/end timestamps and full text content).

---

## 3. Hybrid Retrieval & Fusion

CartoonMind AI implements a dual retrieval path combining semantic semantic relevance with lexical match keywords:

1.  **Dense Semantic Retrieval**: Vector cosine similarity lookup against child chunk embeddings in **ChromaDB**.
2.  **Sparse Lexical Retrieval**: BM25 keyword-based search over raw text strings in **PostgreSQL**.
3.  **Reciprocal Rank Fusion (RRF)**: Merges sparse and dense search rankings. Chunks retrieved in both systems receive rank priority:
    $$RRF(d) = \sum_{m \in M} \frac{1}{k + r_m(d)}$$
    *(where $k = 60$ is the constant, and $r_m(d)$ is the document rank in search system $m$)*.
4.  **Reranking**: An optimized filter selects the top candidates, discarding weak scoring results.

---

## 4. Context Grounding & Gemini Generation

To prevent LLM hallucination and ensure absolute factual grounding, the retrieved context is compiled into a structured instruction prompt:
*   **System Guidelines**: The system prompt instructs Gemini to strictly answer **ONLY** using details found under the `Retrieved Video Context` section.
*   **No Context Default**: If the retrieved documents do not contain sufficient facts to answer the question, the model responds with the literal phrase: `"The retrieved video transcripts do not contain information to answer this question."`
*   **Strict Context Boundary**: Gemini is blocked from utilizing pre-trained world knowledge for query answers if the transcript does not back it up.

---

## 5. Timeline Citation Compilation

Citations are compiled by correlating the source segments used in the final answer:
1.  During generation, the retriever preserves the mapping: `chunk ➔ video_id ➔ start_time_seconds`.
2.  The resulting chat response includes a structured list of `citations` mapping back to:
    *   `video_id` / `video_title`
    *   `start_time_seconds`
    *   `chunk_id`
    *   `text_snippet`
3.  The frontend renders these citations as interactive badges, allowing users to jump directly to the exact second in the YouTube cartoon video.
