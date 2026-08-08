# CartoonMind AI — AI Video Enrichment

This document describes how CartoonMind AI processes and stores structured AI intelligence summaries for ingested cartoon videos.

---

## 1. When Enrichment Occurs

AI Video Enrichment runs as the final stage of the **Asynchronous Ingestion Pipeline**:
1.  A background worker finishes indexing transcript vectors and metadata.
2.  The worker invokes `VideoEnricher` (which calls `ModelGateway` using the `gemini-2.0-flash` model).
3.  The raw transcript text is passed to Gemini along with a structured generation prompt.
4.  Gemini returns a validated JSON structure summarizing the cartoon.
5.  The worker serializes the JSON string and saves it directly inside the `description` column of the video database record, prefixed with a special tag:
    `[AI_ENRICHMENT]: {"summary": "...", ...}`

---

## 2. Enrichment Schema Structure

The enrichment profiles follow a strict JSON schema:

*   **`summary`** (string): A brief, high-level summary of the cartoon video's narrative or sequence.
*   **`keywords`** (list of strings): Core thematic descriptors (e.g. `["chase", "humor"]`).
*   **`topics`** (list of strings): Broader categories (e.g. `["Classic Animation", "Kids Entertainment"]`).
*   **`characters`** (list of strings): Primary characters detected in the dialogue/timeline (e.g. `["Tom", "Jerry"]`).
*   **`entities`** (list of strings): Key places, objects, or locations.
*   **`scene_timeline`** (list of objects): Logical scene transitions, where each object contains:
    *   `timestamp` (integer): Start offset in seconds.
    *   `label` (string): Description of the event occurring in the scene.
*   **`metadata_version`** (string): Active schema version (typically `"1.0"`).
*   **`enrichment_model`** (string): The identifier of the generation model used (`"gemini-2.0-flash"`).
*   **`generated_at`** (string): ISO 8601 timestamp of generation.

---

## 3. Example Enrichment JSON

Below is a typical JSON envelope saved inside the `video.description` column:

```json
[AI_ENRICHMENT]: {
  "summary": "Tom and Jerry engage in a cooking battle where things quickly spiral out of control, resulting in an explosive kitchen disaster.",
  "keywords": ["cartoon", "animation", "humor", "slapstick"],
  "topics": ["Animation", "Slapstick Comedy", "Entertainment"],
  "characters": ["Tom", "Jerry"],
  "entities": ["Kitchen", "Cookbook", "Dynamite"],
  "scene_timeline": [
    {
      "timestamp": 0,
      "label": "Tom discovers the recipe and starts cooking"
    },
    {
      "timestamp": 120,
      "label": "Jerry sabotages the ingredients"
    },
    {
      "timestamp": 240,
      "label": "The recipe explodes"
    }
  ],
  "metadata_version": "1.0",
  "enrichment_model": "gemini-2.0-flash",
  "generated_at": "2026-08-08T08:20:43Z"
}
```

---

## 4. Database Persistence & Parsing

*   **Database column**: PostgreSQL `video.description` stores the serialized string.
*   **API retrieval**: The FastAPI backend parses the `description` column on retrieval:
    *   If it starts with `[AI_ENRICHMENT]:`, it splits the string, parses the JSON blob, and maps it directly to the response schema `ai_enrichment` attribute.
    *   If JSON parsing fails or the prefix is absent, the backend returns the raw description and sets `ai_enrichment` to `None`.
*   **Frontend Rendering**: The Next.js client renders the summary, scene timeline links (which jump to the corresponding YouTube video player offset), and lists the detected topics, keywords, and characters in dedicated tag badges.
