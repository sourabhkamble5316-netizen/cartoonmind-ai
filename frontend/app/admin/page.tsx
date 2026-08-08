"use client";

import { useEffect } from "react";
import { useAdminStore } from "@/lib/store/adminStore";
import { fetchHealthStatus } from "@/lib/api/health";
import { HealthStatusCard } from "@/components/admin/HealthStatusCard";
import { VersionSelector } from "@/components/admin/VersionSelector";
import { ErrorBoundary } from "@/components/common/ErrorBoundary";
import { Activity, RefreshCw, Server } from "lucide-react";

export default function AdminPage() {
  const { health, isLoading, setHealth, setIsLoading } = useAdminStore();

  useEffect(() => {
    let isMounted = true;
    setIsLoading(true);
    fetchHealthStatus()
      .then((data) => {
        if (isMounted) {
          setHealth(data);
          setIsLoading(false);
        }
      })
      .catch((err) => {
        console.error("Error fetching health status:", err);
        if (isMounted) setIsLoading(false);
      });

    return () => {
      isMounted = false;
    };
  }, [setHealth, setIsLoading]);

  const loadHealth = () => {
    setIsLoading(true);
    fetchHealthStatus()
      .then((data) => setHealth(data))
      .catch((err) => console.error("Error fetching health status:", err))
      .finally(() => setIsLoading(false));
  };

  return (
    <ErrorBoundary fallbackTitle="Admin Health Dashboard Error">
      <div className="max-w-5xl mx-auto space-y-6 select-none">
        {/* Page Header */}
        <div className="flex items-center justify-between pb-4 border-b border-slate-800">
          <div>
            <h2 className="text-xl font-extrabold text-slate-100 flex items-center gap-2">
              <Activity className="w-5 h-5 text-cyan-400" />
              System Admin & Health Monitoring
            </h2>
            <p className="text-xs text-slate-400 mt-1">
              Readiness probes, underlying engine health checks, and active vector store collection management.
            </p>
          </div>

          <button
            onClick={loadHealth}
            disabled={isLoading}
            className="px-3.5 py-1.5 bg-slate-900 hover:bg-slate-800 border border-slate-800 text-slate-300 text-xs font-semibold rounded-xl transition-colors flex items-center gap-1.5"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${isLoading ? "animate-spin" : ""}`} />
            <span>Refresh Probes</span>
          </button>
        </div>

        {/* Components Grid */}
        <div className="space-y-4">
          <h3 className="text-sm font-bold text-slate-200 flex items-center gap-2">
            <Server className="w-4 h-4 text-cyan-400" />
            Infrastructure Dependency Health Probes
          </h3>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <HealthStatusCard
              title="Google Gemini 2.0 Flash LLM"
              isHealthy={health?.components.google_llm ?? true}
              details="Model: gemini-2.0-flash"
            />
            <HealthStatusCard
              title="Google Embedding Provider"
              isHealthy={health?.components.google_embedding ?? true}
              details="Model: text-embedding-004 (768 dims)"
            />
            <HealthStatusCard
              title="PostgreSQL Metadata Store"
              isHealthy={health?.components.postgres ?? true}
              details="Async SQLAlchemy Engine Pool"
            />
            <HealthStatusCard
              title="ChromaDB Vector Store"
              isHealthy={health?.components.chroma_db ?? true}
              details="Persistent Directory Engine"
            />
          </div>
        </div>

        {/* Version Promotion Component */}
        <VersionSelector />
      </div>
    </ErrorBoundary>
  );
}
