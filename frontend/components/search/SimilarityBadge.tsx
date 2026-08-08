import { cn } from "@/lib/utils";

interface Props {
  score: number;
}

export function SimilarityBadge({ score }: Props) {
  const percentage = Math.round(score * 100);

  return (
    <span
      className={cn(
        "px-2.5 py-0.5 rounded-full text-[10px] font-mono font-bold border shadow-sm",
        percentage >= 80
          ? "bg-emerald-950/80 border-emerald-500/40 text-emerald-300"
          : percentage >= 50
          ? "bg-cyan-950/80 border-cyan-500/40 text-cyan-300"
          : "bg-slate-800 border-slate-700 text-slate-400"
      )}
    >
      {percentage}% Match
    </span>
  );
}
