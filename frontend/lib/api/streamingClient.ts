import { env } from "../config/env";
import { generateUUID } from "../utils";
import { Citation } from "../types/api";

export interface StreamCallbacks {
  onStageChange?: (stage: string) => void;
  onChunk?: (textDelta: string) => void;
  onCitations?: (citations: Citation[]) => void;
  onComplete?: (fullText: string, metadata?: Record<string, unknown>) => void;
  onError?: (error: Error) => void;
}

export class StreamingClient {
  private abortController: AbortController | null = null;

  /**
   * Connects to SSE chat endpoint and streams server-sent events.
   */
  public async streamChat(
    message: string,
    history: { sender: string; content: string }[],
    callbacks: StreamCallbacks
  ): Promise<void> {
    this.abort(); // Cancel any ongoing stream
    this.abortController = new AbortController();

    const requestId = generateUUID();
    const correlationId = generateUUID();

    try {
      const response = await fetch(env.sseUrl, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Accept: "text/event-stream",
          "x-request-id": requestId,
          "x-correlation-id": correlationId,
        },
        body: JSON.stringify({
          message,
          history,
        }),
        signal: this.abortController.signal,
      });

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: Failed to establish SSE connection.`);
      }

      if (!response.body) {
        throw new Error("Response body is empty.");
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder("utf-8");
      let buffer = "";
      let accumulatedText = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split("\n");
        buffer = lines.pop() || "";

        for (const line of lines) {
          const trimmed = line.trim();
          if (!trimmed || trimmed.startsWith(":")) continue; // Ignore empty lines & comments (heartbeats)

          if (trimmed.startsWith("data:")) {
            const dataStr = trimmed.slice(5).trim();
            if (dataStr === "[DONE]") {
              callbacks.onComplete?.(accumulatedText);
              return;
            }

            try {
              const parsed = JSON.parse(dataStr);
              if (parsed.event === "stage" && parsed.stage) {
                callbacks.onStageChange?.(parsed.stage);
              } else if (parsed.event === "chunk" && parsed.text) {
                accumulatedText += parsed.text;
                callbacks.onChunk?.(parsed.text);
              } else if (parsed.event === "citations" && parsed.citations) {
                callbacks.onCitations?.(parsed.citations);
              } else if (parsed.event === "complete") {
                callbacks.onComplete?.(parsed.text || accumulatedText, parsed.metadata);
              }
            } catch {
              // Fallback raw text chunk
              accumulatedText += dataStr;
              callbacks.onChunk?.(dataStr);
            }
          }
        }
      }

      callbacks.onComplete?.(accumulatedText);
    } catch (err: unknown) {
      if (err instanceof Error && err.name === "AbortError") {
        callbacks.onStageChange?.("CANCELLED");
        return;
      }
      callbacks.onError?.(err instanceof Error ? err : new Error(String(err)));
    }
  }

  /**
   * Aborts active stream.
   */
  public abort(): void {
    if (this.abortController) {
      this.abortController.abort();
      this.abortController = null;
    }
  }
}
