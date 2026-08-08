"use client";

import { useState } from "react";
import { promoteCollectionVersion } from "@/lib/api/health";
import { showToast } from "@/components/layout/NotificationToast";
import { Layers, ArrowRight, Loader2 } from "lucide-react";

export function VersionSelector() {
  const [namespace, setNamespace] = useState("dev");
  const [targetVersion, setTargetVersion] = useState("v2");
  const [isPromoting, setIsPromoting] = useState(false);

  const handlePromote = async () => {
    if (isPromoting) return;
    setIsPromoting(true);

    try {
      const success = await promoteCollectionVersion(namespace, targetVersion);
      if (success) {
        showToast(`ChromaDB active collection promoted to '${targetVersion}'!`, "success");
      } else {
        showToast("Version promotion failed.", "error");
      }
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : "Failed promoting collection version.";
      showToast(msg, "error");
    } finally {
      setIsPromoting(false);
    }
  };

  return (
    <div className="p-6 bg-slate-900/90 border border-slate-800 rounded-2xl space-y-4 shadow-xl backdrop-blur-xl">
      <div className="flex items-center gap-3 pb-3 border-b border-slate-800">
        <div className="p-2.5 rounded-xl bg-cyan-500/10 border border-cyan-500/30 text-cyan-400">
          <Layers className="w-5 h-5" />
        </div>
        <div>
          <h3 className="text-base font-bold text-slate-100">Atomic ChromaDB Version Promotion</h3>
          <p className="text-xs text-slate-400">Promotes new vector collection versions without downtime.</p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label className="block text-xs font-semibold text-slate-400 mb-1">Namespace</label>
          <input
            type="text"
            value={namespace}
            onChange={(e) => setNamespace(e.target.value)}
            className="w-full bg-slate-950/80 border border-slate-800 rounded-xl px-3 py-2 text-xs font-mono text-slate-200 focus:outline-none"
          />
        </div>
        <div>
          <label className="block text-xs font-semibold text-slate-400 mb-1">Target Version</label>
          <input
            type="text"
            value={targetVersion}
            onChange={(e) => setTargetVersion(e.target.value)}
            className="w-full bg-slate-950/80 border border-slate-800 rounded-xl px-3 py-2 text-xs font-mono text-slate-200 focus:outline-none"
          />
        </div>
      </div>

      <button
        onClick={handlePromote}
        disabled={isPromoting}
        className="w-full py-2.5 bg-gradient-to-r from-cyan-500 to-indigo-600 hover:from-cyan-400 hover:to-indigo-500 text-white font-bold text-xs rounded-xl transition-all shadow-md active:scale-95 flex items-center justify-center gap-2"
      >
        {isPromoting ? <Loader2 className="w-4 h-4 animate-spin" /> : <ArrowRight className="w-4 h-4" />}
        <span>Promote Version Pointer</span>
      </button>
    </div>
  );
}
