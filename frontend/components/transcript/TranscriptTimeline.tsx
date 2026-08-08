"use client";

import { useState } from "react";
import { TranscriptChunk } from "@/lib/types/api";
import { formatDuration } from "@/lib/utils";
import { Play, Search, Maximize2 } from "lucide-react";
import { cn } from "@/lib/utils";

interface Props {
  chunks: TranscriptChunk[];
  activeSeconds?: number;
  onSeek?: (seconds: number) => void;
  onExpandParentChild?: (chunkId: string) => void;
}

export function TranscriptTimeline({
  chunks,
  activeSeconds = 0,
  onSeek,
  onExpandParentChild,
}: Props) {
  const [filterQuery, setFilterQuery] = useState("");

  const filteredChunks = chunks.filter((c) =>
    c.text.toLowerCase().includes(filterQuery.toLowerCase())
  );

  return (
    <div className="flex flex-col h-full bg-slate-900/80 border border-slate-800 rounded-2xl p-4 shadow-xl backdrop-blur-md">
      {/* Search Header */}
      <div className="flex items-center justify-between gap-3 mb-4 pb-3 border-b border-slate-800">
        <h3 className="font-bold text-slate-100 text-sm flex items-center gap-2">
          <span>Interactive Transcript Timeline</span>
          <span className="text-xs font-mono text-cyan-400 font-normal">
            ({filteredChunks.length} segments)
          </span>
        </h3>

        <div className="relative max-w-xs w-full">
          <Search className="w-4 h-4 text-slate-500 absolute left-3 top-2.5" />
          <input
            type="text"
            value={filterQuery}
            onChange={(e) => setFilterQuery(e.target.value)}
            placeholder="Search transcript text..."
            className="w-full bg-slate-950/80 border border-slate-800 focus:border-cyan-500/80 rounded-xl pl-9 pr-3 py-1.5 text-xs text-slate-200 focus:outline-none"
          />
        </div>
      </div>

      {/* Segments List */}
      <div className="flex-1 overflow-y-auto space-y-2.5 pr-2 scrollbar-thin scrollbar-thumb-slate-800 max-h-[500px]">
        {filteredChunks.length === 0 ? (
          <div className="text-center py-8 text-xs text-slate-500">
            No matching transcript segments found.
          </div>
        ) : (
          filteredChunks.map((chunk) => {
            const isCurrent =
              activeSeconds >= chunk.timestamps.start_seconds &&
              activeSeconds <= chunk.timestamps.end_seconds;

            return (
              <div
                key={chunk.id}
                onClick={() => onSeek?.(chunk.timestamps.start_seconds)}
                className={cn(
                  "p-3 rounded-xl border transition-all cursor-pointer group flex items-start gap-3",
                  isCurrent
                    ? "bg-cyan-500/10 border-cyan-500/40 text-cyan-200 shadow-md shadow-cyan-500/10"
                    : "bg-slate-950/40 border-slate-800/80 hover:bg-slate-800/60 hover:border-slate-700 text-slate-300"
                )}
              >
                <button
                  type="button"
                  className={cn(
                    "px-2.5 py-1 rounded-lg text-xs font-mono font-bold flex items-center gap-1 shrink-0 transition-colors",
                    isCurrent
                      ? "bg-cyan-500 text-slate-950 shadow-sm"
                      : "bg-slate-800 text-cyan-400 group-hover:bg-cyan-500/20"
                  )}
                >
                  <Play className="w-3 h-3 fill-current" />
                  <span>{formatDuration(chunk.timestamps.start_seconds)}</span>
                </button>

                <p className="text-xs leading-relaxed flex-1 font-sans">
                  {chunk.text}
                </p>

                {onExpandParentChild && (
                  <button
                    type="button"
                    onClick={(e) => {
                      e.stopPropagation();
                      onExpandParentChild(chunk.id);
                    }}
                    className="p-1 rounded-md text-slate-500 hover:text-cyan-400 hover:bg-slate-800 transition-colors opacity-0 group-hover:opacity-100"
                    title="Expand Parent-Child Context Window"
                  >
                    <Maximize2 className="w-3.5 h-3.5" />
                  </button>
                )}
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}
