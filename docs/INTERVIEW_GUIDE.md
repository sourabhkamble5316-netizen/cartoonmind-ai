# CartoonMind AI — Engineering Interview Guide

This guide compiles technical answers to the most common architectural and implementation questions regarding the CartoonMind AI platform.

---

### 1. Why did you use RAG?
Large Language Models have static knowledge cutoff dates and do not have access to specific private, real-time, or newly uploaded YouTube transcripts. Retrieval-Augmented Generation (RAG) fetches relevant transcript segments from our database at query time, feeding them as context to the LLM. This provides fresh, accurate, and contextually grounded answers without the need for expensive model retraining or fine-tuning.

### 2. Why ChromaDB?
ChromaDB is a lightweight, embeddable vector database that integrates directly into Python workflows. It is ideal for prototyping and demo-scale projects because it requires zero server setup while supporting advanced metadata filtering, indexing, and high-performance cosine similarity searches over high-dimensional vector embeddings.

### 3. Why PostgreSQL?
PostgreSQL acts as our relational system of record. While ChromaDB handles semantic vector searches, PostgreSQL handles structured metadata queries, joins, and transactions (such as video attributes, channels, background ingestion job states, and raw transcript chunk sequences) with robust ACID guarantees.

### 4. Why both structured metadata and embeddings?
A pure vector search is bad at resolving filter constraints (like *"only videos with more than 1.5M views"* or *"limit to 10 results"*). A pure relational search is bad at understanding semantic intent (like *"find where Tom explodes the stove"*). Combining structured PostgreSQL metadata with ChromaDB vector embeddings allows us to perform hybrid queries: filtering results numerically/categorically first, and then performing semantic searches over the filtered candidates.

### 5. How does semantic search work?
When a query is received, the backend uses Google's `text-embedding-004` model to convert the search text into a 768-dimensional vector embedding. We query ChromaDB to calculate the cosine similarity between this query vector and all indexed child transcript chunk vectors, returning the segments with the highest similarity scores.

### 6. How does hybrid retrieval work?
Hybrid retrieval combines semantic search (dense retrieval) and lexical keyword matching (sparse retrieval):
*   **Dense Search**: ChromaDB vector similarity.
*   **Sparse Search**: PostgreSQL BM25-based keyword search on raw text.
*   The results from both systems are merged and re-ranked using **Reciprocal Rank Fusion (RRF)**, which gives higher relevance weights to items that appear high up in both search indices.

### 7. Why chunk transcripts?
YouTube cartoon transcripts are often long (spanning thousands of words). If we fed an entire video transcript into an LLM context:
1.  It would exceed token limits and inflate API costs.
2.  It would dilute the specific answer, causing the model to suffer from "lost-in-the-middle" attention degradation.
Chunking breaks transcripts into small, localized pieces, allowing the retriever to extract only the relevant parts.

### 8. How did you choose chunking strategy?
We chose a **Parent-Child Chunking** strategy:
*   **Child Chunks**: Small segments of ~3-5 sentences (~50 words) are embedded for precise, high-granularity vector search.
*   **Parent Chunks**: On retrieval, the `ParentChildRetriever` fetches the adjacent sibling chunks in PostgreSQL to expand context window size. This ensures the LLM receives the wider narrative surrounding the target moment without polluting the vector index.

### 9. How do citations work?
Each transcript chunk stored in PostgreSQL preserves a `start_seconds` timeline offset and references its parent `video_id`. When a chunk is retrieved as grounding context, these attributes are forwarded to the generation prompt. The LLM references the chunk ID, and the API correlates it back to compile structured citation metadata (start time, video title, and video URL offset), which the frontend renders as deep links.

### 10. How do you prevent hallucination?
We enforce grounding constraints:
*   The system prompt explicitly commands Gemini to answer **only** using the retrieved transcript sections.
*   If the context doesn't contain the answer, it is forced to say: `"The retrieved video transcripts do not contain information to answer this question."`
*   Output guardrail evaluation nodes calculate semantic alignment scores to verify the answer is backed by retrieved chunks.

### 11. Why Gemini?
Gemini 2.0 Flash offers a massive context window, fast latencies, and native multimodal understanding. In our local/dev environment, we use a custom `LocalMockProvider` fallback to simulate Gemini outputs deterministically for offline testing.

### 12. When is enrichment generated?
AI Enrichment is generated once as the final step of the asynchronous video ingestion process. It is stored as a serialized JSON string inside the PostgreSQL `video.description` column with a `[AI_ENRICHMENT]:` prefix, eliminating the need to query Gemini repeatedly at runtime.

### 13. How are recommendations generated?
Recommendations use a weighted scoring formula combining multiple similarity factors:
*   **Vector Similarity (70%)**: Similarity between Chroma vector indices.
*   **Metadata Similarity (20%)**: Keyword matching on video titles and channels.
*   **Popularity (10%)**: Log-normalized view count.

### 14. How does natural-language query parsing work?
The backend `DiscoveryQueryParser` processes search bar inputs using heuristic intent parsing to strip common phrases (like *"show me"*, *"find popular"*) and extract parameters: numeric limits (e.g. `limit=10`), view count thresholds (e.g. `min_views=1400000`), sort options (`sort_by`), and cartoon franchises (e.g. `franchise="Tom & Jerry"`).

### 15. How do you handle videos without captions?
During YouTube discovery, result metadata checks for the availability of English captions. If captions are missing, the UI disables the `Ingest` button with a red `No Captions` warning badge and displays a descriptive tooltip, preventing ingestion pipeline failures.

### 16. How do you handle failed ingestion?
If `yt-dlp` or transcript extraction fails during ingestion (e.g. due to geo-restrictions or private video status), the job state transitions to `FAILED` with an error message stored in the database. The queue worker handles this gracefully and attempts ingestion on the next candidate in the queue.

### 17. How do you handle duplicate ingestion?
Before submitting an ingestion job, the API queries PostgreSQL. If a record with that `video_id` already exists, the ingestion request is skipped, and the UI immediately renders links to the existing Video Intelligence and Ask AI chat pages.

### 18. How would you scale this system?
To support production volumes:
1.  **Distributed Queue**: Replace the internal background worker with Celery + Redis/RabbitMQ.
2.  **Vector Store**: Migrate ChromaDB from an in-memory/sqlite file to a distributed service like pgvector, Qdrant, or Pinecone.
3.  **Read Replicas**: Deploy read-replicas for PostgreSQL search queries.

### 19. What are the current bottlenecks?
*   **Transcript Fetching**: Downloading video metadata and transcripts via scraping APIs can be slow and rate-limited.
*   **In-Memory SQLite Vector Index**: ChromaDB running in-memory is limited by single-instance thread safety and does not scale horizontally.

### 20. What would you improve in production?
*   Implement user authentication and private playlist collections.
*   Introduce transcription fallback using Whisper API for videos that don't have English captions.
*   Add semantic caching to cache LLM chat answers for common user queries.
