"use client";

import { useState, FormEvent } from "react";
import { submitIngestionJob, IngestionPayload } from "@/lib/api/ingest";
import { showToast } from "@/components/layout/NotificationToast";
import { DownloadCloud, Sparkles, Film, Layers, RotateCcw, Loader2 } from "lucide-react";

interface Props {
  onJobSubmitted: (jobId: string) => void;
}

export function IngestionForm({ onJobSubmitted }: Props) {
  const [youtubeUrl, setYoutubeUrl] = useState("");
  const [namespace, setNamespace] = useState("dev");
  const [collectionVersion, setCollectionVersion] = useState("v1");
  const [forceReindex, setForceReindex] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    if (!youtubeUrl.trim() || isSubmitting) return;

    setIsSubmitting(true);
    try {
      const payload: IngestionPayload = {
        youtube_url: youtubeUrl.trim(),
        namespace: namespace.trim() || "dev",
        collection_version: collectionVersion.trim() || "v1",
        force_reindex: forceReindex,
      };

      const result = await submitIngestionJob(payload);
      if (result.state === "ALREADY_INDEXED") {
        showToast(`Video is already indexed in PostgreSQL! Ingestion skipped.`, "info");
      } else {
        showToast(`Ingestion job '${result.job_id}' submitted successfully!`, "success");
        onJobSubmitted(result.job_id);
      }
      setYoutubeUrl("");
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : "Failed submitting ingestion job.";
      showToast(msg, "error");
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="p-6 bg-slate-900/90 border border-slate-800 rounded-2xl space-y-6 shadow-xl backdrop-blur-xl">
      <div className="flex items-center gap-3 pb-4 border-b border-slate-800">
        <div className="p-2.5 rounded-xl bg-cyan-500/10 border border-cyan-500/30 text-cyan-400">
          <DownloadCloud className="w-5 h-5" />
        </div>
        <div>
          <h3 className="text-base font-bold text-slate-100">Submit Ingestion Target</h3>
          <p className="text-xs text-slate-400">Supports single YouTube videos, playlists, Shorts, or channels.</p>
        </div>
      </div>

      {/* Target URL Input */}
      <div className="space-y-2">
        <label className="block text-xs font-bold uppercase tracking-wider text-slate-300 flex items-center gap-2">
          <Film className="w-4 h-4 text-red-500" />
          <span>YouTube Target URL</span>
        </label>
        <input
          type="url"
          required
          value={youtubeUrl}
          onChange={(e) => setYoutubeUrl(e.target.value)}
          placeholder="https://www.youtube.com/watch?v=VIDEO_ID"
          className="w-full bg-slate-950/80 border border-slate-800 focus:border-cyan-500/80 rounded-xl px-4 py-3 text-sm text-slate-100 placeholder-slate-500 focus:outline-none transition-colors"
        />
      </div>

      {/* Settings Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="space-y-2">
          <label className="block text-xs font-semibold text-slate-400 flex items-center gap-1.5">
            <Layers className="w-3.5 h-3.5 text-cyan-400" />
            <span>Target Namespace</span>
          </label>
          <input
            type="text"
            value={namespace}
            onChange={(e) => setNamespace(e.target.value)}
            className="w-full bg-slate-950/80 border border-slate-800 focus:border-cyan-500/80 rounded-xl px-3 py-2 text-xs font-mono text-slate-200 focus:outline-none"
          />
        </div>

        <div className="space-y-2">
          <label className="block text-xs font-semibold text-slate-400 flex items-center gap-1.5">
            <Layers className="w-3.5 h-3.5 text-indigo-400" />
            <span>Collection Version</span>
          </label>
          <input
            type="text"
            value={collectionVersion}
            onChange={(e) => setCollectionVersion(e.target.value)}
            className="w-full bg-slate-950/80 border border-slate-800 focus:border-cyan-500/80 rounded-xl px-3 py-2 text-xs font-mono text-slate-200 focus:outline-none"
          />
        </div>
      </div>

      {/* Force Reindex Checkbox */}
      <div className="flex items-center gap-2 pt-2">
        <input
          type="checkbox"
          id="forceReindex"
          checked={forceReindex}
          onChange={(e) => setForceReindex(e.target.checked)}
          className="w-4 h-4 rounded border-slate-800 bg-slate-950 text-cyan-500 focus:ring-cyan-500/40"
        />
        <label htmlFor="forceReindex" className="text-xs text-slate-300 font-medium flex items-center gap-1.5 cursor-pointer">
          <RotateCcw className="w-3.5 h-3.5 text-amber-400" />
          <span>Force Reindex (Bypass idempotency duplicate video skips)</span>
        </label>
      </div>

      {/* Submit Button */}
      <button
        type="submit"
        disabled={!youtubeUrl.trim() || isSubmitting}
        className="w-full py-3 bg-gradient-to-r from-cyan-500 to-indigo-600 hover:from-cyan-400 hover:to-indigo-500 disabled:opacity-40 text-white font-bold text-sm rounded-xl transition-all shadow-lg active:scale-95 flex items-center justify-center gap-2"
      >
        {isSubmitting ? <Loader2 className="w-4 h-4 animate-spin" /> : <Sparkles className="w-4 h-4" />}
        <span>Launch YouTube Ingestion Job</span>
      </button>
    </form>
  );
}
