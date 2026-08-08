"use client";

import { JobStatus } from "@/lib/types/api";
import { IngestionStateBadge } from "./IngestionStateBadge";
import { formatDuration } from "@/lib/utils";
import { useJobStore } from "@/lib/store/jobStore";
import Link from "next/link";
import { Loader2, Sparkles } from "lucide-react";

interface Props {
  job: JobStatus;
  onCancel?: (jobId: string) => void;
}

export function IngestionProgressBar({ job, onCancel }: Props) {
  const isRunning = job.state === "RUNNING" || job.state === "PENDING";
  const { jobVideoMap } = useJobStore();
  const videoId = jobVideoMap[job.job_id];

  return (
    <div className="p-4 bg-slate-900/90 border border-slate-800 rounded-2xl space-y-3 shadow-xl backdrop-blur-md">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          {isRunning && <Loader2 className="w-4 h-4 text-cyan-400 animate-spin" />}
          <span className="font-mono text-xs font-bold text-slate-200">
            Job ID: {job.job_id}
          </span>
          <IngestionStateBadge state={job.state} />
        </div>

        {isRunning && onCancel && (
          <button
            type="button"
            onClick={() => onCancel(job.job_id)}
            className="px-3 py-1 rounded-lg bg-red-500/10 hover:bg-red-500/20 text-red-300 border border-red-500/30 text-xs font-semibold transition-colors"
          >
            Cancel Job
          </button>
        )}
      </div>

      {/* Progress Track */}
      <div className="w-full bg-slate-950 rounded-full h-3 overflow-hidden border border-slate-800 p-0.5">
        <div
          className="bg-gradient-to-r from-cyan-500 to-indigo-600 h-full rounded-full transition-all duration-500 shadow-sm shadow-cyan-500/50"
          style={{ width: `${Math.min(100, Math.max(0, job.progress_percentage))}%` }}
        />
      </div>

      {/* Metrics Row */}
      <div className="flex flex-wrap items-center justify-between text-xs font-mono text-slate-400 pt-1">
        <span>Current Stage: <strong className="text-cyan-300 uppercase">{job.current_stage}</strong></span>
        <span>Progress: <strong className="text-slate-200">{job.progress_percentage.toFixed(1)}%</strong></span>
        <span>Duration: <strong className="text-slate-200">{formatDuration(job.duration)}</strong></span>
      </div>

      {job.error_message && (
        <div className="p-2.5 bg-red-950/60 border border-red-500/40 rounded-xl text-red-300 text-xs font-mono">
          Error: {job.error_message}
        </div>
      )}

      {job.state === "COMPLETED" && videoId && (
        <Link
          href={`/videos/${videoId}`}
          className="mt-3 w-full py-2.5 bg-gradient-to-tr from-cyan-500 to-indigo-600 hover:from-cyan-400 hover:to-indigo-500 text-white font-semibold text-xs rounded-xl flex items-center justify-center gap-1.5 shadow-md active:scale-95 transition-all"
        >
          <Sparkles className="w-3.5 h-3.5" />
          <span>View Video Intelligence</span>
        </Link>
      )}
    </div>
  );
}
