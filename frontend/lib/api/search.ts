import { apiClient } from "./client";
import { ApiResponse, SearchResponseData } from "../types/api";

export async function executeSearch(
  query: string,
  namespace: string = "dev",
  collectionVersion: string = "v1",
  topK: number = 10
): Promise<SearchResponseData> {
  const response = await apiClient.post<ApiResponse<SearchResponseData>>("/search", {
    query,
    namespace,
    collection_version: collectionVersion,
    top_k: topK,
  });

  if (!response.data.success || !response.data.data) {
    throw new Error(response.data.errors?.[0] || "Search execution failed.");
  }

  return response.data.data;
}

export interface YouTubeVideoItem {
  title: string;
  channel: string;
  thumbnail: string;
  video_id: string;
  url: string;
  views: number;
  duration_seconds: number;
  transcript_available: boolean;
  already_ingested: boolean;
}

export interface YouTubeSearchResponse {
  items: YouTubeVideoItem[];
  parsedQuery?: {
    search_term?: string;
    limit?: number;
    min_views?: number | null;
    sort_by?: string;
    filter_type?: string | null;
    franchise?: string | null;
  };
}

export async function searchYouTubeCartoons(
  query: string,
  limit: number = 10
): Promise<YouTubeSearchResponse> {
  const response = await apiClient.get<ApiResponse<YouTubeVideoItem[]>>("/youtube/search", {
    params: { q: query, limit },
  });

  if (!response.data.success || !response.data.data) {
    throw new Error(response.data.errors?.[0] || "YouTube search execution failed.");
  }

  return {
    items: response.data.data,
    parsedQuery: response.data.metadata?.parsed_query as any,
  };
}

