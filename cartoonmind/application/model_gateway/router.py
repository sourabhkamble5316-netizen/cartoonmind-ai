"""Model Router.

Determines the most cost-effective and task-appropriate model and provider configuration
for specific intents.
"""

from typing import Any

import structlog

from cartoonmind.config import settings

logger = structlog.get_logger()


class ModelRouter:
    """Task-based routing engine matching query intents to LLM configurations."""

    def __init__(self, use_pro_fallback: bool = False) -> None:
        """Initializes settings flags.

        Args:
            use_pro_fallback: If True, defaults evaluations/generations
                to Gemini Pro models.
        """
        self.use_pro_fallback = use_pro_fallback
        self.default_model = settings.GEMINI_MODEL or "gemini-2.0-flash"

    def get_route_config(self, task_name: str) -> dict[str, Any]:
        """Resolves target LLM routing metadata configuration for a given task.

        Args:
            task_name: Key naming the active task (e.g. 'planner', 'generator').

        Returns:
            dict[str, Any]: Routing config containing 'provider', 'model',
                and 'temperature'.
        """
        normalized_task = task_name.strip().lower()

        # Define default task configurations mapped to Google Gemini model tiers
        routes: dict[str, dict[str, Any]] = {
            "planner": {
                "provider": "google",
                "model": self.default_model,
                "temperature": 0.0,
            },
            "generator": {
                "provider": "google",
                "model": (
                    "gemini-2.5-pro" if self.use_pro_fallback else self.default_model
                ),
                "temperature": 0.7,
            },
            "evaluator": {
                "provider": "google",
                "model": self.default_model,
                "temperature": 0.0,
            },
            "guardrails": {
                "provider": "google",
                "model": self.default_model,
                "temperature": 0.0,
            },
            "query_rewriter": {
                "provider": "google",
                "model": self.default_model,
                "temperature": 0.2,
            },
            "summarizer": {
                "provider": "google",
                "model": self.default_model,
                "temperature": 0.3,
            },
        }

        config = routes.get(
            normalized_task,
            {
                "provider": "google",
                "model": self.default_model,
                "temperature": 0.2,
            },
        )

        logger.debug(
            "Resolved task routing config details",
            task=task_name,
            route=config,
        )
        return config
