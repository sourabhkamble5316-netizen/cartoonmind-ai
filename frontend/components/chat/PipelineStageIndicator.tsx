"use client";

import { PipelineStage } from "@/lib/types/api";
import { Loader2, PlayCircle } from "lucide-react";
import { cn } from "@/lib/utils";

const STAGES: { key: PipelineStage; label: string }[] = [
  { key: "INITIALIZE", label: "Init" },
  { key: "INPUT_GUARDRAILS", label: "Moderation" },
  { key: "LOAD_MEMORY", label: "Memory" },
  { key: "PLAN", label: "Planner" },
  { key: "RETRIEVE", label: "Retrieval" },
  { key: "RERANK", label: "Rerank" },
  { key: "GENERATE", label: "Synthesis" },
  { key: "OUTPUT_GUARDRAILS", label: "Safety" },
  { key: "EVALUATE", label: "RAG Eval" },
  { key: "FINALIZE", label: "Final" },
];

interface Props {
  currentStage: PipelineStage | "CANCELLED" | "IDLE";
}

export function PipelineStageIndicator({ currentStage }: Props) {
  if (currentStage === "IDLE") return null;

  if (currentStage === "CANCELLED") {
    return (
      <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-amber-950/60 border border-amber-500/30 text-amber-300 text-xs font-mono">
        <PlayCircle className="w-4 h-4 text-amber-400" />
        <span>Stream Generation Cancelled by User</span>
      </div>
    );
  }

  const currentIndex = STAGES.findIndex((s) => s.key === currentStage);

  return (
    <div className="w-full bg-slate-900/90 border border-cyan-500/20 rounded-xl p-3 shadow-lg backdrop-blur-md select-none">
      <div className="flex items-center justify-between mb-2">
        <div className="flex items-center gap-2 text-xs font-semibold text-cyan-400">
          <Loader2 className="w-3.5 h-3.5 animate-spin" />
          <span>Live Execution Flight: {currentStage}</span>
        </div>
        <span className="text-[10px] font-mono text-slate-400">
          {currentIndex >= 0 ? `${currentIndex + 1}/${STAGES.length}` : "Processing"}
        </span>
      </div>

      {/* Stage Nodes Bar */}
      <div className="flex items-center gap-1 overflow-x-auto pb-1 scrollbar-none">
        {STAGES.map((s, idx) => {
          const isDone = currentIndex > idx;
          const isCurrent = currentStage === s.key;

          return (
            <div
              key={s.key}
              className={cn(
                "flex-1 min-w-[55px] px-1.5 py-1 rounded-md text-[10px] font-mono text-center transition-all border",
                isCurrent
                  ? "bg-cyan-500/20 border-cyan-400 text-cyan-200 font-bold shadow-sm animate-pulse"
                  : isDone
                  ? "bg-slate-800/80 border-slate-700 text-slate-400"
                  : "bg-slate-950/40 border-slate-800 text-slate-600"
              )}
            >
              {s.label}
            </div>
          );
        })}
      </div>
    </div>
  );
}
