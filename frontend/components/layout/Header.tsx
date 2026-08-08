"use client";

import { useEffect, useState } from "react";
import { ThemeToggle } from "./ThemeToggle";
import { fetchHealthStatus } from "@/lib/api/health";
import { Activity, User } from "lucide-react";
import { cn } from "@/lib/utils";

import { env } from "@/lib/config/env";

export function Header() {
  const [isBackendHealthy, setIsBackendHealthy] = useState<boolean | null>(null);

  useEffect(() => {
    let isMounted = true;
    let timeoutId: NodeJS.Timeout | null = null;
    let isPolling = false;
    let consecutiveFailures = 0;

    const pollHealth = async () => {
      if (isPolling) return; // Prevent overlapping requests
      isPolling = true;

      const startTime = performance.now();
      console.log("[Health Monitoring] Health request started");

      try {
        const data = await fetchHealthStatus();
        const duration = Math.round(performance.now() - startTime);

        if (data.status === "healthy" || data.status === "degraded") {
          consecutiveFailures = 0; // Reset consecutive failures on success
          console.log(`[Health Monitoring] Health response received in ${duration}ms: Healthy`);
          if (isMounted) {
            setIsBackendHealthy(true);
          }
        } else {
          consecutiveFailures += 1;
          console.warn(
            `[Health Monitoring] Health poll degraded (${consecutiveFailures}/${env.healthFailureThreshold})`
          );
          if (consecutiveFailures >= env.healthFailureThreshold && isMounted) {
            setIsBackendHealthy(false);
          }
        }
      } catch (error) {
        consecutiveFailures += 1;
        const duration = Math.round(performance.now() - startTime);
        console.error(
          `[Health Monitoring] Health request failed in ${duration}ms (${consecutiveFailures}/${env.healthFailureThreshold}):`,
          error
        );

        if (consecutiveFailures >= env.healthFailureThreshold && isMounted) {
          setIsBackendHealthy(false);
        }
      } finally {
        isPolling = false;

        // Schedule next poll recursively to guarantee zero request overlap
        if (isMounted) {
          timeoutId = setTimeout(pollHealth, env.healthPollInterval);
        }
      }
    };

    // Initial check
    pollHealth();

    return () => {
      isMounted = false;
      if (timeoutId) {
        clearTimeout(timeoutId);
      }
    };
  }, []);

  return (
    <header className="h-16 bg-slate-900/40 backdrop-blur-md border-b border-slate-800/80 px-6 flex items-center justify-between sticky top-0 z-20">
      {/* Search / Page Breadcrumb */}
      <div className="flex items-center gap-3">
        <h2 className="text-sm font-semibold text-slate-300">CartoonMind AI Operations Platform</h2>
      </div>

      {/* Action Controls & Health Status */}
      <div className="flex items-center gap-4">
        {/* Backend Health Badge */}
        <div
          className={cn(
            "flex items-center gap-2 px-3 py-1 rounded-full text-xs font-semibold border transition-all shadow-sm",
            isBackendHealthy === true
              ? "bg-emerald-950/60 border-emerald-500/30 text-emerald-400"
              : isBackendHealthy === false
              ? "bg-red-950/60 border-red-500/30 text-red-400"
              : "bg-slate-800 border-slate-700 text-slate-400"
          )}
        >
          <Activity className="w-3.5 h-3.5 animate-pulse" />
          <span>
            {isBackendHealthy === true
              ? "API Connected"
              : isBackendHealthy === false
              ? "API Offline"
              : "Checking API..."}
          </span>
        </div>

        <ThemeToggle />

        {/* User Profile Avatar Readiness */}
        <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-cyan-500 to-indigo-600 flex items-center justify-center text-white font-bold text-xs shadow-md border border-cyan-400/30">
          <User className="w-4 h-4" />
        </div>
      </div>
    </header>
  );
}
