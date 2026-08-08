"""Planner response parsing utilities.

Cleans markdown formatting fences, validates raw JSON texts, and maps
results into structured Pydantic models.
"""

import json
import re

import structlog

from cartoonmind.application.planner.planner_models import PlannerResult
from cartoonmind.application.runtime.exceptions import PipelineException

logger = structlog.get_logger()


class PlannerParserException(PipelineException):
    """Exception raised when JSON parsing or model validation fails."""

    pass


class PlannerParser:
    """Validator parser transforming raw LLM outputs into PlannerResult entities."""

    @staticmethod
    def clean_json_text(text: str) -> str:
        """Extracts JSON strings by removing markdown code fences.

        Args:
            text: Raw input response from the Model Gateway.

        Returns:
            str: Stripped JSON string.
        """
        cleaned = text.strip()
        # Regex to strip ```json ... ``` blocks
        cleaned = re.sub(r"^```(?:json)?\s*\n", "", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"\n\s*```$", "", cleaned)
        return cleaned.strip()

    @classmethod
    def parse(cls, raw_response: str) -> PlannerResult:
        """Validates and parses raw text responses.

        Args:
            raw_response: Raw text returned by the Model Gateway.

        Returns:
            PlannerResult: Structured domain planning results.

        Raises:
            PlannerParserException: If JSON is invalid or fails schema validations.
        """
        cleaned_text = cls.clean_json_text(raw_response)
        try:
            parsed_json = json.loads(cleaned_text)

            # Convert float confidence to Score object schema format if raw number
            if "confidence" in parsed_json and isinstance(
                parsed_json["confidence"], (int, float)
            ):
                parsed_json["confidence"] = {"value": float(parsed_json["confidence"])}

            return PlannerResult.model_validate(parsed_json)

        except json.JSONDecodeError as e:
            logger.error(
                "JSON decode failed for planning response",
                error=str(e),
                raw_text=cleaned_text,
            )
            raise PlannerParserException(
                f"Invalid JSON syntax in planner response: {str(e)}"
            ) from e
        except Exception as e:
            logger.error(
                "Pydantic schema validation failed for PlannerResult",
                error=str(e),
            )
            raise PlannerParserException(
                f"PlannerResult validation failed: {str(e)}"
            ) from e
