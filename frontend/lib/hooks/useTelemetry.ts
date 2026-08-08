"use client";

import { useCallback } from "react";
import { generateUUID } from "../utils";

export interface TelemetryEvent {
  event_name: string;
  category: "page_load" | "api_latency" | "sse_latency" | "client_error" | "user_interaction";
  duration_ms?: number;
  metadata?: Record<string, unknown>;
  timestamp?: string;
  request_id?: string;
  correlation_id?: string;
}

export function useTelemetry() {
  const trackEvent = useCallback((event: TelemetryEvent) => {
    const payload: TelemetryEvent = {
      ...event,
      timestamp: event.timestamp || new Date().toISOString(),
      request_id: event.request_id || generateUUID(),
      correlation_id: event.correlation_id || generateUUID(),
    };

    if (process.env.NODE_ENV === "development") {
      console.log(`[Telemetry ${payload.category.toUpperCase()}]`, payload);
    }
  }, []);

  return { trackEvent };
}
