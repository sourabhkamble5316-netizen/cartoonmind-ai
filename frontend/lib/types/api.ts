/**
 * Strongly Typed API Contracts matching FastAPI OpenAPI schemas.
 */

// Generic API Envelope
export interface ApiResponse<T = unknown> {
  success: boolean;
  request_id: string;
  correlation_id: string;
  data: T | null;
  errors?: string[];
  metadata?: Record<string, unknown>;
}

// Pagination Metadata Envelope
export interface PageMeta {
  total_items: number;
  total_pages: number;
  current_page: number;
  page_size: number;
  has_next: boolean;
  has_prev: boolean;
}

export interface PaginatedData<T> {
  items: T[];
  meta: PageMeta;
}

// Domain Models
export interface Channel {
  id: string;
  title: string;
  custom_url?: string | null;
}

export interface Video {
  id: string;
  channel_id: string;
  title: string;
  duration_seconds: number;
  view_count: number;
  published_at: string;
  thumbnail_url: string;
  description?: string | null;
}

export interface TimestampRange {
  start_seconds: number;
  end_seconds: number;
}

export interface TranscriptChunk {
  id: string;
  video_id: string;
  text: string;
  timestamps: TimestampRange;
}

export interface Transcript {
  video_id: string;
  chunks: TranscriptChunk[];
}

// Ingestion Models
export type IngestionState =
  | "PENDING"
  | "VALIDATING"
  | "FETCHING_METADATA"
  | "FETCHING_TRANSCRIPT"
  | "CHUNKING"
  | "GENERATING_EMBEDDINGS"
  | "PERSISTING_DATABASE"
  | "INDEXING_VECTOR_STORE"
  | "COMPLETED"
  | "FAILED"
  | "CANCELLED";

export interface IngestionProgress {
  current_stage: IngestionState;
  completed_items: number;
  total_items: number;
  percentage: number;
  elapsed_seconds: number;
  estimated_remaining_seconds: number;
}

export interface IngestionManifest {
  ingestion_id: string;
  target_url: string;
  namespace: string;
  collection_version: string;
  embedding_model: string;
  chunking_strategy: string;
  chunk_size: number;
  overlap: number;
  transcript_provider: string;
  total_videos: number;
  completed_videos: number;
  failed_videos: number;
  started_at: string;
  completed_at?: string | null;
}

// Background Job Models
export interface JobStatus {
  job_id: string;
  state: "PENDING" | "RUNNING" | "COMPLETED" | "FAILED" | "CANCELLED";
  progress_percentage: number;
  current_stage: string;
  started_at: string;
  updated_at: string;
  completed_at?: string | null;
  duration: number;
  error_message?: string | null;
}

// Search Results
export interface SearchCandidate {
  chunk_id: string;
  video_id: string;
  text: string;
  start_seconds: number;
  end_seconds: number;
  score: number;
  video?: Video | null;
}

export interface SearchResponseData {
  query: string;
  candidates: SearchCandidate[];
  total_results: number;
  processing_time_seconds: number;
}

// Health Probes
export interface HealthStatusResponse {
  status: "healthy" | "degraded" | "unhealthy";
  version: string;
  timestamp: string;
  components: {
    google_llm: boolean;
    google_embedding: boolean;
    postgres: boolean;
    redis: boolean;
    chroma_db: boolean;
  };
  metrics?: Record<string, unknown>;
}

// Chat SSE Pipeline Event Payload
export type PipelineStage =
  | "INITIALIZE"
  | "INPUT_GUARDRAILS"
  | "LOAD_MEMORY"
  | "PLAN"
  | "RETRIEVE"
  | "RERANK"
  | "GENERATE"
  | "OUTPUT_GUARDRAILS"
  | "EVALUATE"
  | "FINALIZE";

export interface Citation {
  chunk_id: string;
  video_id: string;
  text: string;
  start_seconds: number;
  end_seconds: number;
  video_title?: string;
  thumbnail_url?: string;
}

export interface ChatMessage {
  id: string;
  sender: "user" | "assistant";
  content: string;
  timestamp: string;
  stage?: PipelineStage;
  citations?: Citation[];
  evaluation_score?: number;
  providerUsed?: string;
  isStreaming?: boolean;
}
