/**
 * Centralized Application Configuration & Feature Flags
 */

const baseApiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

export const env = {
  // API Base URL (Single Source of Truth)
  apiUrl: baseApiUrl,
  sseUrl: process.env.NEXT_PUBLIC_SSE_URL || `${baseApiUrl}/chat`,

  // Timeouts (milliseconds)
  defaultTimeoutMs: 30000,
  ingestTimeoutMs: 60000,

  // Health Monitoring
  healthPollInterval: Number(process.env.NEXT_PUBLIC_HEALTH_POLL_INTERVAL) || 10000,
  healthFailureThreshold: Number(process.env.NEXT_PUBLIC_HEALTH_FAILURE_THRESHOLD) || 3,
  healthTimeoutMs: Number(process.env.NEXT_PUBLIC_HEALTH_TIMEOUT_MS) || 5000,

  // Pagination Defaults
  defaultPageSize: 10,
  maxPageSize: 50,

  // Retry Policies
  maxRetries: 3,
  retryDelayMs: 1000,

  // Feature Flags
  featureFlags: {
    enableAuthReadiness: true,
    enableSSEStreaming: true,
    enableParentChildContext: true,
    enablePWA: true,
    enableTelemetry: true,
    enableI18n: true,
  },

  // Observability & Tracing
  appVersion: "1.0.0",
  appName: "CartoonMind AI Frontend",
};
