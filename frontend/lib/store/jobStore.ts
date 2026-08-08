import { create } from "zustand";
import { JobStatus } from "../types/api";

interface JobState {
  jobs: Record<string, JobStatus>;
  activeJobId: string | null;
  jobVideoMap: Record<string, string>; // maps job_id -> video_id
  upsertJob: (job: JobStatus) => void;
  setActiveJobId: (jobId: string | null) => void;
  mapJobToVideo: (jobId: string, videoId: string) => void;
}

export const useJobStore = create<JobState>((set) => ({
  jobs: {},
  activeJobId: null,
  jobVideoMap: {},

  upsertJob: (job) =>
    set((state) => ({
      jobs: { ...state.jobs, [job.job_id]: job },
    })),

  setActiveJobId: (activeJobId) => set({ activeJobId }),

  mapJobToVideo: (jobId, videoId) =>
    set((state) => ({
      jobVideoMap: { ...state.jobVideoMap, [jobId]: videoId },
    })),
}));
