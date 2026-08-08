import { create } from "zustand";
import { ChatMessage, Citation, PipelineStage } from "../types/api";

interface ChatState {
  messages: ChatMessage[];
  currentStage: PipelineStage | "CANCELLED" | "IDLE";
  isStreaming: boolean;
  addMessage: (msg: ChatMessage) => void;
  updateLastAssistantMessage: (textDelta: string) => void;
  setStage: (stage: PipelineStage | "CANCELLED" | "IDLE") => void;
  setCitations: (citations: Citation[]) => void;
  setProviderUsed: (providerUsed: string) => void;
  setLastAssistantMessage: (
    content: string,
    citations?: Citation[],
    providerUsed?: string
  ) => void;
  setIsStreaming: (streaming: boolean) => void;
  clearMessages: () => void;
}

export const useChatStore = create<ChatState>((set) => ({
  messages: [
    {
      id: "msg_welcome",
      sender: "assistant",
      content:
        "Welcome to CartoonMind AI! Search cartoon videos, ingest transcripts, and ask questions grounded in video content.",
      timestamp: new Date().toISOString(),
    },
  ],
  currentStage: "IDLE",
  isStreaming: false,

  addMessage: (msg) =>
    set((state) => ({ messages: [...state.messages, msg] })),

  updateLastAssistantMessage: (textDelta) =>
    set((state) => {
      const msgs = [...state.messages];
      const lastIndex = msgs.findLastIndex((m) => m.sender === "assistant");
      if (lastIndex !== -1) {
        msgs[lastIndex] = {
          ...msgs[lastIndex],
          content: msgs[lastIndex].content + textDelta,
        };
      }
      return { messages: msgs };
    }),

  setStage: (stage) => set({ currentStage: stage }),

  setCitations: (citations) =>
    set((state) => {
      const msgs = [...state.messages];
      const lastIndex = msgs.findLastIndex((m) => m.sender === "assistant");
      if (lastIndex !== -1) {
        msgs[lastIndex] = {
          ...msgs[lastIndex],
          citations,
        };
      }
      return { messages: msgs };
    }),

  setProviderUsed: (providerUsed: string) =>
    set((state) => {
      const msgs = [...state.messages];
      const lastIndex = msgs.findLastIndex((m) => m.sender === "assistant");
      if (lastIndex !== -1) {
        msgs[lastIndex] = {
          ...msgs[lastIndex],
          providerUsed,
        };
      }
      return { messages: msgs };
    }),

  setLastAssistantMessage: (
    content: string,
    citations?: Citation[],
    providerUsed?: string
  ) =>
    set((state) => {
      const msgs = [...state.messages];
      const lastIndex = msgs.findLastIndex((m) => m.sender === "assistant");
      if (lastIndex !== -1) {
        msgs[lastIndex] = {
          ...msgs[lastIndex],
          content,
          citations: citations || msgs[lastIndex].citations,
          providerUsed: providerUsed || msgs[lastIndex].providerUsed,
          isStreaming: false,
        };
      }
      return { messages: msgs };
    }),

  setIsStreaming: (isStreaming) => set({ isStreaming }),

  clearMessages: () =>
    set({
      messages: [],
      currentStage: "IDLE",
      isStreaming: false,
    }),
}));
