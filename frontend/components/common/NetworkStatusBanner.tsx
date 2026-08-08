"use client";

import { useNetworkStatus } from "@/lib/hooks/useNetworkStatus";
import { WifiOff } from "lucide-react";

export function NetworkStatusBanner() {
  const { isOnline } = useNetworkStatus();

  if (isOnline) return null;

  return (
    <div className="bg-amber-600 text-slate-950 px-4 py-2 text-xs font-bold flex items-center justify-center gap-2 shadow-md animate-pulse">
      <WifiOff className="w-4 h-4" />
      <span>Offline Mode — Network connection lost. Reconnecting...</span>
    </div>
  );
}
