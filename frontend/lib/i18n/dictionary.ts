/**
 * i18n Dictionary Abstraction for future multi-language localization.
 */

export const dictionary = {
  en: {
    appName: "CartoonMind AI",
    appSubtitle: "Production YouTube AI Ingestion & Semantic Retrieval Platform",
    nav: {
      home: "Dashboard",
      chat: "AI Assistant",
      search: "Semantic Search",
      videos: "Video Catalog",
      ingest: "Ingestion Pipeline",
      jobs: "Jobs Monitor",
      admin: "Admin & Health",
      settings: "Settings",
    },
    chat: {
      placeholder: "Ask anything about Mickey Mouse, Steamboat Willie, or ingested cartoon transcripts...",
      send: "Send Message",
      stop: "Stop Stream",
      regenerate: "Regenerate Response",
      pipelineStage: "Current Pipeline Stage",
    },
    ingest: {
      title: "YouTube Ingestion Pipeline",
      subtitle: "Submit single videos, playlists, Shorts, or channels for automated indexing.",
      targetUrlLabel: "YouTube Target URL",
      submitButton: "Start Ingestion Job",
    },
  },
};

export type LanguageKey = keyof typeof dictionary;

export function getDictionary(lang: LanguageKey = "en") {
  return dictionary[lang] || dictionary.en;
}
