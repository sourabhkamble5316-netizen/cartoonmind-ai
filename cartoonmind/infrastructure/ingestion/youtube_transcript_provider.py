"""Concrete YoutubeTranscriptProvider implementing ITranscriptProvider.

Uses youtube-transcript-api to fetch captions with timing markers.
"""

from typing import Any

import structlog
from youtube_transcript_api import (
    NoTranscriptFound,
    TranscriptsDisabled,
    YouTubeTranscriptApi,
)

from cartoonmind.application.interfaces.transcript_provider import ITranscriptProvider
from cartoonmind.domain.models import VideoId

logger = structlog.get_logger()


class YoutubeTranscriptProvider(ITranscriptProvider):
    """Transcript provider adapter using youtube-transcript-api."""

    def __init__(self, preferred_languages: list[str] | None = None) -> None:
        """Initializes provider with language preferences.

        Args:
            preferred_languages: ISO language codes (defaults to ['en']).
        """
        self.preferred_languages = preferred_languages or ["en", "en-US", "en-GB"]

    def supports_language(self, language_code: str) -> bool:
        """Checks if provider supports language code."""
        return language_code.lower().startswith("en")

    async def fetch_transcript(
        self, video_id: VideoId, options: dict[str, Any] | None = None
    ) -> list[dict[str, Any]] | None:
        """Attempts fetching captions from YouTube.

        Args:
            video_id: Target Video domain identifier.
            options: Optional extraction parameters.

        Returns:
            list[dict[str, Any]] | None: List of timestamped text dicts or None.
        """
        vid_str = video_id.value
        logger.info("Attempting YouTube transcript fetch", video_id=vid_str)

        try:
            if hasattr(YouTubeTranscriptApi, "get_transcript"):
                get_fn = YouTubeTranscriptApi.get_transcript
                fetched = get_fn(vid_str, languages=self.preferred_languages)
            else:
                api_inst = YouTubeTranscriptApi()
                fetched = api_inst.fetch(vid_str, languages=self.preferred_languages)

            if not fetched:
                logger.warning(
                    "Empty transcript returned from YouTube API",
                    video_id=vid_str,
                )
                return None

            result: list[dict[str, Any]] = []
            for item in fetched:
                if isinstance(item, dict):
                    txt = str(item.get("text", ""))
                    start = float(item.get("start", 0.0))
                    duration = float(item.get("duration", 0.0))
                else:
                    txt = str(getattr(item, "text", ""))
                    start = float(getattr(item, "start", 0.0))
                    duration = float(getattr(item, "duration", 0.0))

                if txt and txt.strip():
                    result.append(
                        {
                            "text": txt.strip(),
                            "start_seconds": max(0.0, start),
                            "end_seconds": max(0.0, start + duration),
                        }
                    )

            logger.info(
                "Successfully fetched YouTube transcript",
                video_id=vid_str,
                snippet_count=len(result),
            )
            return result

        except (TranscriptsDisabled, NoTranscriptFound) as e:
            logger.info(
                "No YouTube captions available for video",
                video_id=vid_str,
                reason=str(e),
            )
            return None
        except Exception as e:
            logger.warning(
                "YouTube transcript fetch encountered error",
                video_id=vid_str,
                error=str(e),
            )
            return None
