"use client";

import { useEffect } from "react";
import { usePathname } from "next/navigation";
import { useTelemetry } from "@/lib/hooks/useTelemetry";

export function TelemetryTracker() {
  const pathname = usePathname();
  const { trackEvent } = useTelemetry();

  useEffect(() => {
    const startTime = performance.now();

    trackEvent({
      event_name: "page_view",
      category: "page_load",
      metadata: { path: pathname },
    });

    return () => {
      const duration = performance.now() - startTime;
      trackEvent({
        event_name: "page_leave",
        category: "page_load",
        duration_ms: Math.round(duration),
        metadata: { path: pathname },
      });
    };
  }, [pathname, trackEvent]);

  return null;
}
