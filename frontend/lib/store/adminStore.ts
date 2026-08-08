import { create } from "zustand";
import { HealthStatusResponse } from "../types/api";

interface AdminState {
  health: HealthStatusResponse | null;
  activeVersion: string;
  isLoading: boolean;
  setHealth: (health: HealthStatusResponse) => void;
  setActiveVersion: (version: string) => void;
  setIsLoading: (loading: boolean) => void;
}

export const useAdminStore = create<AdminState>((set) => ({
  health: null,
  activeVersion: "v1",
  isLoading: false,

  setHealth: (health) => set({ health }),
  setActiveVersion: (activeVersion) => set({ activeVersion }),
  setIsLoading: (isLoading) => set({ isLoading }),
}));
