"""Concrete WhisperTranscriptProvider implementing ITranscriptProvider.

Fallback provider that extracts audio via yt-dlp and transcribes using faster-whisper.
Enforces strict temporary file cleanup on completion, error, or cancellation.
"""

import os
import re
from typing import Any

import structlog

from cartoonmind.application.interfaces.transcript_provider import ITranscriptProvider
from cartoonmind.domain.models import VideoId

logger = structlog.get_logger()


class WhisperTranscriptProvider(ITranscriptProvider):
    """Audio transcription fallback provider using faster-whisper."""

    def __init__(
        self,
        model_size: str = "tiny",
        temp_dir: str = "./data/temp_audio",
    ) -> None:
        """Initializes Whisper model configuration.

        Args:
            model_size: Whisper model size tag ('tiny', 'base', 'small').
            temp_dir: Target directory for temporary audio files.
        """
        self.model_size = model_size
        self.temp_dir = temp_dir
        os.makedirs(self.temp_dir, exist_ok=True)
        self._model: Any = None

    def supports_language(self, language_code: str) -> bool:
        """Whisper supports multilingual transcription."""
        return True

    def _sanitize_filename(self, name: str) -> str:
        """Sanitizes filename strings to prevent directory traversal attacks."""
        return re.sub(r"[^\w\-.]", "_", name)

    async def fetch_transcript(
        self, video_id: VideoId, options: dict[str, Any] | None = None
    ) -> list[dict[str, Any]] | None:
        """Downloads audio, runs Whisper transcription, and cleans up temporary storage.

        Args:
            video_id: Domain video identifier.
            options: Optional runtime parameters.

        Returns:
            list[dict[str, Any]] | None: Derived timestamped text entries, or None.
        """
        vid_str = video_id.value
        sanitized_id = self._sanitize_filename(vid_str)
        temp_audio_path = os.path.join(self.temp_dir, f"audio_{sanitized_id}.mp3")

        logger.info(
            "Starting Whisper audio fallback transcription flight",
            video_id=vid_str,
        )

        try:
            # 1. Extract audio via yt-dlp to temp_audio_path
            video_url = f"https://www.youtube.com/watch?v={vid_str}"
            audio_downloaded = self._download_audio(video_url, temp_audio_path)

            if not audio_downloaded or not os.path.exists(temp_audio_path):
                logger.warning(
                    "Audio download failed for Whisper fallback",
                    video_id=vid_str,
                )
                return None

            # 2. Transcribe audio file using faster-whisper
            snippets = self._transcribe_audio_file(temp_audio_path)
            logger.info(
                "Whisper transcription completed successfully",
                video_id=vid_str,
                snippet_count=len(snippets) if snippets else 0,
            )
            return snippets

        except Exception as e:
            logger.warning(
                "Whisper transcription failed", video_id=vid_str, error=str(e)
            )
            return None

        finally:
            # GUARANTEE STORAGE CLEANUP: Always remove temp audio file
            self._cleanup_file(temp_audio_path)

    def _download_audio(self, video_url: str, output_path: str) -> bool:
        """Helper to download audio using yt-dlp.

        Args:
            video_url: YouTube video URL.
            output_path: Target audio file path.

        Returns:
            bool: True if audio download succeeded.
        """
        try:
            import yt_dlp

            ydl_opts: dict[str, Any] = {
                "format": "bestaudio/best",
                "outtmpl": output_path.replace(".mp3", "") + ".%(ext)s",
                "quiet": True,
                "no_warnings": True,
                "postprocessors": [
                    {
                        "key": "FFmpegExtractAudio",
                        "preferredcodec": "mp3",
                        "preferredquality": "192",
                    }
                ],
            }
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([video_url])

            # Rename output if needed
            expected_ext = output_path.replace(".mp3", "") + ".mp3"
            if os.path.exists(expected_ext) and expected_ext != output_path:
                os.rename(expected_ext, output_path)

            return os.path.exists(output_path)
        except Exception as e:
            logger.warning(
                "yt-dlp audio stream extraction failed",
                url=video_url,
                error=str(e),
            )
            return False

    def _transcribe_audio_file(self, audio_path: str) -> list[dict[str, Any]] | None:
        """Runs faster-whisper model inference on audio file.

        Args:
            audio_path: Absolute audio file path.

        Returns:
            list[dict[str, Any]] | None: Generated transcript segments.
        """
        try:
            from faster_whisper import WhisperModel

            if self._model is None:
                self._model = WhisperModel(
                    self.model_size, device="cpu", compute_type="int8"
                )

            segments, _ = self._model.transcribe(audio_path, beam_size=5, language="en")
            result: list[dict[str, Any]] = []

            for seg in segments:
                txt = seg.text.strip() if hasattr(seg, "text") else ""
                start = float(seg.start) if hasattr(seg, "start") else 0.0
                end = float(seg.end) if hasattr(seg, "end") else start + 1.0

                if txt:
                    result.append(
                        {
                            "text": txt,
                            "start_seconds": max(0.0, start),
                            "end_seconds": max(0.0, end),
                        }
                    )

            return result if result else None
        except Exception as e:
            logger.warning(
                "faster-whisper model execution failed",
                path=audio_path,
                error=str(e),
            )
            return None

    def _cleanup_file(self, file_path: str) -> None:
        """Safely removes temporary audio file from disk if present."""
        if file_path and os.path.exists(file_path):
            try:
                os.remove(file_path)
                logger.debug("Successfully cleaned up temp audio file", path=file_path)
            except Exception as e:
                logger.warning(
                    "Failed removing temp audio file during cleanup",
                    path=file_path,
                    error=str(e),
                )

        # Check for potential extension variants
        base = file_path.rsplit(".", 1)[0] if "." in file_path else file_path
        for ext in [".mp3", ".wav", ".m4a", ".webm", ".opus"]:
            alt_path = base + ext
            if os.path.exists(alt_path):
                try:
                    os.remove(alt_path)
                except Exception:
                    pass
