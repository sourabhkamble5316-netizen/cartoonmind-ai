"use client";

import { env } from "@/lib/config/env";
import { ThemeToggle } from "@/components/layout/ThemeToggle";
import { ErrorBoundary } from "@/components/common/ErrorBoundary";
import { Settings, Sliders, Globe } from "lucide-react";

export default function SettingsPage() {
  return (
    <ErrorBoundary fallbackTitle="Settings Error">
      <div className="max-w-4xl mx-auto space-y-6 select-none">
        {/* Page Header */}
        <div className="flex items-center justify-between pb-4 border-b border-slate-800">
          <div>
            <h2 className="text-xl font-extrabold text-slate-100 flex items-center gap-2">
              <Settings className="w-5 h-5 text-cyan-400" />
              Platform Settings & Preferences
            </h2>
            <p className="text-xs text-slate-400 mt-1">
              Configure app environment options, theme preferences, and feature flags.
            </p>
          </div>
        </div>

        {/* Settings Card */}
        <div className="p-6 bg-slate-900/90 border border-slate-800 rounded-2xl space-y-6 shadow-xl backdrop-blur-xl">
          {/* Appearance Section */}
          <div className="flex items-center justify-between pb-4 border-b border-slate-800">
            <div>
              <h3 className="text-sm font-bold text-slate-200">Theme Appearance</h3>
              <p className="text-xs text-slate-400">Switch between dark and light high-contrast UI modes.</p>
            </div>
            <ThemeToggle />
          </div>

          {/* API Configuration */}
          <div className="space-y-3 pb-4 border-b border-slate-800">
            <h3 className="text-sm font-bold text-slate-200 flex items-center gap-2">
              <Globe className="w-4 h-4 text-cyan-400" />
              API Endpoints Configuration
            </h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs font-mono">
              <div className="p-3 bg-slate-950 rounded-xl border border-slate-800">
                <span className="text-slate-500 block mb-1">REST API Base URL</span>
                <span className="text-cyan-300">{env.apiUrl}</span>
              </div>
              <div className="p-3 bg-slate-950 rounded-xl border border-slate-800">
                <span className="text-slate-500 block mb-1">SSE Chat Stream URL</span>
                <span className="text-indigo-300">{env.sseUrl}</span>
              </div>
            </div>
          </div>

          {/* Feature Flags Overview */}
          <div className="space-y-3">
            <h3 className="text-sm font-bold text-slate-200 flex items-center gap-2">
              <Sliders className="w-4 h-4 text-cyan-400" />
              Production Feature Flags Status
            </h3>

            <div className="grid grid-cols-2 md:grid-cols-3 gap-3 text-xs font-mono">
              {Object.entries(env.featureFlags).map(([flag, enabled]) => (
                <div key={flag} className="p-2.5 bg-slate-950 rounded-xl border border-slate-800 flex items-center justify-between">
                  <span className="text-slate-400">{flag}</span>
                  <span className={enabled ? "text-emerald-400 font-bold" : "text-slate-600"}>
                    {enabled ? "ON" : "OFF"}
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </ErrorBoundary>
  );
}
