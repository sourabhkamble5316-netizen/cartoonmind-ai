"use client";

import Link from "next/link";
import { Citation } from "@/lib/types/api";
import { formatDuration } from "@/lib/utils";
import { Play, ExternalLink } from "lucide-react";

interface Props {
  citation: Citation;
}

export function CitationCard({ citation }: Props) {
  const timestampText = `${formatDuration(citation.start_seconds)} - ${formatDuration(citation.end_seconds)}`;
  const videoUrl = `/videos/${citation.video_id}?t=${citation.start_seconds}`;

  return (
    <div className="p-3 bg-slate-900/90 border border-slate-700/80 rounded-xl shadow-md hover:border-cyan-500/50 transition-all group">
      <div className="flex items-start justify-between gap-2 mb-1.5">
        <span className="text-xs font-semibold text-cyan-400 truncate max-w-[200px]">
          {citation.video_title || `Video ${citation.video_id}`}
        </span>
        <Link
          href={videoUrl}
          className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md bg-cyan-500/10 hover:bg-cyan-500/20 text-cyan-300 text-[10px] font-mono font-medium transition-colors"
        >
          <Play className="w-2.5 h-2.5 fill-current" />
          <span>{timestampText}</span>
          <ExternalLink className="w-2.5 h-2.5 opacity-60" />
        </Link>
      </div>

      <p className="text-xs text-slate-300 line-clamp-2 italic bg-slate-950/40 p-2 rounded-lg border border-slate-800/80">
        &ldquo;{citation.text}&rdquo;
      </p>
    </div>
  );
}
