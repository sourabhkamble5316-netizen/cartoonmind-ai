import { apiClient } from "./client";
import { ApiResponse, PaginatedData, Transcript, TranscriptChunk, Video } from "../types/api";

export async function fetchVideos(
  page: number = 1,
  pageSize: number = 10
): Promise<PaginatedData<Video>> {
  const response = await apiClient.get<ApiResponse<PaginatedData<Video>>>("/videos", {
    params: { page, page_size: pageSize },
  });

  if (!response.data.success || !response.data.data) {
    throw new Error(response.data.errors?.[0] || "Failed fetching video catalog.");
  }

  return response.data.data;
}

export interface VideoDetail extends Video {
  already_ingested: boolean;
  transcript_available: boolean;
  ai_enrichment?: {
    summary?: string;
    keywords?: string[];
    topics?: string[];
    characters?: string[];
    entities?: string[];
    scene_timeline?: { timestamp: number; label: string }[];
    metadata_version?: string;
    enrichment_model?: string;
    generated_at?: string;
  } | null;
}

export interface VideoRecommendation {
  target_video_id: string;
  title: string;
  thumbnail_url: string;
  score: number;
  reasoning: string;
}

export async function fetchVideoById(videoId: string): Promise<VideoDetail> {
  const response = await apiClient.get<ApiResponse<VideoDetail>>(`/videos/${videoId}`);

  if (!response.data.success || !response.data.data) {
    throw new Error(response.data.errors?.[0] || `Video '${videoId}' not found.`);
  }

  return response.data.data;
}

export async function fetchVideoRecommendations(videoId: string): Promise<VideoRecommendation[]> {
  const response = await apiClient.get<ApiResponse<VideoRecommendation[]>>(
    `/videos/${videoId}/recommendations`
  );

  if (!response.data.success || !response.data.data) {
    return [];
  }

  return response.data.data;
}

export async function fetchVideoTranscript(videoId: string): Promise<Transcript> {
  const response = await apiClient.get<ApiResponse<Transcript>>(`/videos/${videoId}/transcript`);

  if (!response.data.success || !response.data.data) {
    throw new Error(response.data.errors?.[0] || `Transcript for video '${videoId}' not found.`);
  }

  return response.data.data;
}

export async function fetchParentChildChunks(chunkId: string): Promise<TranscriptChunk[]> {
  const response = await apiClient.get<ApiResponse<TranscriptChunk[]>>(`/transcript/chunks/${chunkId}/parent-child`);

  if (!response.data.success || !response.data.data) {
    return [];
  }

  return response.data.data;
}

