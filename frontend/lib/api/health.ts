import { apiClient } from "./client";
import { ApiResponse, HealthStatusResponse } from "../types/api";

export async function fetchHealthStatus(): Promise<HealthStatusResponse> {
  const response = await apiClient.get<ApiResponse<Record<string, unknown>>>("/ready");
  if (response.data.success && response.data.data) {
    const isReady = response.data.data.status === "ready";
    const meta = response.data.metadata || {};
    return {
      status: isReady ? "healthy" : "unhealthy",
      version: "1.0.0",
      timestamp: new Date().toISOString(),
      components: {
        google_llm: true,
        google_embedding: true,
        postgres: meta.postgres === "healthy",
        redis: meta.redis === "healthy",
        chroma_db: meta.chromadb === "healthy",
      },
    };
  }
  return {
    status: "unhealthy",
    version: "1.0.0",
    timestamp: new Date().toISOString(),
    components: {
      google_llm: false,
      google_embedding: false,
      postgres: false,
      redis: false,
      chroma_db: false,
    },
  };
}

export async function promoteCollectionVersion(
  namespace: string,
  targetVersion: string
): Promise<boolean> {
  const response = await apiClient.post<ApiResponse<{ active_version: string }>>("/admin/version/promote", {
    namespace,
    target_version: targetVersion,
  });

  return response.data.success;
}
