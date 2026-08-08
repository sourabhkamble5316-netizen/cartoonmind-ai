"use client";

import Link from "next/link";
import { SearchCandidate } from "@/lib/types/api";
import { formatDuration } from "@/lib/utils";
import { SimilarityBadge } from "./SimilarityBadge";
import { Play, Film, Clock, Eye } from "lucide-react";

interface Props {
  candidate: SearchCandidate;
}

export function VideoCard({ candidate }: Props) {
  const timeText = `${formatDuration(candidate.start_seconds)} - ${formatDuration(candidate.end_seconds)}`;
  const videoUrl = `/videos/${candidate.video_id}?t=${candidate.start_seconds}`;

  return (
    <div className="bg-slate-900/80 border border-slate-800 hover:border-cyan-500/40 rounded-2xl p-4 shadow-lg transition-all hover:shadow-cyan-500/5 group flex flex-col md:flex-row gap-4">
      {/* Thumbnail */}
      <div className="relative w-full md:w-56 h-32 bg-slate-950 rounded-xl overflow-hidden shrink-0 border border-slate-800">
        {candidate.video?.thumbnail_url ? (
          // eslint-disable-next-line @next/next/no-img-element
          <img
            src={candidate.video.thumbnail_url}
            alt={candidate.video.title}
            className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
          />
        ) : (
          <div className="w-full h-full flex items-center justify-center text-slate-700">
            <Film className="w-10 h-10" />
          </div>
        )}
        <span className="absolute bottom-2 right-2 px-2 py-0.5 rounded bg-slate-950/80 text-white text-[10px] font-mono font-semibold backdrop-blur-md">
          {formatDuration(candidate.video?.duration_seconds || 0)}
        </span>
      </div>

      {/* Metadata & Transcript Snippet */}
      <div className="flex-1 flex flex-col justify-between space-y-2">
        <div>
          <div className="flex items-start justify-between gap-2 mb-1">
            <h3 className="font-bold text-slate-100 text-base group-hover:text-cyan-400 transition-colors line-clamp-1">
              {candidate.video?.title || `Video ${candidate.video_id}`}
            </h3>
            <SimilarityBadge score={candidate.score} />
          </div>

          <div className="flex items-center gap-4 text-xs text-slate-400 mb-2 font-mono">
            <span className="flex items-center gap-1">
              <Eye className="w-3.5 h-3.5" />
              {candidate.video?.view_count?.toLocaleString() || 0} views
            </span>
            <span className="flex items-center gap-1">
              <Clock className="w-3.5 h-3.5" />
              {timeText}
            </span>
          </div>

          <p className="text-xs text-slate-300 line-clamp-2 italic bg-slate-950/50 p-2.5 rounded-xl border border-slate-800/80 font-sans">
            &ldquo;{candidate.text}&rdquo;
          </p>
        </div>

        {/* Action Button */}
        <div className="flex items-center justify-end gap-3 pt-2">
          <Link
            href={videoUrl}
            className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-xl bg-cyan-500/10 hover:bg-cyan-500/20 text-cyan-300 border border-cyan-500/30 text-xs font-semibold transition-all shadow-sm active:scale-95"
          >
            <Play className="w-3.5 h-3.5 fill-current" />
            <span>Open Transcript at {formatDuration(candidate.start_seconds)}</span>
          </Link>
        </div>
      </div>
    </div>
  );
}
