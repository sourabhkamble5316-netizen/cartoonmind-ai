"use client";

import { useState, useEffect } from "react";
import { CheckCircle2, AlertCircle, X } from "lucide-react";

export interface ToastMessage {
  id: string;
  type: "success" | "error" | "info";
  message: string;
}

let toastListener: ((toast: ToastMessage) => void) | null = null;

export function showToast(message: string, type: "success" | "error" | "info" = "info") {
  if (toastListener) {
    toastListener({ id: Math.random().toString(), type, message });
  }
}

export function NotificationToast() {
  const [toasts, setToasts] = useState<ToastMessage[]>([]);

  useEffect(() => {
    toastListener = (toast) => {
      setToasts((prev) => [...prev, toast]);
      setTimeout(() => {
        setToasts((prev) => prev.filter((t) => t.id !== toast.id));
      }, 4000);
    };

    return () => {
      toastListener = null;
    };
  }, []);

  if (toasts.length === 0) return null;

  return (
    <div className="fixed bottom-5 right-5 z-50 flex flex-col gap-2 max-w-sm w-full select-none">
      {toasts.map((t) => (
        <div
          key={t.id}
          className={`flex items-center justify-between p-3.5 rounded-xl border shadow-xl backdrop-blur-xl text-sm font-medium transition-all animate-in slide-in-from-bottom-5 ${
            t.type === "success"
              ? "bg-emerald-950/80 border-emerald-500/40 text-emerald-200"
              : t.type === "error"
              ? "bg-red-950/80 border-red-500/40 text-red-200"
              : "bg-slate-900/80 border-slate-700 text-slate-200"
          }`}
        >
          <div className="flex items-center gap-2.5">
            {t.type === "success" ? (
              <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0" />
            ) : (
              <AlertCircle className="w-4 h-4 text-red-400 shrink-0" />
            )}
            <span>{t.message}</span>
          </div>
          <button
            onClick={() => setToasts((prev) => prev.filter((x) => x.id !== t.id))}
            className="p-1 hover:bg-white/10 rounded-md transition-colors"
          >
            <X className="w-3.5 h-3.5 opacity-60" />
          </button>
        </div>
      ))}
    </div>
  );
}
