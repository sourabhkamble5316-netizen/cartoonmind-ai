"""Video Enricher Service.

Runs a single AI metadata enrichment pass during ingestion using Gemini 2.0 Flash.
Generates structured summary, keywords, topics, main characters, entities, and scene timeline.
Includes schema validation, 1-retry fallback, and provenance tracking metadata.
"""

import json
from datetime import UTC, datetime
from typing import Any

import structlog

from cartoonmind.application.common.prompts.enrichment import (
    VIDEO_ENRICHMENT_SYSTEM_PROMPT,
    VIDEO_ENRICHMENT_USER_PROMPT,
)
from cartoonmind.domain.models import ConversationMessage, ConversationRole, Video

logger = structlog.get_logger()


class VideoEnricher:
    """Service performing lightweight one-time Gemini enrichment during ingestion."""

    def __init__(self, model_gateway: Any) -> None:
        """Initializes with the active ModelGateway.

        Args:
            model_gateway: Configured ModelGateway instance.
        """
        self.model_gateway = model_gateway

    def validate_enrichment_payload(self, data: dict[str, Any]) -> bool:
        """Validates that required metadata fields exist and are non-empty.

        Args:
            data: Parsed dictionary from Gemini LLM response.

        Returns:
            bool: True if payload meets required completeness standards.
        """
        if not isinstance(data, dict):
            return False

        summary = data.get("summary")
        if not summary or not isinstance(summary, str) or len(summary.strip()) < 20:
            return False

        topics = data.get("topics")
        if not topics or not isinstance(topics, list):
            return False

        characters = data.get("characters")
        if not isinstance(characters, list):
            return False

        timeline = data.get("scene_timeline")
        if not isinstance(timeline, list):
            return False

        return True

    async def enrich_video(
        self, video: Video, transcript_text: str
    ) -> dict[str, Any]:
        """Generates AI enrichment metadata for a video using Gemini.

        Args:
            video: Source Video domain entity.
            transcript_text: Full cleaned video transcript string.

        Returns:
            dict[str, Any]: Structured JSON enrichment dictionary with provenance metadata.
        """
        logger.info("Starting AI video metadata enrichment pass", video_id=video.id.value)

        # Truncate transcript text for prompt efficiency (first ~6,000 chars)
        prompt_text = transcript_text[:6000] if transcript_text else video.description[:2000]
        user_prompt = VIDEO_ENRICHMENT_USER_PROMPT.format(
            title=video.title,
            description=video.description[:1000],
            transcript_text=prompt_text,
        )

        full_prompt = f"{VIDEO_ENRICHMENT_SYSTEM_PROMPT}\n\n{user_prompt}"

        attempts = 0
        parsed_result: dict[str, Any] | None = None

        while attempts < 2:
            attempts += 1
            try:
                messages = [
                    ConversationMessage(
                        role=ConversationRole.USER,
                        content=full_prompt,
                    )
                ]
                response_msg = await self.model_gateway.generate_chat_completion(
                    messages=messages,
                    temperature=0.2,
                )
                raw_response = response_msg.content

                clean_json = raw_response.strip()
                # Clean potential markdown wrapping ```json ... ```
                if clean_json.startswith("```"):
                    clean_json = clean_json.split("\n", 1)[-1].rsplit("```", 1)[0].strip()

                data = json.loads(clean_json)

                if self.validate_enrichment_payload(data):
                    parsed_result = data
                    logger.info(
                        "AI video enrichment validation succeeded",
                        video_id=video.id.value,
                        attempt=attempts,
                    )
                    break
                else:
                    logger.warning(
                        "Enrichment payload failed completeness validation",
                        video_id=video.id.value,
                        attempt=attempts,
                    )
            except Exception as e:
                logger.error(
                    "AI video enrichment LLM call failed",
                    video_id=video.id.value,
                    attempt=attempts,
                    error=str(e),
                )

        # Fallback payload if both attempts fail
        if not parsed_result:
            logger.warning(
                "Using default fallback enrichment metadata for video",
                video_id=video.id.value,
            )
            parsed_result = {
                "summary": f"Video title '{video.title}'. Dialogue transcript indexed and searchable.",
                "keywords": ["cartoon", "animation", "dialogue"],
                "topics": ["Animation", "Entertainment"],
                "characters": [],
                "entities": [],
                "scene_timeline": [
                    {"timestamp": 0.0, "label": "Start of video"},
                    {"timestamp": float(video.duration_seconds), "label": "End of video"},
                ],
            }

        # Add provenance metadata
        parsed_result["metadata_version"] = "1.0"
        parsed_result["enrichment_model"] = "gemini-2.0-flash"
        parsed_result["generated_at"] = datetime.now(UTC).isoformat()

        return parsed_result
