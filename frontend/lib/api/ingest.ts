import { apiClient } from "./client";
import { ApiResponse } from "../types/api";

export interface IngestionPayload {
  youtube_url: string;
  namespace?: string;
  collection_version?: string;
  force_reindex?: boolean;
}

export interface IngestionSubmitResponse {
  job_id: string;
  state: string;
  metadata?: Record<string, unknown>;
}

export async function submitIngestionJob(
  payload: IngestionPayload
): Promise<IngestionSubmitResponse> {
  const response = await apiClient.post<ApiResponse<IngestionSubmitResponse>>("/ingest", {
    youtube_url: payload.youtube_url,
    namespace: payload.namespace || "dev",
    collection_version: payload.collection_version || "v1",
    force_reindex: payload.force_reindex || false,
  });

  if (!response.data.success || !response.data.data) {
    throw new Error(response.data.errors?.[0] || "Failed submitting ingestion job.");
  }

  return {
    ...response.data.data,
    metadata: response.data.metadata,
  };
}
