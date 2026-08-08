import { create } from "zustand";
import { Video, Transcript } from "../types/api";

interface VideoState {
  videos: Video[];
  selectedVideo: Video | null;
  selectedTranscript: Transcript | null;
  isLoading: boolean;
  setVideos: (videos: Video[]) => void;
  setSelectedVideo: (video: Video | null) => void;
  setSelectedTranscript: (transcript: Transcript | null) => void;
  setIsLoading: (loading: boolean) => void;
}

export const useVideoStore = create<VideoState>((set) => ({
  videos: [],
  selectedVideo: null,
  selectedTranscript: null,
  isLoading: false,

  setVideos: (videos) => set({ videos }),
  setSelectedVideo: (selectedVideo) => set({ selectedVideo }),
  setSelectedTranscript: (selectedTranscript) => set({ selectedTranscript }),
  setIsLoading: (isLoading) => set({ isLoading }),
}));
