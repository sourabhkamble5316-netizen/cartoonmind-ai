"""Response Formatter.

Formats synthesized outputs and citation indexes for markdown, text, or JSON.
"""

import json

import structlog

from cartoonmind.application.generator.generator_models import Citation

logger = structlog.get_logger()


class ResponseFormatter:
    """Formats AI synthesized answers into presentation formats."""

    def format_markdown(self, raw_text: str, citations: list[Citation]) -> str:
        """Appends formatted citation details to markdown text.

        Args:
            raw_text: Generated raw answer string.
            citations: Structured citations index.

        Returns:
            str: Markdown formatted string.
        """
        logger.debug("ResponseFormatter generating markdown output")
        formatted = raw_text.strip()

        if citations:
            formatted += "\n\n### References & Citations\n"
            for cit in citations:
                formatted += (
                    f"* **{cit.video_title}** (at {int(cit.start_time_seconds)}s) — "
                    f'*[Excerpt]*: "{cit.text_snippet}"\n'
                )
        return formatted

    def format_plain_text(self, raw_text: str, citations: list[Citation]) -> str:
        """Removes tags to generate a clean plain text payload.

        Args:
            raw_text: Generated raw answer string.
            citations: Structured citations index.

        Returns:
            str: Plain text answer payload.
        """
        formatted = raw_text.strip()
        if citations:
            formatted += "\n\nSources:\n"
            for idx, cit in enumerate(citations):
                formatted += (
                    f"[{idx}] {cit.video_title} "
                    f"(Starts at {int(cit.start_time_seconds)}s)\n"
                )
        return formatted

    def format_json(self, raw_text: str, citations: list[Citation]) -> str:
        """Packs answer content and citations index into standard JSON.

        Args:
            raw_text: Generated raw answer string.
            citations: Structured citations index.

        Returns:
            str: JSON serialized envelope payload.
        """
        payload = {
            "answer": raw_text.strip(),
            "citations": [c.model_dump() for c in citations],
        }
        return json.dumps(payload, indent=2)
