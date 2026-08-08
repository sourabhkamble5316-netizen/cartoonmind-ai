"use client";

import { useJobStore } from "@/lib/store/jobStore";
import { IngestionStateBadge } from "@/components/ingestion/IngestionStateBadge";
import { formatDuration } from "@/lib/utils";
import { ErrorBoundary } from "@/components/common/ErrorBoundary";
import { ListOrdered, AlertTriangle, FileText } from "lucide-react";

export default function JobsPage() {
  const { jobs } = useJobStore();
  const jobList = Object.values(jobs);

  return (
    <ErrorBoundary fallbackTitle="Jobs Monitor Error">
      <div className="max-w-6xl mx-auto space-y-6 select-none">
        {/* Page Header */}
        <div className="flex items-center justify-between pb-4 border-b border-slate-800">
          <div>
            <h2 className="text-xl font-extrabold text-slate-100 flex items-center gap-2">
              <ListOrdered className="w-5 h-5 text-cyan-400" />
              Background Jobs & Dead-Letter Queue Monitor
            </h2>
            <p className="text-xs text-slate-400 mt-1">
              Track active, completed, failed, and cancelled background tasks with stage progress logs.
            </p>
          </div>
        </div>

        {/* Jobs Table Container */}
        <div className="bg-slate-900/80 border border-slate-800 rounded-2xl overflow-hidden shadow-xl">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs font-sans">
              <thead className="bg-slate-950/80 border-b border-slate-800 text-slate-400 uppercase font-mono tracking-wider text-[10px]">
                <tr>
                  <th className="p-4">Job ID</th>
                  <th className="p-4">Status</th>
                  <th className="p-4">Stage</th>
                  <th className="p-4">Progress</th>
                  <th className="p-4">Started At</th>
                  <th className="p-4">Duration</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/80 text-slate-200">
                {jobList.length === 0 ? (
                  <tr>
                    <td colSpan={6} className="p-8 text-center text-slate-500 font-mono">
                      No background jobs recorded yet. Launch an ingestion job from the Ingestion Pipeline tab.
                    </td>
                  </tr>
                ) : (
                  jobList.map((j) => (
                    <tr key={j.job_id} className="hover:bg-slate-800/40 transition-colors">
                      <td className="p-4 font-mono font-bold text-cyan-400">{j.job_id}</td>
                      <td className="p-4">
                        <IngestionStateBadge state={j.state} />
                      </td>
                      <td className="p-4 font-mono uppercase text-slate-300">{j.current_stage}</td>
                      <td className="p-4 font-mono font-semibold">{j.progress_percentage.toFixed(1)}%</td>
                      <td className="p-4 font-mono text-slate-400">
                        {new Date(j.started_at).toLocaleTimeString()}
                      </td>
                      <td className="p-4 font-mono text-slate-400">{formatDuration(j.duration)}</td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>

        {/* DLQ Log Info Box */}
        <div className="p-4 bg-amber-950/30 border border-amber-500/30 rounded-2xl flex items-start gap-3">
          <AlertTriangle className="w-5 h-5 text-amber-400 shrink-0 mt-0.5" />
          <div className="text-xs text-amber-200 space-y-1">
            <h4 className="font-bold flex items-center gap-1.5">
              <FileText className="w-3.5 h-3.5" />
              Dead-Letter Queue (DLQ) Audit Log Location
            </h4>
            <p className="text-slate-300">
              Persistent stage failures are recorded to <code className="bg-slate-950 px-1.5 py-0.5 rounded font-mono text-cyan-300">./data/ingestion/dlq/failed_ingestions.json</code> with stage stack traces.
            </p>
          </div>
        </div>
      </div>
    </ErrorBoundary>
  );
}
