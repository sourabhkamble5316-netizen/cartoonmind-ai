import { IngestionState } from "@/lib/types/api";
import { cn } from "@/lib/utils";

interface Props {
  state: IngestionState | string;
}

export function IngestionStateBadge({ state }: Props) {
  const isCompleted = state === "COMPLETED";
  const isFailed = state === "FAILED";
  const isCancelled = state === "CANCELLED";
  const isPending = state === "PENDING";

  return (
    <span
      className={cn(
        "px-2.5 py-1 rounded-full text-[10px] font-mono font-extrabold border uppercase shadow-sm tracking-wider",
        isCompleted
          ? "bg-emerald-950/80 border-emerald-500/40 text-emerald-300"
          : isFailed
          ? "bg-red-950/80 border-red-500/40 text-red-300"
          : isCancelled
          ? "bg-amber-950/80 border-amber-500/40 text-amber-300"
          : isPending
          ? "bg-slate-800 border-slate-700 text-slate-400"
          : "bg-cyan-950/80 border-cyan-500/40 text-cyan-300 animate-pulse"
      )}
    >
      {state}
    </span>
  );
}
