"use client";

import { useState, useEffect } from "react";
import { IngestionForm } from "@/components/ingestion/IngestionForm";
import { IngestionProgressBar } from "@/components/ingestion/IngestionProgressBar";
import { fetchJobStatus, cancelJob } from "@/lib/api/jobs";
import { JobStatus } from "@/lib/types/api";
import { useJobStore } from "@/lib/store/jobStore";
import { showToast } from "@/components/layout/NotificationToast";
import { ErrorBoundary } from "@/components/common/ErrorBoundary";
import { DownloadCloud, Activity } from "lucide-react";

export default function IngestionDashboardPage() {
  const { activeJobId, upsertJob, setActiveJobId } = useJobStore();
  const [monitoredJobs, setMonitoredJobs] = useState<JobStatus[]>([]);

  // Poll active job status
  useEffect(() => {
    if (!activeJobId) return;

    const interval = setInterval(async () => {
      try {
        const jobData = await fetchJobStatus(activeJobId);
        upsertJob(jobData);
        setMonitoredJobs((prev) => {
          const idx = prev.findIndex((j) => j.job_id === jobData.job_id);
          if (idx !== -1) {
            const updated = [...prev];
            updated[idx] = jobData;
            return updated;
          }
          return [jobData, ...prev];
        });

        if (jobData.state === "COMPLETED" || jobData.state === "FAILED" || jobData.state === "CANCELLED") {
          clearInterval(interval);
        }
      } catch (err) {
        console.error("Job status polling error:", err);
      }
    }, 2000);

    return () => clearInterval(interval);
  }, [activeJobId, upsertJob]);

  const handleJobSubmitted = (jobId: string) => {
    setActiveJobId(jobId);
    const initialJob: JobStatus = {
      job_id: jobId,
      state: "PENDING",
      progress_percentage: 0,
      current_stage: "VALIDATING",
      started_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
      duration: 0,
    };
    upsertJob(initialJob);
    setMonitoredJobs((prev) => [initialJob, ...prev]);
  };

  const handleCancelJob = async (jobId: string) => {
    try {
      await cancelJob(jobId);
      showToast(`Job '${jobId}' cancelled successfully.`, "info");
      const updated = await fetchJobStatus(jobId);
      upsertJob(updated);
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : "Failed cancelling job.";
      showToast(msg, "error");
    }
  };

  return (
    <ErrorBoundary fallbackTitle="Ingestion Dashboard Error">
      <div className="max-w-5xl mx-auto space-y-6 select-none">
        {/* Page Header */}
        <div className="flex items-center justify-between pb-4 border-b border-slate-800">
          <div>
            <h2 className="text-xl font-extrabold text-slate-100 flex items-center gap-2">
              <DownloadCloud className="w-5 h-5 text-cyan-400" />
              YouTube Ingestion Pipeline Dashboard
            </h2>
            <p className="text-xs text-slate-400 mt-1">
              Extract metadata, captions, generate embeddings, and index into PostgreSQL and ChromaDB.
            </p>
          </div>
        </div>

        {/* Form Component */}
        <IngestionForm onJobSubmitted={handleJobSubmitted} />

        {/* Active Monitored Jobs */}
        {monitoredJobs.length > 0 && (
          <div className="space-y-4">
            <h3 className="text-sm font-bold text-slate-200 flex items-center gap-2">
              <Activity className="w-4 h-4 text-cyan-400 animate-pulse" />
              Live Ingestion Progress Tracker
            </h3>

            <div className="space-y-3">
              {monitoredJobs.map((job) => (
                <IngestionProgressBar key={job.job_id} job={job} onCancel={handleCancelJob} />
              ))}
            </div>
          </div>
        )}
      </div>
    </ErrorBoundary>
  );
}
