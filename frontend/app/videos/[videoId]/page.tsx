"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import {
  fetchVideoById,
  fetchVideoRecommendations,
  fetchVideoTranscript,
  VideoDetail,
  VideoRecommendation,
} from "@/lib/api/videos";
import { Transcript } from "@/lib/types/api";
import { ErrorBoundary } from "@/components/common/ErrorBoundary";
import {
  Sparkles,
  Eye,
  Clock,
  Tag,
  Users,
  Film,
  MapPin,
  ChevronLeft,
  ExternalLink,
  Loader2,
  Lightbulb,
  ListVideo,
  CheckCircle2,
  Star,
  Bot,
} from "lucide-react";

function formatViews(n: number): string {
  if (n >= 1_000_000) return `${(n / 1_000_000).toFixed(1)}M`;
  if (n >= 1_000) return `${(n / 1_000).toFixed(0)}K`;
  return n.toString();
}

function formatDuration(secs: number): string {
  const h = Math.floor(secs / 3600);
  const m = Math.floor((secs % 3600) / 60);
  const s = secs % 60;
  if (h > 0) return `${h}:${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
  return `${m}:${String(s).padStart(2, "0")}`;
}

function formatTimestamp(secs: number): string {
  const m = Math.floor(secs / 60);
  const s = Math.floor(secs % 60);
  return `${m}:${String(s).padStart(2, "0")}`;
}

function formatDate(iso: string): string {
  try {
    return new Date(iso).toLocaleDateString("en-US", { year: "numeric", month: "short", day: "numeric" });
  } catch {
    return iso;
  }
}

export default function VideoDetailPage() {
  const params = useParams();
  const router = useRouter();
  const videoId = params?.videoId as string;

  const [video, setVideo] = useState<VideoDetail | null>(null);
  const [recommendations, setRecommendations] = useState<VideoRecommendation[]>([]);
  const [transcript, setTranscript] = useState<Transcript | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<"intelligence" | "transcript" | "recommendations">("intelligence");
  const [transcriptLoading, setTranscriptLoading] = useState(false);

  useEffect(() => {
    if (!videoId) return;
    setLoading(true);
    Promise.all([
      fetchVideoById(videoId),
      fetchVideoRecommendations(videoId),
    ])
      .then(([vid, recs]) => {
        setVideo(vid);
        setRecommendations(recs);
      })
      .catch((err) => setError(err.message || "Failed to load video."))
      .finally(() => setLoading(false));
  }, [videoId]);

  const handleLoadTranscript = async () => {
    if (transcript || transcriptLoading) return;
    setTranscriptLoading(true);
    try {
      const t = await fetchVideoTranscript(videoId);
      setTranscript(t);
    } catch {
      /* ignore — transcript may not be indexed yet */
    } finally {
      setTranscriptLoading(false);
    }
  };

  useEffect(() => {
    if (activeTab === "transcript") handleLoadTranscript();
  }, [activeTab]);

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20">
        <Loader2 className="w-8 h-8 animate-spin text-cyan-400" />
      </div>
    );
  }

  if (error || !video) {
    return (
      <div className="max-w-3xl mx-auto py-10">
        <div className="p-6 bg-red-950/40 border border-red-500/30 rounded-2xl text-red-300 text-sm">
          {error || "Video not found."}
        </div>
        <button
          onClick={() => router.back()}
          className="mt-4 flex items-center gap-2 text-slate-400 hover:text-slate-200 text-sm"
        >
          <ChevronLeft className="w-4 h-4" /> Go back
        </button>
      </div>
    );
  }

  const enrichment = video.ai_enrichment;
  const youtubeUrl = `https://www.youtube.com/watch?v=${video.id}`;

  return (
    <ErrorBoundary fallbackTitle="Video Intelligence Error">
      <div className="max-w-5xl mx-auto space-y-6">
        {/* Back navigation */}
        <button
          onClick={() => router.back()}
          className="flex items-center gap-1.5 text-slate-400 hover:text-slate-200 text-sm transition-colors"
        >
          <ChevronLeft className="w-4 h-4" />
          Back to Discovery
        </button>

        {/* Hero Card */}
        <div className="relative overflow-hidden rounded-3xl border border-slate-800 bg-slate-900/80 shadow-2xl">
          {/* Thumbnail Banner */}
          <div className="relative h-56 md:h-72 overflow-hidden">
            <img
              src={video.thumbnail_url}
              alt={video.title}
              className="w-full h-full object-cover opacity-60"
            />
            <div className="absolute inset-0 bg-gradient-to-t from-slate-900 via-slate-900/50 to-transparent" />

            {/* Badges */}
            <div className="absolute top-4 right-4 flex items-center gap-2">
              {video.already_ingested && (
                <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full bg-emerald-500/20 border border-emerald-500/40 text-emerald-400 text-[11px] font-bold">
                  <CheckCircle2 className="w-3 h-3" />
                  Indexed
                </span>
              )}
              <a
                href={youtubeUrl}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full bg-red-500/20 border border-red-500/40 text-red-400 text-[11px] font-bold hover:bg-red-500/30 transition-all"
              >
                <ExternalLink className="w-3 h-3" />
                YouTube
              </a>
            </div>
          </div>

          {/* Title & Meta */}
          <div className="p-6 space-y-3 -mt-2">
            <h1 className="text-xl md:text-2xl font-extrabold text-white leading-tight">
              {video.title}
            </h1>

            <div className="flex flex-wrap items-center gap-4 text-xs text-slate-400 font-mono">
              {video.view_count > 0 && (
                <span className="flex items-center gap-1">
                  <Eye className="w-3.5 h-3.5 text-cyan-400" />
                  {formatViews(video.view_count)} views
                </span>
              )}
              {video.duration_seconds > 0 && (
                <span className="flex items-center gap-1">
                  <Clock className="w-3.5 h-3.5 text-indigo-400" />
                  {formatDuration(video.duration_seconds)}
                </span>
              )}
              {video.published_at && (
                <span className="flex items-center gap-1">
                  <Film className="w-3.5 h-3.5 text-purple-400" />
                  {formatDate(video.published_at)}
                </span>
              )}
            </div>

            {/* AI Enrichment summary inline */}
            {enrichment?.summary && (
              <div className="p-4 bg-cyan-500/5 border border-cyan-500/20 rounded-2xl">
                <div className="flex items-center gap-2 text-cyan-400 text-xs font-bold mb-2">
                  <Sparkles className="w-3.5 h-3.5" />
                  AI Summary
                </div>
                <p className="text-slate-300 text-sm leading-relaxed">{enrichment.summary}</p>
              </div>
            )}

            {/* AI Actions Row */}
            <div className="flex flex-wrap gap-3 pt-3.5 border-t border-slate-800/85">
              <Link
                href={`/chat?prefill=${encodeURIComponent('In the video "' + video.title + '", tell me about ')}`}
                className="px-4.5 py-2.5 bg-gradient-to-tr from-cyan-500 to-indigo-600 hover:from-cyan-400 hover:to-indigo-500 text-white font-bold text-xs rounded-xl flex items-center gap-1.5 shadow-md active:scale-95 transition-all"
              >
                <Bot className="w-3.5 h-3.5" />
                <span>Ask AI About Video</span>
              </Link>
            </div>
          </div>
        </div>

        {/* Tab Nav */}
        <div className="flex bg-slate-900 border border-slate-800 p-1 rounded-2xl gap-1">
          {(["intelligence", "transcript", "recommendations"] as const).map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`flex-1 py-2 text-xs font-semibold rounded-xl capitalize transition-all ${
                activeTab === tab
                  ? "bg-cyan-500/20 text-cyan-400 border border-cyan-500/30"
                  : "text-slate-400 hover:text-slate-200"
              }`}
            >
              {tab === "intelligence" && "🧠 AI Intelligence"}
              {tab === "transcript" && "📄 Transcript"}
              {tab === "recommendations" && "🎬 Recommendations"}
            </button>
          ))}
        </div>

        {/* Tab: AI Intelligence */}
        {activeTab === "intelligence" && (
          <div className="space-y-5">
            {!enrichment && (
              <div className="p-6 bg-amber-950/30 border border-amber-500/20 rounded-2xl text-amber-300 text-sm text-center">
                <Lightbulb className="w-8 h-8 mx-auto mb-2 opacity-60" />
                No AI enrichment data yet. Ingest this video to generate intelligence.
              </div>
            )}

            {/* Keywords & Topics */}
            {enrichment && (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {/* Topics */}
                {enrichment.topics && enrichment.topics.length > 0 && (
                  <div className="p-5 bg-slate-900/80 border border-slate-800 rounded-2xl space-y-3">
                    <div className="flex items-center gap-2 text-indigo-400 text-xs font-bold">
                      <Tag className="w-4 h-4" />
                      Topics
                    </div>
                    <div className="flex flex-wrap gap-2">
                      {enrichment.topics.map((t) => (
                        <span
                          key={t}
                          className="px-2.5 py-1 bg-indigo-500/10 border border-indigo-500/20 text-indigo-300 text-[11px] font-medium rounded-full"
                        >
                          {t}
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                {/* Keywords */}
                {enrichment.keywords && enrichment.keywords.length > 0 && (
                  <div className="p-5 bg-slate-900/80 border border-slate-800 rounded-2xl space-y-3">
                    <div className="flex items-center gap-2 text-cyan-400 text-xs font-bold">
                      <Sparkles className="w-4 h-4" />
                      Keywords
                    </div>
                    <div className="flex flex-wrap gap-2">
                      {enrichment.keywords.map((k) => (
                        <span
                          key={k}
                          className="px-2.5 py-1 bg-cyan-500/10 border border-cyan-500/20 text-cyan-300 text-[11px] font-medium rounded-full"
                        >
                          {k}
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                {/* Characters */}
                {enrichment.characters && enrichment.characters.length > 0 && (
                  <div className="p-5 bg-slate-900/80 border border-slate-800 rounded-2xl space-y-3">
                    <div className="flex items-center gap-2 text-purple-400 text-xs font-bold">
                      <Users className="w-4 h-4" />
                      Characters
                    </div>
                    <div className="flex flex-wrap gap-2">
                      {enrichment.characters.map((c) => (
                        <span
                          key={c}
                          className="px-2.5 py-1 bg-purple-500/10 border border-purple-500/20 text-purple-300 text-[11px] font-medium rounded-full"
                        >
                          {c}
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                {/* Entities */}
                {enrichment.entities && enrichment.entities.length > 0 && (
                  <div className="p-5 bg-slate-900/80 border border-slate-800 rounded-2xl space-y-3">
                    <div className="flex items-center gap-2 text-amber-400 text-xs font-bold">
                      <MapPin className="w-4 h-4" />
                      Entities
                    </div>
                    <div className="flex flex-wrap gap-2">
                      {enrichment.entities.map((e) => (
                        <span
                          key={e}
                          className="px-2.5 py-1 bg-amber-500/10 border border-amber-500/20 text-amber-300 text-[11px] font-medium rounded-full"
                        >
                          {e}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}

            {/* Scene Timeline */}
            {enrichment?.scene_timeline && enrichment.scene_timeline.length > 0 && (
              <div className="p-5 bg-slate-900/80 border border-slate-800 rounded-2xl space-y-4">
                <div className="flex items-center gap-2 text-emerald-400 text-xs font-bold">
                  <ListVideo className="w-4 h-4" />
                  Scene Timeline
                </div>
                <div className="space-y-2">
                  {enrichment.scene_timeline.map((scene, i) => (
                    <div key={i} className="flex items-center gap-3">
                      <a
                        href={`${youtubeUrl}&t=${Math.floor(scene.timestamp)}`}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="shrink-0 px-2.5 py-1 bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 text-[11px] font-mono rounded-lg hover:bg-emerald-500/20 transition-all"
                      >
                        {formatTimestamp(scene.timestamp)}
                      </a>
                      <span className="text-slate-300 text-xs">{scene.label}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Enrichment provenance */}
            {enrichment?.enrichment_model && (
              <div className="flex items-center gap-3 text-[10px] text-slate-600 font-mono px-1">
                <span>Model: {enrichment.enrichment_model}</span>
                <span>·</span>
                <span>Version: {enrichment.metadata_version}</span>
                {enrichment.generated_at && (
                  <>
                    <span>·</span>
                    <span>Generated: {formatDate(enrichment.generated_at)}</span>
                  </>
                )}
              </div>
            )}
          </div>
        )}

        {/* Tab: Transcript */}
        {activeTab === "transcript" && (
          <div className="space-y-3">
            {transcriptLoading && (
              <div className="flex items-center justify-center py-10">
                <Loader2 className="w-6 h-6 animate-spin text-cyan-400" />
              </div>
            )}

            {!transcriptLoading && !transcript && (
              <div className="p-6 bg-slate-900/40 border border-slate-800 rounded-2xl text-slate-400 text-sm text-center">
                No transcript indexed for this video yet.
              </div>
            )}

            {transcript && (
              <div className="space-y-2 max-h-[60vh] overflow-y-auto pr-1 scrollbar-thin">
                <div className="text-xs text-slate-500 font-mono px-1 pb-2">
                  {transcript.chunks.length} transcript chunks indexed
                </div>
                {transcript.chunks.map((chunk) => (
                  <div
                    key={chunk.id}
                    className="p-4 bg-slate-900/60 border border-slate-800 hover:border-slate-700 rounded-xl transition-all group"
                  >
                    <div className="flex items-center gap-2 mb-1.5">
                      <a
                        href={`${youtubeUrl}&t=${Math.floor(chunk.timestamps.start_seconds)}`}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-[10px] font-mono text-cyan-400 hover:text-cyan-300 bg-cyan-500/10 px-2 py-0.5 rounded transition-all"
                      >
                        {formatTimestamp(chunk.timestamps.start_seconds)}
                        {" — "}
                        {formatTimestamp(chunk.timestamps.end_seconds)}
                      </a>
                    </div>
                    <p className="text-slate-300 text-xs leading-relaxed">{chunk.text}</p>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Tab: Recommendations */}
        {activeTab === "recommendations" && (
          <div className="space-y-3">
            {recommendations.length === 0 && (
              <div className="p-6 bg-slate-900/40 border border-slate-800 rounded-2xl text-slate-400 text-sm text-center">
                <Star className="w-8 h-8 mx-auto mb-2 opacity-40" />
                No recommendations yet. Ingest more videos to get similar content.
              </div>
            )}

            {recommendations.map((rec) => (
              <Link
                key={rec.target_video_id}
                href={`/videos/${rec.target_video_id}`}
                className="flex items-center gap-4 p-4 bg-slate-900/80 border border-slate-800 hover:border-cyan-500/30 rounded-2xl transition-all group"
              >
                <img
                  src={rec.thumbnail_url}
                  alt={rec.title}
                  className="w-20 h-14 object-cover rounded-xl border border-slate-800 shrink-0"
                />
                <div className="flex-1 min-w-0 space-y-1">
                  <p className="text-sm font-bold text-slate-100 group-hover:text-cyan-400 transition-colors line-clamp-1">
                    {rec.title}
                  </p>
                  <p className="text-[11px] text-slate-500 line-clamp-2">{rec.reasoning}</p>
                </div>
                <div className="shrink-0 text-right space-y-1">
                  <div className="text-xs font-bold text-cyan-400 font-mono">
                    {(rec.score * 100).toFixed(0)}%
                  </div>
                  <div className="text-[10px] text-slate-600">match</div>
                </div>
              </Link>
            ))}
          </div>
        )}
      </div>
    </ErrorBoundary>
  );
}
