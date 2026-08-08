"use client";

import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { useSearchStore } from "@/lib/store/searchStore";
import { executeSearch, searchYouTubeCartoons, YouTubeVideoItem } from "@/lib/api/search";
import { submitIngestionJob } from "@/lib/api/ingest";
import { showToast } from "@/components/layout/NotificationToast";
import { useJobStore } from "@/lib/store/jobStore";
import { VideoCard } from "@/components/search/VideoCard";
import { ErrorBoundary } from "@/components/common/ErrorBoundary";
import {
  Search,
  Sparkles,
  Loader2,
  Filter,
  Video,
  DownloadCloud,
  Eye,
  Clock,
  CheckCircle2,
  ExternalLink,
  Cpu,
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

const YOUTUBE_EXAMPLES = [
  "Top 10 trending cartoon videos",
  "Popular Tom and Jerry episodes",
  "Top 15 cartoon videos over 1 million views",
  "Best classic Looney Tunes cartoons",
  "SpongeBob cartoons most viewed",
];

export default function SearchPage() {
  const router = useRouter();
  const {
    query,
    candidates,
    totalResults,
    processingTimeSeconds,
    isLoading,
    error,
    setQuery,
    setSearchResults,
    setIsLoading,
    setError,
  } = useSearchStore();

  const [searchMode, setSearchMode] = useState<"youtube" | "transcripts">("youtube");
  const [youtubeResults, setYoutubeResults] = useState<YouTubeVideoItem[]>([]);
  const [parsedQuery, setParsedQuery] = useState<any>(null);
  const [namespace, setNamespace] = useState("dev");
  const [collectionVersion, setCollectionVersion] = useState("v1");
  const [ingestingId, setIngestingId] = useState<string | null>(null);

  const handleSearch = async (e?: FormEvent) => {
    if (e) e.preventDefault();
    if (!query.trim() || isLoading) return;

    setIsLoading(true);
    setError(null);
    setParsedQuery(null);
    try {
      if (searchMode === "youtube") {
        const res = await searchYouTubeCartoons(query);
        setYoutubeResults(res.items);
        setParsedQuery(res.parsedQuery);
      } else {
        const data = await executeSearch(query, namespace, collectionVersion);
        setSearchResults({
          candidates: data.candidates,
          totalResults: data.total_results,
          processingTimeSeconds: data.processing_time_seconds,
        });
      }
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : "Search failed.";
      setError(msg);
    } finally {
      setIsLoading(false);
    }
  };

  const handleExampleClick = (example: string) => {
    setQuery(example);
  };

  const handleIngestVideo = async (video: YouTubeVideoItem) => {
    setIngestingId(video.video_id);
    try {
      const result = await submitIngestionJob({
        youtube_url: video.url || `https://www.youtube.com/watch?v=${video.video_id}`,
        namespace,
        collection_version: collectionVersion,
      });

      if (result.state === "ALREADY_INDEXED") {
        showToast(`Video '${video.title}' is already indexed!`, "info");
      } else {
        useJobStore.getState().mapJobToVideo(result.job_id, video.video_id);
        useJobStore.getState().setActiveJobId(result.job_id);
        showToast(`Ingestion job '${result.job_id}' launched!`, "success");
        router.push("/ingest");
      }
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : "Ingestion trigger failed.";
      showToast(msg, "error");
    } finally {
      setIngestingId(null);
    }
  };

  return (
    <ErrorBoundary fallbackTitle="Search Engine Error">
      <div className="max-w-5xl mx-auto space-y-6 select-none">
        {/* Page Header */}
        <div className="flex items-center justify-between pb-4 border-b border-slate-800">
          <div>
            <h2 className="text-xl font-extrabold text-slate-100 flex items-center gap-2">
              <Search className="w-5 h-5 text-cyan-400" />
              CartoonMind Discovery
            </h2>
            <p className="text-xs text-slate-400 mt-1">
              Discover cartoons with natural language, or search vector index transcripts.
            </p>
          </div>

          {/* Mode Switcher */}
          <div className="flex bg-slate-900 border border-slate-800 p-1 rounded-xl">
            <button
              onClick={() => setSearchMode("youtube")}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold flex items-center gap-1.5 transition-all ${
                searchMode === "youtube"
                  ? "bg-red-500/20 text-red-400 border border-red-500/30"
                  : "text-slate-400 hover:text-slate-200"
              }`}
            >
              <Video className="w-3.5 h-3.5" />
              <span>YouTube Discovery</span>
            </button>
            <button
              onClick={() => setSearchMode("transcripts")}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold flex items-center gap-1.5 transition-all ${
                searchMode === "transcripts"
                  ? "bg-cyan-500/20 text-cyan-400 border border-cyan-500/30"
                  : "text-slate-400 hover:text-slate-200"
              }`}
            >
              <Sparkles className="w-3.5 h-3.5" />
              <span>Transcript Index</span>
            </button>
          </div>
        </div>

        {/* Search Bar */}
        <form onSubmit={handleSearch} className="space-y-3">
          <div className="relative flex items-center bg-slate-900/90 border border-slate-700/80 focus-within:border-cyan-500/80 rounded-2xl p-2 shadow-xl backdrop-blur-xl transition-all">
            <Search className="w-5 h-5 text-slate-400 ml-3 shrink-0" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder={
                searchMode === "youtube"
                  ? 'e.g. "Top 10 trending cartoons" or "Popular Tom and Jerry videos"'
                  : "Search transcript segments (e.g. 'whistle boat', 'Pete steamboat')..."
              }
              className="w-full bg-transparent text-slate-100 placeholder-slate-500 text-sm focus:outline-none px-3 py-2"
            />
            <button
              type="submit"
              disabled={!query.trim() || isLoading}
              className="px-5 py-2.5 bg-gradient-to-tr from-cyan-500 to-indigo-600 hover:from-cyan-400 hover:to-indigo-500 disabled:opacity-40 text-white font-semibold text-xs rounded-xl transition-all shadow-md active:scale-95 flex items-center gap-2 shrink-0"
            >
              {isLoading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Sparkles className="w-4 h-4" />}
              <span>{searchMode === "youtube" ? "Discover" : "Search Transcripts"}</span>
            </button>
          </div>

          {/* Natural Language Examples */}
          {searchMode === "youtube" && youtubeResults.length === 0 && !isLoading && (
            <div className="flex flex-wrap gap-2 px-1">
              {YOUTUBE_EXAMPLES.map((ex) => (
                <button
                  key={ex}
                  type="button"
                  onClick={() => handleExampleClick(ex)}
                  className="px-3 py-1 text-[11px] bg-slate-900 border border-slate-700 hover:border-cyan-500/50 hover:text-cyan-300 text-slate-400 rounded-full transition-all"
                >
                  {ex}
                </button>
              ))}
            </div>
          )}

          {/* Transcript Filters */}
          {searchMode === "transcripts" && (
            <div className="flex items-center gap-4 text-xs text-slate-400 px-2">
              <div className="flex items-center gap-2">
                <Filter className="w-3.5 h-3.5 text-cyan-400" />
                <span>Namespace:</span>
                <input
                  type="text"
                  value={namespace}
                  onChange={(e) => setNamespace(e.target.value)}
                  className="bg-slate-900 border border-slate-800 rounded-lg px-2 py-1 text-slate-200 w-24 font-mono"
                />
              </div>
              <div className="flex items-center gap-2">
                <span>Collection Version:</span>
                <input
                  type="text"
                  value={collectionVersion}
                  onChange={(e) => setCollectionVersion(e.target.value)}
                  className="bg-slate-900 border border-slate-800 rounded-lg px-2 py-1 text-slate-200 w-16 font-mono"
                />
              </div>
            </div>
          )}
        </form>

        {/* Interpreted NL Filters Display */}
        {searchMode === "youtube" && parsedQuery && (
          <div className="flex flex-wrap items-center gap-2 p-3.5 bg-slate-900/60 border border-slate-800 rounded-2xl text-xs text-slate-300">
            <span className="text-slate-500 font-semibold uppercase tracking-wider text-[9px]">Interpreted Query Filters:</span>
            {parsedQuery.search_term && (
              <span className="px-2.5 py-1 bg-slate-950 border border-slate-800 rounded-xl">
                Search: <strong className="text-cyan-400 font-mono">"{parsedQuery.search_term}"</strong>
              </span>
            )}
            {parsedQuery.limit && (
              <span className="px-2.5 py-1 bg-slate-950 border border-slate-800 rounded-xl">
                Limit: <strong className="text-cyan-400 font-mono">{parsedQuery.limit}</strong>
              </span>
            )}
            {parsedQuery.min_views !== null && parsedQuery.min_views !== undefined && (
              <span className="px-2.5 py-1 bg-slate-950 border border-slate-800 rounded-xl">
                Min Views: <strong className="text-cyan-400 font-mono">{(parsedQuery.min_views / 1_000_000).toFixed(1)}M</strong>
              </span>
            )}
            {parsedQuery.sort_by && (
              <span className="px-2.5 py-1 bg-slate-950 border border-slate-800 rounded-xl">
                Sort: <strong className="text-cyan-400 font-mono">{parsedQuery.sort_by}</strong>
              </span>
            )}
            {parsedQuery.franchise && (
              <span className="px-2.5 py-1 bg-slate-950 border border-slate-800 rounded-xl">
                Franchise: <strong className="text-cyan-400 font-mono">{parsedQuery.franchise}</strong>
              </span>
            )}
          </div>
        )}

        {/* Error */}
        {error && (
          <div className="p-4 bg-red-950/60 border border-red-500/40 rounded-xl text-red-300 text-xs">
            {error}
          </div>
        )}

        {/* YouTube Discovery Results */}
        {searchMode === "youtube" && youtubeResults.length > 0 && (
          <div className="space-y-3">
            <div className="flex items-center justify-between px-1 text-xs text-slate-400 font-mono">
              <span>{youtubeResults.length} videos found</span>
              {youtubeResults.some((v) => v.already_ingested) && (
                <span className="flex items-center gap-1 text-emerald-400">
                  <CheckCircle2 className="w-3.5 h-3.5" />
                  Some already indexed in your library
                </span>
              )}
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {youtubeResults.map((item) => (
                <div
                  key={item.video_id}
                  className={`p-4 bg-slate-900/80 border rounded-2xl flex flex-col gap-3 shadow-lg transition-all ${
                    item.already_ingested
                      ? "border-emerald-500/30 hover:border-emerald-500/50"
                      : "border-slate-800 hover:border-slate-700"
                  }`}
                >
                  {/* Thumbnail + Info */}
                  <div className="flex gap-3">
                    <div className="relative shrink-0">
                      <img
                        src={item.thumbnail}
                        alt={item.title}
                        className="w-28 h-20 object-cover rounded-xl border border-slate-800"
                      />
                      {item.duration_seconds > 0 && (
                        <span className="absolute bottom-1 right-1 bg-black/80 text-white text-[9px] font-mono px-1 rounded">
                          {formatDuration(item.duration_seconds)}
                        </span>
                      )}
                    </div>

                    <div className="min-w-0 space-y-1.5 flex-1">
                      <div className="flex items-start justify-between gap-1">
                        <h4 className="text-xs font-bold text-slate-100 line-clamp-2 leading-tight">
                          {item.title}
                        </h4>
                        {item.already_ingested && (
                          <span className="shrink-0 inline-flex items-center gap-0.5 px-1.5 py-0.5 rounded-full text-[9px] font-bold bg-emerald-500/15 text-emerald-400 border border-emerald-500/30">
                            <CheckCircle2 className="w-2.5 h-2.5" />
                            Indexed
                          </span>
                        )}
                      </div>

                      <p className="text-[11px] text-slate-400 truncate">{item.channel}</p>

                      <div className="flex items-center gap-3 text-[10px] text-slate-500 font-mono">
                        {item.views > 0 && (
                          <span className="flex items-center gap-1">
                            <Eye className="w-3 h-3" />
                            {formatViews(item.views)}
                          </span>
                        )}
                        {item.duration_seconds > 0 && (
                          <span className="flex items-center gap-1">
                            <Clock className="w-3 h-3" />
                            {formatDuration(item.duration_seconds)}
                          </span>
                        )}
                        {item.transcript_available ? (
                          <span className="flex items-center gap-1 text-emerald-500">
                            <Cpu className="w-3 h-3" />
                            Captions Available
                          </span>
                        ) : (
                          <span className="flex items-center gap-1 text-red-400">
                            <Cpu className="w-3 h-3" />
                            No Captions
                          </span>
                        )}
                      </div>
                    </div>
                  </div>

                  {/* Action Row */}
                  <div className="flex gap-2">
                    {item.already_ingested ? (
                      <>
                        <Link
                          href={`/videos/${item.video_id}`}
                          className="flex-1 py-2 bg-emerald-500/10 hover:bg-emerald-500/20 border border-emerald-500/30 text-emerald-400 font-semibold text-[10px] sm:text-xs rounded-xl transition-all flex items-center justify-center gap-1"
                        >
                          <Sparkles className="w-3 h-3 text-emerald-400" />
                          <span>Intelligence</span>
                        </Link>
                        <Link
                          href={`/chat?prefill=${encodeURIComponent('In the video "' + item.title + '", tell me about ')}`}
                          className="flex-1 py-2 bg-cyan-500/10 hover:bg-cyan-500/20 border border-cyan-500/30 text-cyan-400 font-semibold text-[10px] sm:text-xs rounded-xl transition-all flex items-center justify-center gap-1"
                        >
                          <Bot className="w-3 h-3 text-cyan-400" />
                          <span>Ask AI</span>
                        </Link>
                      </>
                    ) : !item.transcript_available ? (
                      <button
                        disabled
                        className="flex-1 py-2 bg-slate-950 border border-slate-900 text-slate-500 font-semibold text-[10px] sm:text-xs rounded-xl flex items-center justify-center gap-1 cursor-not-allowed"
                        title="Ingestion disabled: This video does not have English captions/transcript available on YouTube."
                      >
                        <DownloadCloud className="w-3 h-3" />
                        <span>Ingest (No Captions)</span>
                      </button>
                    ) : (
                      <button
                        onClick={() => handleIngestVideo(item)}
                        disabled={ingestingId === item.video_id}
                        className="flex-1 py-2 bg-slate-800 hover:bg-cyan-600/20 border border-slate-700 hover:border-cyan-500/50 text-slate-200 hover:text-cyan-300 font-semibold text-[10px] sm:text-xs rounded-xl transition-all flex items-center justify-center gap-1 disabled:opacity-50"
                      >
                        {ingestingId === item.video_id ? (
                          <Loader2 className="w-3 h-3 animate-spin text-cyan-400" />
                        ) : (
                          <DownloadCloud className="w-3 h-3 text-cyan-400" />
                        )}
                        <span>{ingestingId === item.video_id ? "Launching..." : "Ingest & Index"}</span>
                      </button>
                    )}

                    <a
                      href={item.url || `https://www.youtube.com/watch?v=${item.video_id}`}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="px-3 py-2 bg-slate-800 hover:bg-slate-700 border border-slate-700 text-slate-400 hover:text-slate-200 rounded-xl transition-all flex items-center justify-center"
                      title="Open on YouTube"
                    >
                      <ExternalLink className="w-3.5 h-3.5" />
                    </a>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* YouTube empty state */}
        {searchMode === "youtube" && !isLoading && youtubeResults.length === 0 && query && (
          <div className="text-center py-12 bg-slate-900/40 border border-slate-800 rounded-2xl p-6">
            <Video className="w-12 h-12 text-slate-600 mx-auto mb-3" />
            <h3 className="text-base font-bold text-slate-300">No Videos Found</h3>
            <p className="text-xs text-slate-500 mt-1 max-w-sm mx-auto">
              Try a different query or adjust the view count filter.
            </p>
          </div>
        )}

        {/* Transcript Vector Search Results */}
        {searchMode === "transcripts" && (
          <div className="space-y-4">
            {totalResults > 0 && (
              <div className="flex items-center justify-between text-xs text-slate-400 px-1 font-mono">
                <span>Found {totalResults} matching transcript candidates</span>
                <span>Query latency: {processingTimeSeconds.toFixed(3)}s</span>
              </div>
            )}
            {candidates.map((candidate) => (
              <VideoCard key={candidate.chunk_id} candidate={candidate} />
            ))}

            {!isLoading && candidates.length === 0 && query && (
              <div className="text-center py-12 bg-slate-900/40 border border-slate-800 rounded-2xl p-6">
                <Search className="w-12 h-12 text-slate-600 mx-auto mb-3" />
                <h3 className="text-base font-bold text-slate-300">No Candidates Found</h3>
                <p className="text-xs text-slate-500 mt-1 max-w-sm mx-auto">
                  Try refining your search terms or verify that YouTube videos have been ingested.
                </p>
              </div>
            )}
          </div>
        )}
      </div>
    </ErrorBoundary>
  );
}
