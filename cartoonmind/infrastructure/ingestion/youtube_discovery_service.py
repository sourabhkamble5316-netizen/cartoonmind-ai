"""Concrete YouTubeDiscoveryService implementing IDiscoveryService.

Provides target URL security validation, guardrails, and video resolution.
"""

import re
from typing import Any

import structlog

from cartoonmind.application.interfaces.discovery_service import IDiscoveryService
from cartoonmind.application.interfaces.metadata_provider import IMetadataProvider
from cartoonmind.domain.models import Video

logger = structlog.get_logger()

# Allowed YouTube host patterns
YOUTUBE_URL_REGEX = re.compile(
    r"^https?://(www\.|m\.)?(youtube\.com|youtu\.be)/"
    r"(watch\?v=|embed/|v/|shorts/|playlist\?list=|@)?[\w\-\?%&=.]+$",
    re.IGNORECASE,
)


class YouTubeDiscoveryService(IDiscoveryService):
    """Discovery service for resolving YouTube targets with security guardrails."""

    def __init__(
        self,
        metadata_provider: IMetadataProvider | Any | None = None,
        max_playlist_size: int = 100,
        max_video_duration_seconds: int = 14400,  # 4 hours
    ) -> None:
        """Initializes discovery service dependencies and limits.

        Args:
            metadata_provider: Active metadata extraction provider.
            max_playlist_size: Upper limit on videos per playlist request.
            max_video_duration_seconds: Upper limit on video length in seconds.
        """
        self.metadata_provider = metadata_provider
        self.max_playlist_size = max_playlist_size
        self.max_video_duration_seconds = max_video_duration_seconds

    def validate_target_url(self, target_url: str) -> bool:
        """Validates target URL format, host origin, and safety guardrails.

        Args:
            target_url: Source target URL string.

        Returns:
            bool: True if valid YouTube target, False otherwise.
        """
        if not target_url or not isinstance(target_url, str):
            return False

        target_url = target_url.strip()

        # Reject local file paths, localhost, or unapproved domains
        if target_url.startswith(("file://", "http://localhost", "http://127.0.0.1")):
            logger.warning(
                "Rejected unapproved host/path in target URL", url=target_url
            )
            return False

        if not YOUTUBE_URL_REGEX.match(target_url):
            logger.warning(
                "Target URL failed YouTube security regex validation",
                url=target_url,
            )
            return False

        return True

    async def resolve_target(
        self, target_url: str, options: dict[str, Any] | None = None
    ) -> list[Video]:
        """Resolves target URL into domain Video objects while enforcing guardrails.

        Args:
            target_url: Validated YouTube target URL string.
            options: Optional runtime options.

        Returns:
            list[Video]: Discovered Video domain objects.
        """
        if not self.validate_target_url(target_url):
            raise ValueError(f"Invalid or unsafe target URL: {target_url}")

        if not self.metadata_provider:
            raise ValueError("Metadata provider not configured for target resolution.")

        channel, videos = await self.metadata_provider.extract_metadata(
            target_url, options=options
        )

        if not videos:
            raise ValueError(f"No videos discovered at URL: {target_url}")

        # Guardrail: Check playlist size limit
        if len(videos) > self.max_playlist_size:
            logger.warning(
                "Target exceeds maximum allowed playlist size limit. Truncating list.",
                discovered_count=len(videos),
                limit=self.max_playlist_size,
            )
            videos = videos[: self.max_playlist_size]

        # Guardrail: Filter oversized video durations
        valid_videos: list[Video] = []
        for v in videos:
            if v.duration_seconds > self.max_video_duration_seconds:
                logger.warning(
                    "Skipping video exceeding maximum duration limit",
                    video_id=v.id.value,
                    duration_seconds=v.duration_seconds,
                    limit=self.max_video_duration_seconds,
                )
            else:
                valid_videos.append(v)

        if not valid_videos:
            max_dur = self.max_video_duration_seconds
            raise ValueError(
                f"All discovered videos exceeded maximum duration limit ({max_dur}s)."
            )

        return valid_videos

    @staticmethod
    def resolve_yt_search_text(dq: Any) -> str:
        """Builds the text portion of a yt-dlp ytsearch query from a parsed DiscoveryQuery."""
        term = (dq.search_term or "").strip()
        if dq.franchise and dq.franchise.lower() not in term.lower():
            if not term or term.lower() in ("cartoon", "cartoons", "cartoon english"):
                term = dq.franchise
            else:
                term = f"{dq.franchise} {term}".strip()
        if not term:
            term = "cartoon english"
        return term

    @staticmethod
    def compute_fetch_pool_size(dq: Any, result_limit: int) -> int:
        """Returns how many flat search results to pull before filter/sort/limit."""
        max_pool = 60
        needs_oversample = (
            dq.min_views is not None
            or dq.sort_by == "views"
            or dq.filter_type in ("trending", "popular")
        )
        if not needs_oversample:
            return min(max_pool, max(1, result_limit))
        return min(max_pool, max(result_limit * 4, 40, result_limit))

    @staticmethod
    def entry_to_result_item(entry: dict[str, Any]) -> dict[str, Any] | None:
        """Maps a yt-dlp flat entry dict to a discovery result item."""
        v_id = entry.get("id") or entry.get("url") or ""
        if not v_id:
            return None
        title = entry.get("title", "Untitled Cartoon")
        channel = (
            entry.get("uploader") or entry.get("channel") or "Unknown Channel"
        )
        views = entry.get("view_count") or entry.get("views") or 0
        duration = int(entry.get("duration") or 60)
        thumbnail = (
            entry.get("thumbnail")
            or f"https://i.ytimg.com/vi/{v_id}/hqdefault.jpg"
        )
        return {
            "title": title,
            "channel": channel,
            "thumbnail": thumbnail,
            "video_id": v_id,
            "url": f"https://www.youtube.com/watch?v={v_id}",
            "views": views,
            "duration_seconds": duration,
            "transcript_available": True,
            "already_ingested": False,
        }

    @classmethod
    def filter_rank_and_limit(
        cls,
        entries: list[dict[str, Any]],
        dq: Any,
        result_limit: int,
    ) -> list[dict[str, Any]]:
        """Applies min_views filter, view sorting, and final limit."""
        results: list[dict[str, Any]] = []
        for entry in entries:
            item = cls.entry_to_result_item(entry)
            if not item:
                continue
            views = item["views"]
            if dq.min_views is not None and views < dq.min_views:
                continue
            results.append(item)

        if dq.sort_by == "views" or dq.filter_type in ("trending", "popular"):
            results.sort(key=lambda x: x["views"], reverse=True)

        return results[: max(0, result_limit)]

    async def search_youtube_cartoons(
        self, query: str, max_results: int = 10
    ) -> list[dict[str, Any]]:
        """Searches YouTube for top English cartoon videos matching user query.

        Args:
            query: Search query text string.
            max_results: Max number of video result items to return.

        Returns:
            list[dict[str, Any]]: List of dictionary video search items.
        """
        import asyncio

        import yt_dlp
        from cartoonmind.application.discovery.query_parser import DiscoveryQueryParser

        parser = DiscoveryQueryParser()
        dq = parser.parse(query)

        effective_limit = dq.limit if dq.limit > 0 else max_results
        fetch_count = self.compute_fetch_pool_size(dq, effective_limit)
        search_text = self.resolve_yt_search_text(dq)

        def _do_search() -> list[dict[str, Any]]:
            search_query = f"ytsearch{fetch_count}:{search_text} cartoon english"
            ydl_opts = {
                "extract_flat": True,
                "quiet": True,
                "no_warnings": True,
            }
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(search_query, download=False)
                entries = info.get("entries", []) if info else []
                if not isinstance(entries, list):
                    entries = list(entries) if entries else []
            return self.filter_rank_and_limit(entries, dq, effective_limit)

        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(None, _do_search)
