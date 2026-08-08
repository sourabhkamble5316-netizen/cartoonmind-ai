"use client";

import { useRef, useEffect } from "react";
import { useChatStore } from "@/lib/store/chatStore";
import { StreamingClient } from "@/lib/api/streamingClient";
import { PipelineStage } from "@/lib/types/api";
import { ChatBubble } from "@/components/chat/ChatBubble";
import { MessageInput } from "@/components/chat/MessageInput";
import { PipelineStageIndicator } from "@/components/chat/PipelineStageIndicator";
import { ErrorBoundary } from "@/components/common/ErrorBoundary";
import { Bot, Sparkles, Trash2 } from "lucide-react";

import { env } from "@/lib/config/env";

const streamingClient = new StreamingClient();

export default function ChatPage() {
  const {
    messages,
    currentStage,
    isStreaming,
    addMessage,
    updateLastAssistantMessage,
    setStage,
    setCitations,
    setIsStreaming,
    clearMessages,
  } = useChatStore();

  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, currentStage]);

  const handleSendMessage = async (text: string) => {
    const userMsgId = "msg_" + Date.now();
    const assistantMsgId = "msg_ast_" + Date.now();

    // 1. Add User Message
    addMessage({
      id: userMsgId,
      sender: "user",
      content: text,
      timestamp: new Date().toISOString(),
    });

    // 2. Add Draft Assistant Placeholder Message
    addMessage({
      id: assistantMsgId,
      sender: "assistant",
      content: "",
      timestamp: new Date().toISOString(),
      isStreaming: true,
    });

    setIsStreaming(true);
    setStage("INITIALIZE");

    try {
      const response = await fetch(`${env.apiUrl}/chat`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Accept: "application/json",
        },
        body: JSON.stringify({
          query: text,
          conversation_id: "conv_" + Date.now(),
        }),
      });

      const body = await response.json();
      if (body.success && body.data) {
        const answerText = body.data.answer || "";
        const citationsList = body.data.citations || [];
        const providerUsed = body.metadata?.provider_used || "GoogleProvider";

        useChatStore.getState().setLastAssistantMessage(answerText, citationsList, providerUsed);
      } else {
        const errMsg = body.errors?.[0] || "Chat request execution failed.";
        useChatStore.getState().setLastAssistantMessage(`*[Error: ${errMsg}]*`);
      }
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : "Chat connection error.";
      useChatStore.getState().setLastAssistantMessage(`*[Error: ${msg}]*`);
    } finally {
      setIsStreaming(false);
      setStage("IDLE");
    }
  };

  const handleStopStream = () => {
    streamingClient.abort();
    setIsStreaming(false);
    setStage("CANCELLED");
  };

  useEffect(() => {
    if (typeof window !== "undefined") {
      const params = new URLSearchParams(window.location.search);
      const prefill = params.get("prefill");
      if (prefill) {
        handleSendMessage(prefill);
        window.history.replaceState({}, document.title, window.location.pathname);
      }
    }
  }, []);

  return (
    <ErrorBoundary fallbackTitle="Chat Module Error">
      <div className="flex flex-col h-[calc(100vh-6rem)] max-w-5xl mx-auto select-none">
        {/* Chat Page Header */}
        <div className="flex items-center justify-between pb-4 mb-4 border-b border-slate-800">
          <div className="flex items-center gap-3">
            <div className="p-2.5 rounded-xl bg-cyan-500/10 border border-cyan-500/30 text-cyan-400">
              <Bot className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-lg font-bold text-slate-100 flex items-center gap-2">
                CartoonMind AI Streaming Assistant
                <Sparkles className="w-4 h-4 text-cyan-400 animate-pulse" />
              </h2>
              <p className="text-xs text-slate-400">
                Queries the LangGraph pipeline with real-time SSE execution events and transcript citations.
              </p>
            </div>
          </div>

          <button
            onClick={clearMessages}
            disabled={isStreaming}
            className="p-2 rounded-xl bg-slate-900 hover:bg-slate-800 border border-slate-800 text-slate-400 hover:text-slate-200 transition-colors text-xs flex items-center gap-1.5"
            title="Clear Chat History"
          >
            <Trash2 className="w-4 h-4" />
            <span className="hidden sm:inline">Clear History</span>
          </button>
        </div>

        {/* Pipeline Execution Stage Progress Bar */}
        <div className="mb-4">
          <PipelineStageIndicator currentStage={currentStage} />
        </div>

        {/* Message Stream Scroll Area */}
        <div className="flex-1 overflow-y-auto space-y-4 pr-2 scrollbar-thin scrollbar-thumb-slate-800">
          {messages.map((msg) => (
            <ChatBubble key={msg.id} message={msg} />
          ))}
          <div ref={messagesEndRef} />
        </div>

        {/* Bottom Fixed Prompt Input */}
        <div className="pt-4 mt-auto">
          <MessageInput
            onSendMessage={handleSendMessage}
            onStopStream={handleStopStream}
            isStreaming={isStreaming}
          />
        </div>
      </div>
    </ErrorBoundary>
  );
}
