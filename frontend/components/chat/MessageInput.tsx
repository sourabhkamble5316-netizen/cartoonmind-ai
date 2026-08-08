"use client";

import { useState, FormEvent, KeyboardEvent } from "react";
import { Send, Square } from "lucide-react";

interface Props {
  onSendMessage: (message: string) => void;
  onStopStream: () => void;
  isStreaming: boolean;
  disabled?: boolean;
}

export function MessageInput({
  onSendMessage,
  onStopStream,
  isStreaming,
  disabled,
}: Props) {
  const [text, setText] = useState("");

  const handleSubmit = (e?: FormEvent) => {
    if (e) e.preventDefault();
    if (!text.trim() || isStreaming || disabled) return;

    onSendMessage(text.trim());
    setText("");
  };

  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  return (
    <form onSubmit={handleSubmit} className="relative w-full max-w-4xl mx-auto">
      <div className="relative flex items-end bg-slate-900/90 border border-slate-700/80 focus-within:border-cyan-500/80 rounded-2xl p-3 shadow-xl backdrop-blur-xl transition-all">
        <textarea
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={handleKeyDown}
          disabled={disabled || isStreaming}
          placeholder="Ask any question about ingested cartoon video transcripts..."
          rows={2}
          className="w-full bg-transparent text-slate-100 placeholder-slate-500 text-sm focus:outline-none resize-none px-2"
        />

        <div className="flex items-center gap-2 shrink-0 ml-2">
          {isStreaming ? (
            <button
              type="button"
              onClick={onStopStream}
              className="p-2.5 bg-amber-600 hover:bg-amber-500 text-slate-950 font-bold rounded-xl transition-all shadow-md active:scale-95 flex items-center justify-center"
              title="Stop Streaming Generation"
            >
              <Square className="w-4 h-4 fill-current" />
            </button>
          ) : (
            <button
              type="submit"
              disabled={!text.trim() || disabled}
              className="p-2.5 bg-gradient-to-tr from-cyan-500 to-indigo-600 hover:from-cyan-400 hover:to-indigo-500 disabled:opacity-40 text-white rounded-xl transition-all shadow-md active:scale-95 flex items-center justify-center"
              title="Send Message"
            >
              <Send className="w-4 h-4" />
            </button>
          )}
        </div>
      </div>
    </form>
  );
}
