"""Concrete YtDlpMetadataProvider implementing IMetadataProvider.

Uses yt-dlp to extract metadata without browser automation.
"""

from datetime import UTC, datetime
from typing import Any

import structlog
import yt_dlp

from cartoonmind.application.interfaces.metadata_provider import IMetadataProvider
from cartoonmind.domain.models import Channel, ChannelId, Video, VideoId

logger = structlog.get_logger()


class YtDlpMetadataProvider(IMetadataProvider):
    """Metadata provider adapter using yt-dlp library."""

    def __init__(self, ytdlp_options: dict[str, Any] | None = None) -> None:
        """Initializes provider with yt-dlp parameters.

        Args:
            ytdlp_options: Optional yt-dlp parameters configuration.
        """
        self.default_opts: dict[str, Any] = {
            "quiet": True,
            "no_warnings": True,
            "extract_flat": "in_playlist",
            "skip_download": True,
            "format": "best",
            "nocheckcertificate": True,
            "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        }
        if ytdlp_options:
            self.default_opts.update(ytdlp_options)

    async def extract_metadata(
        self, target_url: str, options: dict[str, Any] | None = None
    ) -> tuple[Channel, list[Video]]:
        """Extracts normalized Channel and Video domain models.

        Args:
            target_url: Source target YouTube URL string.
            options: Optional runtime options override.

        Returns:
            tuple[Channel, list[Video]]: Extracted channel and video entities.
        """
        logger.info("Extracting YouTube metadata via yt-dlp", url=target_url)

        ydl_opts = dict(self.default_opts)
        if options:
            ydl_opts.update(options)

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(target_url, download=False)
                if not info:
                    raise ValueError(f"Failed to extract info from URL: {target_url}")
        except Exception as e:
            logger.error(
                "yt-dlp metadata extraction failed",
                error=str(e),
                url=target_url,
            )
            raise RuntimeError(f"Metadata extraction error: {e}") from e

        # Normalize Channel
        chan_id_val = (
            info.get("channel_id") or info.get("uploader_id") or "channel_unknown"
        )
        chan_title_val = (
            info.get("channel") or info.get("uploader") or "Unknown Channel"
        )
        custom_url = info.get("uploader_url") or info.get("channel_url")

        channel = Channel(
            id=ChannelId(value=str(chan_id_val)),
            title=str(chan_title_val),
            custom_url=str(custom_url) if custom_url else None,
        )

        videos: list[Video] = []
        entries = info.get("entries")

        if entries:
            # Playlist or Channel collection entries
            for entry in entries:
                if entry and isinstance(entry, dict):
                    v = self._normalize_video_entry(entry, channel.id)
                    if v:
                        videos.append(v)
        else:
            # Single video or Shorts item
            v = self._normalize_video_entry(info, channel.id)
            if v:
                videos.append(v)

        logger.info(
            "YouTube metadata extraction succeeded",
            channel_title=channel.title,
            video_count=len(videos),
        )
        return channel, videos

    def _normalize_video_entry(
        self, entry: dict[str, Any], channel_id: ChannelId
    ) -> Video | None:
        """Helper normalizing a single yt-dlp entry into a Video domain object.

        Args:
            entry: Raw entry dictionary.
            channel_id: Default parent ChannelId.

        Returns:
            Video | None: Normalized Video object or None if missing fields.
        """
        raw_id = entry.get("id")
        if not raw_id:
            return None

        video_id = str(raw_id)
        title = str(entry.get("title") or f"Video {video_id}")
        duration = int(entry.get("duration") or 60)
        view_count = int(entry.get("view_count") or 0)
        description = str(entry.get("description") or "")

        # Parse upload date (YYYYMMDD) or default to now
        published_at = datetime.now(UTC)
        upload_date = entry.get("upload_date")
        if upload_date and isinstance(upload_date, str) and len(upload_date) == 8:
            try:
                published_at = datetime.strptime(upload_date, "%Y%m%d").replace(
                    tzinfo=UTC
                )
            except ValueError:
                pass

        thumbnail = str(
            entry.get("thumbnail") or f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg"
        )

        return Video(
            id=VideoId(value=video_id),
            channel_id=channel_id,
            title=title[:500],
            duration_seconds=max(1, duration),
            view_count=max(0, view_count),
            published_at=published_at,
            thumbnail_url=thumbnail,
            description=description,
        )
