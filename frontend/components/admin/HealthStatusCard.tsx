import { CheckCircle2, XCircle } from "lucide-react";
import { cn } from "@/lib/utils";

interface Props {
  title: string;
  isHealthy: boolean;
  details?: string;
}

export function HealthStatusCard({ title, isHealthy, details }: Props) {
  return (
    <div className="p-4 bg-slate-900/80 border border-slate-800 rounded-2xl flex items-center justify-between shadow-lg">
      <div className="space-y-1">
        <h4 className="text-sm font-bold text-slate-100">{title}</h4>
        {details && <p className="text-xs text-slate-400 font-mono">{details}</p>}
      </div>

      <div
        className={cn(
          "flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-mono font-bold border shadow-sm",
          isHealthy
            ? "bg-emerald-950/80 border-emerald-500/40 text-emerald-300"
            : "bg-red-950/80 border-red-500/40 text-red-300"
        )}
      >
        {isHealthy ? (
          <>
            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
            <span>Operational</span>
          </>
        ) : (
          <>
            <XCircle className="w-3.5 h-3.5 text-red-400" />
            <span>Unreachable</span>
          </>
        )}
      </div>
    </div>
  );
}
