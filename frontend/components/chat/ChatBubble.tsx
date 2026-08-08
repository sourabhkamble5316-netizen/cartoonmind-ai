"use client";

import { useState } from "react";
import { ChatMessage } from "@/lib/types/api";
import { CitationCard } from "./CitationCard";
import { Bot, User, Copy, Check, Sparkles } from "lucide-react";
import { cn } from "@/lib/utils";

interface Props {
  message: ChatMessage;
}

export function ChatBubble({ message }: Props) {
  const isUser = message.sender === "user";
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    navigator.clipboard.writeText(message.content);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div
      className={cn(
        "flex gap-4 p-4 rounded-2xl transition-all max-w-4xl w-full",
        isUser
          ? "ml-auto bg-slate-800/80 border border-slate-700/80 text-slate-100"
          : "mr-auto bg-slate-900/60 border border-slate-800/80 text-slate-200 backdrop-blur-sm"
      )}
    >
      {/* Avatar */}
      <div
        className={cn(
          "w-8 h-8 rounded-xl flex items-center justify-center shrink-0 shadow-md",
          isUser
            ? "bg-slate-700 text-slate-200"
            : "bg-gradient-to-tr from-cyan-500 to-indigo-600 text-white"
        )}
      >
        {isUser ? <User className="w-4 h-4" /> : <Bot className="w-4 h-4" />}
      </div>

      {/* Message Payload */}
      <div className="flex-1 min-w-0 space-y-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span className="text-xs font-semibold text-slate-400">
              {isUser ? "You" : "CartoonMind Assistant"}
            </span>
            {!isUser && message.providerUsed && (
              <span className="text-[10px] px-2 py-0.5 rounded-full bg-slate-800 text-cyan-400 border border-slate-700 font-mono">
                {message.providerUsed}
              </span>
            )}
          </div>

          {!isUser && (
            <button
              onClick={handleCopy}
              className="p-1 rounded-md hover:bg-slate-800 text-slate-400 hover:text-slate-200 transition-colors text-xs flex items-center gap-1"
            >
              {copied ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
            </button>
          )}
        </div>

        {/* Content Body */}
        <div className="text-sm leading-relaxed whitespace-pre-wrap font-sans text-slate-200">
          {message.content}
          {message.isStreaming && (
            <span className="inline-block w-2 h-4 ml-1 bg-cyan-400 animate-pulse rounded-sm align-middle" />
          )}
        </div>

        {/* Citations Preview */}
        {message.citations && message.citations.length > 0 && (
          <div className="pt-2 border-t border-slate-800/80 space-y-2">
            <div className="flex items-center gap-1.5 text-xs font-semibold text-cyan-400">
              <Sparkles className="w-3.5 h-3.5" />
              <span>Transcript Citations ({message.citations.length})</span>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
              {message.citations.map((c, i) => (
                <CitationCard key={i} citation={c} />
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
