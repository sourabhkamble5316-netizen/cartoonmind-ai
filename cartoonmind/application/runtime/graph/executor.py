"""LangGraph Pipeline Executor.

Implements IPipelineExecutor adapter port to run the compiled LangGraph workflow.
"""

from typing import Any

import structlog

from cartoonmind.application.runtime.exceptions import StageExecutionException
from cartoonmind.application.runtime.pipeline import IPipelineExecutor, PipelineStage

logger = structlog.get_logger()


class LangGraphPipelineExecutor(IPipelineExecutor):
    """Orchestrator runner linking the AIRuntime stages loop to LangGraph invokes."""

    def __init__(self, compiled_graph: Any) -> None:
        """Initializes with the compiled LangGraph workflow instance.

        Args:
            compiled_graph: Executable compiled LangGraph client.
        """
        self.compiled_graph = compiled_graph

    async def execute_stage(
        self,
        stage: PipelineStage,
        context: Any,
        state: Any,
    ) -> None:
        """Invokes the compiled graph nodes to execute the target stage.

        Args:
            stage: Current pipeline stage under execution.
            context: Active request immutable runtime context.
            state: Active request mutable runtime state tracker.
        """
        logger.info(
            "LangGraph pipeline executor triggering node execution",
            stage=stage,
            request_id=context.request_id.value,
        )

        # 1. Transform context and state parameters into GraphState payload format
        graph_payload = {
            "request_id": context.request_id.value,
            "correlation_id": context.correlation_id.value,
            "user_query": context.user_query,
            "context_data": {
                "conversation": context.conversation,
                "preferences": context.user_preferences,
                "developer_mode": context.developer_mode,
                "configuration_snapshot": context.configuration_snapshot,
            },
            "state_data": state.metadata.copy(),
            "errors": state.errors.copy(),
            "current_stage": str(stage),
        }

        # 2. Invoke compiled StateGraph engine using async execution hooks
        try:
            result = await self.compiled_graph.ainvoke(
                graph_payload,
                config={
                    "configurable": {
                        "thread_id": context.request_id.value,
                        "correlation_id": context.correlation_id.value,
                    }
                },
            )

            # 3. Synchronize outputs from graph state updates back to RuntimeState
            if result:
                state.metadata.update(result.get("state_data", {}))
                for err in result.get("errors", []):
                    if err not in state.errors:
                        state.errors.append(err)

        except Exception as e:
            logger.error(
                "LangGraph node invocation failed during stage execution",
                stage=stage,
                error=str(e),
            )
            raise StageExecutionException(
                stage_name=str(stage),
                message=str(e),
            ) from e
