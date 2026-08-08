# CartoonMind AI — API Reference Documentation

This document covers all main REST and SSE endpoints exposed by the FastAPI backend under the base prefix `/api/v1`.

---

## Health Checks

### 1. Health Status (`GET /health`)
Returns health check metrics across all microservices.

*   **HTTP Method**: `GET`
*   **Path**: `/health`
*   **Response Structure**:
    ```json
    {
      "success": true,
      "request_id": "req-123",
      "correlation_id": "corr-123",
      "data": {
        "status": "healthy",
        "services": {
          "postgres": "healthy",
          "redis": "healthy",
          "chromadb": "healthy",
          "google_llm": "healthy",
          "google_embedding": "healthy",
          "runtime": "healthy",
          "repository_layer": "healthy"
        }
      },
      "errors": []
    }
    ```

---

## YouTube Discovery

### 2. Discovered Videos Search (`GET /youtube/search`)
Queries YouTube via YouTubeDiscoveryService and parses natural-language filters.

*   **HTTP Method**: `GET`
*   **Path**: `/youtube/search`
*   **Request Query Parameters**:
    *   `q` (string, required): Raw search phrase (e.g. `"top 10 Tom and Jerry videos"`).
    *   `limit` (integer, optional, default: 10): Max result threshold.
*   **Response Structure**:
    ```json
    {
      "success": true,
      "request_id": "req-123",
      "correlation_id": "corr-123",
      "data": [
        {
          "title": "Tom & Jerry | Classic Episodes Collection",
          "channel": "WB Kids",
          "thumbnail": "https://img.youtube.com/vi/abc/hqdefault.jpg",
          "video_id": "abc",
          "url": "https://www.youtube.com/watch?v=abc",
          "views": 2589000,
          "duration_seconds": 637,
          "transcript_available": true,
          "already_ingested": false
        }
      ],
      "metadata": {
        "parsed_query": {
          "search_term": "tom jerry",
          "limit": 10,
          "min_views": null,
          "sort_by": "views",
          "filter_type": null,
          "franchise": "Tom & Jerry"
        }
      },
      "errors": []
    }
    ```

---

## Ingestion & Background Jobs

### 3. Trigger Video Ingestion (`POST /ingest`)
Asynchronously schedules YouTube video metadata and captions extraction.

*   **HTTP Method**: `POST`
*   **Path**: `/ingest`
*   **Request Body**:
    ```json
    {
      "youtube_url": "https://www.youtube.com/watch?v=abc",
      "namespace": "dev",
      "collection_version": "v1"
    }
    ```
*   **Response Structure**:
    ```json
    {
      "success": true,
      "data": {
        "job_id": "job-uuid-123",
        "state": "PENDING"
      }
    }
    ```

### 4. Job Ingestion Status (`GET /jobs/{job_id}`)
Checks background job progress percentage and current stages.

*   **HTTP Method**: `GET`
*   **Path**: `/jobs/{job_id}`
*   **Response Structure**:
    ```json
    {
      "success": true,
      "data": {
        "job_id": "job-uuid-123",
        "state": "RUNNING",
        "progress_percentage": 45.0,
        "current_stage": "chunking",
        "started_at": "2026-08-08T08:00:00Z",
        "updated_at": "2026-08-08T08:00:10Z",
        "duration": 10.0,
        "error_message": null
      }
    }
    ```

---

## Video Metadata Catalog

### 5. Get Indexed Videos (`GET /videos`)
List all successfully ingested videos in the catalog.

*   **HTTP Method**: `GET`
*   **Path**: `/videos`
*   **Response Structure**:
    ```json
    {
      "success": true,
      "data": {
        "items": [
          {
            "id": "abc",
            "title": "Tom & Jerry | Classic Episodes Collection",
            "channel_id": "channel-123",
            "view_count": 2589000,
            "duration_seconds": 637,
            "published_at": "2026-08-08T00:00:00Z",
            "thumbnail_url": "https://img.youtube.com/vi/abc/hqdefault.jpg"
          }
        ]
      }
    }
    ```

### 6. Get Video Detail Profile (`GET /videos/{video_id}`)
Retrieves video record details along with AI Enrichment metadata.

*   **HTTP Method**: `GET`
*   **Path**: `/videos/{video_id}`
*   **Response Structure**:
    ```json
    {
      "success": true,
      "data": {
        "id": "abc",
        "title": "Tom & Jerry | Classic Collection",
        "view_count": 2589000,
        "duration_seconds": 637,
        "published_at": "2026-08-08T00:00:00Z",
        "thumbnail_url": "https://img.youtube.com/vi/abc/hqdefault.jpg",
        "already_ingested": true,
        "ai_enrichment": {
          "summary": "AI generated synopsis...",
          "keywords": ["cartoon", "chase"],
          "topics": ["Classic Animation"],
          "characters": ["Tom", "Jerry"],
          "entities": [],
          "scene_timeline": [
            {
              "timestamp": 85,
              "label": "Tom chases Jerry"
            }
          ],
          "metadata_version": "1.0",
          "enrichment_model": "gemini-2.0-flash",
          "generated_at": "2026-08-08T08:00:20Z"
        }
      }
    }
    ```

### 7. Get Video Transcript Chunks (`GET /videos/{video_id}/transcript`)
Returns all processed transcript chunks for a video.

*   **HTTP Method**: `GET`
*   **Path**: `/videos/{video_id}/transcript`
*   **Response Structure**:
    ```json
    {
      "success": true,
      "data": {
        "chunks": [
          {
            "id": "chunk-1",
            "text": "The cat is sleeping on the rug...",
            "timestamps": {
              "start_seconds": 12.5,
              "end_seconds": 18.0
            }
          }
        ]
      }
    }
    ```

### 8. Similar Video Recommendations (`GET /videos/{video_id}/recommendations`)
Computes similarity scores and returns recommendations.

*   **HTTP Method**: `GET`
*   **Path**: `/videos/{video_id}/recommendations`
*   **Response Structure**:
    ```json
    {
      "success": true,
      "data": [
        {
          "target_video_id": "xyz",
          "title": "Mickey Mouse Steamboat Willie",
          "thumbnail_url": "https://img.youtube.com/vi/xyz/hqdefault.jpg",
          "score": 0.856,
          "reasoning": "Matches channel with 85% content relevance score."
        }
      ]
    }
    ```

---

## Search & Chat QA

### 9. Hybrid Search (`POST /search`)
Queries ChromaDB vector store + BM25 keyword index to fetch transcript segments.

*   **HTTP Method**: `POST`
*   **Path**: `/search`
*   **Request Body**:
    ```json
    {
      "query": "tom catches jerry on table",
      "namespace": "dev",
      "collection_version": "v1",
      "top_k": 5
    }
    ```
*   **Response Structure**:
    ```json
    {
      "success": true,
      "data": [
        {
          "chunk_id": "chunk-xyz-5",
          "video_id": "abc",
          "video_title": "Tom & Jerry | Classic Collection",
          "text_snippet": "Jerry runs onto the dinner table...",
          "score": 0.7634
        }
      ]
    }
    ```

### 10. Grounded conversational Dialogue QA (`POST /chat`)
Submits query to LangGraph execution nodes and compiles citation sources.

*   **HTTP Method**: `POST`
*   **Path**: `/chat`
*   **Request Body**:
    ```json
    {
      "query": "What happens when Tom chases Jerry?",
      "conversation_id": "conv-123",
      "history": [],
      "stream": false
    }
    ```
*   **Response Structure**:
    ```json
    {
      "success": true,
      "data": {
        "answer": "Based on the transcript [Doc 0]: Tom chases Jerry onto the table...",
        "citations": [
          {
            "chunk_id": "chunk-xyz-5",
            "video_id": "abc",
            "video_title": "Tom & Jerry | Classic Collection",
            "start_time_seconds": 85.0,
            "text_snippet": "Jerry runs onto the dinner table..."
          }
        ],
        "evaluation_metrics": {}
      }
    }
    ```
