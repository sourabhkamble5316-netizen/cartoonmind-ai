"""AI Runtime Pipeline stages.

Defines execution pipeline stages enums and the abstract executor interface.
"""

from abc import ABC, abstractmethod
from enum import StrEnum
from typing import Any, ForwardRef

# Avoid circular imports since RuntimeContext/RuntimeState import PipelineStage
RuntimeContextRef = ForwardRef("RuntimeContext")
RuntimeStateRef = ForwardRef("RuntimeState")


class PipelineStage(StrEnum):
    """Execution stages of the CartoonMind AI pipeline lifecycle."""

    INITIALIZE = "initialize"
    INPUT_GUARDRAILS = "input_guardrails"
    LOAD_MEMORY = "load_memory"
    PLAN = "plan"
    RETRIEVE = "retrieve"
    RERANK = "rerank"
    GENERATE = "generate"
    OUTPUT_GUARDRAILS = "output_guardrails"
    EVALUATE = "evaluate"
    FINALIZE = "finalize"


class IPipelineExecutor(ABC):
    """Abstract interface contract representing pipeline execution drivers.

    Concrete implementations manage executing specific steps inside LangGraph
    or custom graph scripts.
    """

    @abstractmethod
    async def execute_stage(
        self,
        stage: PipelineStage,
        context: Any,  # Typed as Any to avoid strict circular imports during setup
        state: Any,
    ) -> None:
        """Executes processing tasks matching the target stage.

        Args:
            stage: Current pipeline lifecycle execution stage.
            context: Active request execution context settings.
            state: Active mutable runtime state tracking data.

        Raises:
            StageExecutionException: When processing logic inside the stage fails.
            PipelineCancelledException: When cancellation requests are flagged.
        """
        pass
