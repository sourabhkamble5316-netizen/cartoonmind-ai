"""Embedding Router.

Resolves task types to target vector embedding provider configurations.
"""

from typing import Any

import structlog

logger = structlog.get_logger()


class EmbeddingRouter:
    """Task-based router mapping tasks to embedding model dimensions settings."""

    def get_route_config(self, task_name: str) -> dict[str, Any]:
        """Retrieves targeted provider configuration for the given task.

        Args:
            task_name: Active task identifier.

        Returns:
            dict[str, Any]: Mapping config containing 'provider', 'model',
                and 'dimensions'.
        """
        from cartoonmind.config import settings

        normalized_task = task_name.strip().lower()
        if normalized_task == "planner":
            raise ValueError("Planner is not allowed to request vector embeddings.")

        model_name = settings.EMBEDDING_MODEL or "gemini-embedding-001"
        # gemini-embedding-001/gemini-embedding-2 use 3072 dimensions;
        # text-embedding-004 uses 768 or can be configured.
        dims = 3072 if "gemini" in model_name.lower() else 768

        routes = {
            "retrieval": {
                "provider": "google",
                "model": model_name,
                "dimensions": dims,
            },
            "memory": {
                "provider": "google",
                "model": model_name,
                "dimensions": dims,
            },
            "evaluation": {
                "provider": "google",
                "model": model_name,
                "dimensions": dims,
            },
            "ingestion": {
                "provider": "google",
                "model": model_name,
                "dimensions": dims,
            },
        }

        config = routes.get(
            normalized_task,
            {
                "provider": "google",
                "model": model_name,
                "dimensions": dims,
            },
        )

        logger.debug(
            "Resolved task embedding routing configuration details",
            task=task_name,
            route=config,
        )
        return config
