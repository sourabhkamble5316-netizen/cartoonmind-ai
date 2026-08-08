import { create } from "zustand";
import { SearchCandidate } from "../types/api";

interface SearchState {
  query: string;
  candidates: SearchCandidate[];
  totalResults: number;
  processingTimeSeconds: number;
  isLoading: boolean;
  error: string | null;
  setQuery: (q: string) => void;
  setSearchResults: (data: { candidates: SearchCandidate[]; totalResults: number; processingTimeSeconds: number }) => void;
  setIsLoading: (loading: boolean) => void;
  setError: (err: string | null) => void;
}

export const useSearchStore = create<SearchState>((set) => ({
  query: "",
  candidates: [],
  totalResults: 0,
  processingTimeSeconds: 0,
  isLoading: false,
  error: null,

  setQuery: (query) => set({ query }),
  setSearchResults: ({ candidates, totalResults, processingTimeSeconds }) =>
    set({ candidates, totalResults, processingTimeSeconds, isLoading: false, error: null }),
  setIsLoading: (isLoading) => set({ isLoading }),
  setError: (error) => set({ error, isLoading: false }),
}));
