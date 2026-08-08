"use client";

import { useEffect } from "react";
import Link from "next/link";
import { useVideoStore } from "@/lib/store/videoStore";
import { fetchVideos } from "@/lib/api/videos";
import { formatDuration } from "@/lib/utils";
import { ErrorBoundary } from "@/components/common/ErrorBoundary";
import { Film, Eye, Loader2, Sparkles } from "lucide-react";

export default function VideosPage() {
  const { videos, isLoading, setVideos, setIsLoading } = useVideoStore();

  useEffect(() => {
    setIsLoading(true);
    fetchVideos(1, 20)
      .then((data) => setVideos(data.items))
      .catch((err) => console.error("Error fetching videos:", err))
      .finally(() => setIsLoading(false));
  }, [setVideos, setIsLoading]);

  return (
    <ErrorBoundary fallbackTitle="Video Catalog Error">
      <div className="max-w-6xl mx-auto space-y-6 select-none">
        {/* Page Header */}
        <div className="flex items-center justify-between pb-4 border-b border-slate-800">
          <div>
            <h2 className="text-xl font-extrabold text-slate-100 flex items-center gap-2">
              <Film className="w-5 h-5 text-cyan-400" />
              Ingested Video Catalog
            </h2>
            <p className="text-xs text-slate-400 mt-1">
              Browse all YouTube videos ingested and stored in the PostgreSQL database.
            </p>
          </div>
        </div>

        {/* Loading Spinner */}
        {isLoading && (
          <div className="flex items-center justify-center py-16">
            <Loader2 className="w-8 h-8 text-cyan-400 animate-spin" />
          </div>
        )}

        {/* Video Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {videos.map((video) => (
            <Link
              key={video.id}
              href={`/videos/${video.id}`}
              className="bg-slate-900/80 border border-slate-800 hover:border-cyan-500/50 rounded-2xl overflow-hidden shadow-lg hover:shadow-cyan-500/10 transition-all group flex flex-col"
            >
              {/* Thumbnail Header */}
              <div className="relative h-44 bg-slate-950 overflow-hidden">
                {video.thumbnail_url ? (
                  // eslint-disable-next-line @next/next/no-img-element
                  <img
                    src={video.thumbnail_url}
                    alt={video.title}
                    className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
                  />
                ) : (
                  <div className="w-full h-full flex items-center justify-center text-slate-700">
                    <Film className="w-12 h-12" />
                  </div>
                )}
                <span className="absolute bottom-2 right-2 px-2 py-0.5 rounded bg-slate-950/80 text-white text-[10px] font-mono font-semibold backdrop-blur-md">
                  {formatDuration(video.duration_seconds)}
                </span>
              </div>

              {/* Body Info */}
              <div className="p-4 flex-1 flex flex-col justify-between space-y-3">
                <div>
                  <h3 className="font-bold text-slate-100 text-sm line-clamp-2 group-hover:text-cyan-400 transition-colors">
                    {video.title}
                  </h3>
                  <p className="text-xs text-slate-400 line-clamp-2 mt-1 font-sans">
                    {video.description?.startsWith("[AI_ENRICHMENT]:")
                      ? (video.description.split("\n\n").slice(1).join("\n\n") || "AI enriched video indexed and searchable.")
                      : (video.description || "No description available.")}
                  </p>
                </div>

                <div className="flex items-center justify-between pt-2 border-t border-slate-800/80 text-[11px] text-slate-500 font-mono">
                  <span className="flex items-center gap-1">
                    <Eye className="w-3 h-3 text-slate-400" />
                    {video.view_count?.toLocaleString() || 0}
                  </span>
                  <span className="flex items-center gap-1 text-cyan-400 font-semibold group-hover:underline">
                    <Sparkles className="w-3 h-3" />
                    View Intelligence
                  </span>
                </div>
              </div>
            </Link>
          ))}
        </div>
      </div>
    </ErrorBoundary>
  );
}
