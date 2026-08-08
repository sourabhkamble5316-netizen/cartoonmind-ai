"use client";

import Link from "next/link";
import { ErrorBoundary } from "@/components/common/ErrorBoundary";
import {
  Sparkles,
  Bot,
  Search,
  Film,
  DownloadCloud,
  ListOrdered,
  Activity,
  ArrowRight,
  Zap,
} from "lucide-react";

export default function HomePage() {
  return (
    <ErrorBoundary fallbackTitle="Dashboard Home Error">
      <div className="max-w-6xl mx-auto space-y-8 select-none">
        {/* Hero Banner */}
        <div className="relative overflow-hidden p-8 md:p-10 bg-gradient-to-r from-slate-900 via-indigo-950/60 to-slate-900 border border-cyan-500/20 rounded-3xl shadow-2xl backdrop-blur-xl">
          <div className="relative z-10 max-w-2xl space-y-4">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-cyan-500/10 border border-cyan-500/30 text-cyan-400 text-xs font-semibold tracking-wide uppercase">
              <Zap className="w-3.5 h-3.5 fill-current" />
              <span>Production YouTube AI Pipeline</span>
            </div>

            <h1 className="text-3xl md:text-4xl font-extrabold text-white tracking-tight leading-tight">
              CartoonMind AI <br />
              <span className="bg-gradient-to-r from-cyan-400 via-indigo-300 to-purple-400 bg-clip-text text-transparent">
                YouTube Ingestion & Semantic Platform
              </span>
            </h1>

            <p className="text-sm text-slate-300 leading-relaxed font-sans">
              Import YouTube videos, Shorts, playlists, and channels. Extract metadata and captions, generate text-embedding-004 vector embeddings, index into PostgreSQL and ChromaDB, and stream chat answers with real-time pipeline execution stages.
            </p>

            <div className="flex flex-wrap items-center gap-4 pt-2">
              <Link
                href="/chat"
                className="px-5 py-2.5 bg-gradient-to-r from-cyan-500 to-indigo-600 hover:from-cyan-400 hover:to-indigo-500 text-white font-bold text-xs rounded-xl shadow-lg shadow-cyan-500/20 transition-all active:scale-95 flex items-center gap-2"
              >
                <Bot className="w-4 h-4" />
                <span>Launch AI Assistant</span>
                <ArrowRight className="w-4 h-4" />
              </Link>

              <Link
                href="/ingest"
                className="px-5 py-2.5 bg-slate-900 hover:bg-slate-800 text-slate-200 border border-slate-800 font-bold text-xs rounded-xl transition-all active:scale-95 flex items-center gap-2"
              >
                <DownloadCloud className="w-4 h-4 text-cyan-400" />
                <span>Submit YouTube Target</span>
              </Link>
            </div>
          </div>

          <div className="absolute top-1/2 right-10 -translate-y-1/2 opacity-10 pointer-events-none hidden lg:block">
            <Sparkles className="w-72 h-72 text-cyan-400" />
          </div>
        </div>

        {/* Feature Cards Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          <Link
            href="/chat"
            className="p-6 bg-slate-900/80 border border-slate-800 hover:border-cyan-500/40 rounded-2xl shadow-lg transition-all group hover:shadow-cyan-500/5 space-y-3"
          >
            <div className="w-10 h-10 rounded-xl bg-cyan-500/10 border border-cyan-500/30 text-cyan-400 flex items-center justify-center group-hover:scale-110 transition-transform">
              <Bot className="w-5 h-5" />
            </div>
            <h3 className="font-bold text-slate-100 text-base group-hover:text-cyan-400 transition-colors">
              Streaming AI Assistant
            </h3>
            <p className="text-xs text-slate-400 leading-relaxed">
              Real-time SSE event streaming with live LangGraph execution stage tracking from Moderation to Synthesis.
            </p>
          </Link>

          <Link
            href="/search"
            className="p-6 bg-slate-900/80 border border-slate-800 hover:border-cyan-500/40 rounded-2xl shadow-lg transition-all group hover:shadow-cyan-500/5 space-y-3"
          >
            <div className="w-10 h-10 rounded-xl bg-indigo-500/10 border border-indigo-500/30 text-indigo-400 flex items-center justify-center group-hover:scale-110 transition-transform">
              <Search className="w-5 h-5" />
            </div>
            <h3 className="font-bold text-slate-100 text-base group-hover:text-indigo-400 transition-colors">
              Semantic Vector Search
            </h3>
            <p className="text-xs text-slate-400 leading-relaxed">
              Query video transcripts with high-precision text-embedding-004 cosine similarity ranking and score badges.
            </p>
          </Link>

          <Link
            href="/videos"
            className="p-6 bg-slate-900/80 border border-slate-800 hover:border-cyan-500/40 rounded-2xl shadow-lg transition-all group hover:shadow-cyan-500/5 space-y-3"
          >
            <div className="w-10 h-10 rounded-xl bg-purple-500/10 border border-purple-500/30 text-purple-400 flex items-center justify-center group-hover:scale-110 transition-transform">
              <Film className="w-5 h-5" />
            </div>
            <h3 className="font-bold text-slate-100 text-base group-hover:text-purple-400 transition-colors">
              Transcript Timelines
            </h3>
            <p className="text-xs text-slate-400 leading-relaxed">
              Browse video catalog with click-to-seek timestamp navigation and parent-child expanded segment context windows.
            </p>
          </Link>

          <Link
            href="/ingest"
            className="p-6 bg-slate-900/80 border border-slate-800 hover:border-cyan-500/40 rounded-2xl shadow-lg transition-all group hover:shadow-cyan-500/5 space-y-3"
          >
            <div className="w-10 h-10 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 flex items-center justify-center group-hover:scale-110 transition-transform">
              <DownloadCloud className="w-5 h-5" />
            </div>
            <h3 className="font-bold text-slate-100 text-base group-hover:text-emerald-400 transition-colors">
              Ingestion Pipeline
            </h3>
            <p className="text-xs text-slate-400 leading-relaxed">
              Submit single videos, playlists, Shorts, or channels with stage recovery and live percentage progress.
            </p>
          </Link>

          <Link
            href="/jobs"
            className="p-6 bg-slate-900/80 border border-slate-800 hover:border-cyan-500/40 rounded-2xl shadow-lg transition-all group hover:shadow-cyan-500/5 space-y-3"
          >
            <div className="w-10 h-10 rounded-xl bg-amber-500/10 border border-amber-500/30 text-amber-400 flex items-center justify-center group-hover:scale-110 transition-transform">
              <ListOrdered className="w-5 h-5" />
            </div>
            <h3 className="font-bold text-slate-100 text-base group-hover:text-amber-400 transition-colors">
              Jobs & DLQ Monitor
            </h3>
            <p className="text-xs text-slate-400 leading-relaxed">
              Monitor active background jobs, job cancellation controls, and Dead-Letter Queue (DLQ) persistent error logs.
            </p>
          </Link>

          <Link
            href="/admin"
            className="p-6 bg-slate-900/80 border border-slate-800 hover:border-cyan-500/40 rounded-2xl shadow-lg transition-all group hover:shadow-cyan-500/5 space-y-3"
          >
            <div className="w-10 h-10 rounded-xl bg-red-500/10 border border-red-500/30 text-red-400 flex items-center justify-center group-hover:scale-110 transition-transform">
              <Activity className="w-5 h-5" />
            </div>
            <h3 className="font-bold text-slate-100 text-base group-hover:text-red-400 transition-colors">
              Admin & Health Probes
            </h3>
            <p className="text-xs text-slate-400 leading-relaxed">
              Inspect status probes for Gemini 2.0 Flash, PostgreSQL, Redis, and ChromaDB active collection version switching.
            </p>
          </Link>
        </div>
      </div>
    </ErrorBoundary>
  );
}
