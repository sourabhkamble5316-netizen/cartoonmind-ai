"""Planner Coordinator.

Orchestrates prompt building, Model Gateway invocation, and response parsing
to produce structured query search execution plans.
"""

import structlog

from cartoonmind.application.common import build_planner_prompt
from cartoonmind.application.interfaces.llm import IModelGateway
from cartoonmind.application.planner.planner_models import PlannerResult
from cartoonmind.application.planner.planner_parser import PlannerParser
from cartoonmind.application.runtime.context import RuntimeContext
from cartoonmind.domain.models import ConversationMessage, ConversationRole

logger = structlog.get_logger()


class Planner:
    """Coordinator class managing prompt integrations for the AI Planner Node."""

    def __init__(self, model_gateway: IModelGateway) -> None:
        """Initializes with the abstract Model Gateway interface.

        Args:
            model_gateway: The abstract Model Gateway port (injected).
        """
        self.model_gateway = model_gateway

    async def execute_planning(
        self, query: str, context: RuntimeContext
    ) -> PlannerResult:
        """Orchestrates query planning logic.

        Executes the sequence:
        Prompt construction -> Model Gateway call -> Response Parsing -> Validation.

        Args:
            query: Raw user text query.
            context: Active request execution runtime context.

        Returns:
            PlannerResult: Output plan models details.
        """
        logger.info(
            "Planner coordinating execution stages",
            request_id=context.request_id.value,
        )

        # 1. Compile prompt instruction messages
        system_prompt = build_planner_prompt()
        messages = [
            ConversationMessage(
                role=ConversationRole.SYSTEM,
                content=system_prompt,
            ),
            ConversationMessage(
                role=ConversationRole.USER,
                content=f"Decompose the following user query: {query}",
            ),
        ]

        # 2. Invoke Model Gateway interface (injected port)
        response = await self.model_gateway.generate_chat_completion(
            messages=messages,
            temperature=0.0,  # Strict generation for structured parsing
        )

        # 3. Parse LLM response text into structured Pydantic model
        result = PlannerParser.parse(response.content)
        return result
