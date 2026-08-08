"""Planner Orchestration Service.

Defines the Application service layer managing the query planning workflow logic.
"""

import structlog

from cartoonmind.application.planner.planner import Planner
from cartoonmind.application.planner.planner_models import PlannerResult
from cartoonmind.application.runtime.context import RuntimeContext

logger = structlog.get_logger()


class PlannerService:
    """Orchestrates structured query decompositions and search planning.

    Exposes the planning api method called by coordinators.
    """

    def __init__(self, planner: Planner | None = None) -> None:
        """Initializes the service with an optional Planner instance.

        Args:
            planner: Active planner coordinator instance.
        """
        self.planner = planner

    async def plan(self, query: str, context: RuntimeContext) -> PlannerResult:
        """Decomposes user queries into metadata filters and search parameters.

        Args:
            query: Raw user text query.
            context: Immutable request execution runtime context.

        Returns:
            PlannerResult: Compiled query search execution plan.
        """
        logger.info(
            "PlannerService running planning strategy analysis",
            query=query,
            request_id=context.request_id.value,
        )

        if self.planner is not None:
            return await self.planner.execute_planning(query, context)

        raise NotImplementedError(
            "AI Model Gateway completions are not implemented in the base foundation."
        )
