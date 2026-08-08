import { apiClient } from "./client";
import { ApiResponse, JobStatus } from "../types/api";

export async function fetchJobStatus(jobId: string): Promise<JobStatus> {
  const response = await apiClient.get<ApiResponse<JobStatus>>(`/jobs/${jobId}`);

  if (!response.data.success || !response.data.data) {
    throw new Error(response.data.errors?.[0] || `Job '${jobId}' not found.`);
  }

  return response.data.data;
}

export async function cancelJob(jobId: string): Promise<boolean> {
  const response = await apiClient.delete<ApiResponse<{ job_id: string; status: string }>>(`/jobs/${jobId}`);
  return response.data.success;
}
