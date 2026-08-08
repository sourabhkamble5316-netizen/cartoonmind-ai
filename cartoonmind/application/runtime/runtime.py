"""AI Runtime Core Manager.

Implements AIRuntime to orchestrate context generation, event timelines,
stage execution retries, and lifecycle timing metrics.
"""

import asyncio
import uuid
from collections.abc import Awaitable, Callable
from datetime import datetime
from typing import Any

import structlog

from cartoonmind.application.common.tracing import correlation_id_var, request_id_var
from cartoonmind.application.runtime.context import RuntimeContext
from cartoonmind.application.runtime.events import (
    RuntimeCancelled,
    RuntimeCompleted,
    RuntimeErrorEvent,
    RuntimeEvent,
    RuntimeStarted,
    StageCompleted,
    StageFailed,
    StageStarted,
)
from cartoonmind.application.runtime.exceptions import (
    PipelineCancelledException,
    RetryExceededException,
)
from cartoonmind.application.runtime.pipeline import IPipelineExecutor, PipelineStage
from cartoonmind.application.runtime.state import RuntimeState
from cartoonmind.domain.models import (
    AgentStatus,
    Conversation,
    CorrelationId,
    RequestId,
    UserPreference,
)

logger = structlog.get_logger()

# Define event handler callbacks signature
EventHandler = Callable[[RuntimeEvent], Awaitable[None]]


class AIRuntime:
    """Central orchestration driver for the AI query processing pipelines."""

    def __init__(self, executor: IPipelineExecutor) -> None:
        """Initializes the runtime manager with a pipeline execution adapter.

        Args:
            executor: The pipeline executor port.
        """
        self.executor = executor
        self._listeners: list[EventHandler] = []
        self._is_cancelled = False
        self._initialized = False

    def register_event_listener(self, handler: EventHandler) -> None:
        """Registers a lifecycle event callback listener.

        Args:
            handler: Callable event handler callback.
        """
        self._listeners.append(handler)

    async def _emit_event(self, event: RuntimeEvent) -> None:
        """Asynchronously dispatches event to registered handlers.

        Args:
            event: Lifecycle event record.
        """
        for listener in self._listeners:
            try:
                await listener(event)
            except Exception as e:
                logger.error(
                    "Event listener callback execution failed",
                    error=str(e),
                )

    def initialize(self) -> None:
        """Sets internal execution readiness states."""
        self._is_cancelled = False
        self._initialized = True
        logger.info("AIRuntime successfully initialized.")

    def shutdown(self) -> None:
        """Resets readiness states on shutdown."""
        self._initialized = False
        logger.info("AIRuntime successfully shutdown.")

    def cancel(self) -> None:
        """Triggers execution cancellation flag."""
        self._is_cancelled = True
        logger.warning("AIRuntime cancellation flag triggered.")

    async def run(
        self,
        query: str,
        conversation: Conversation,
        preferences: UserPreference,
        developer_mode: bool = False,
        config_snapshot: dict[str, Any] | None = None,
        request_metadata: dict[str, Any] | None = None,
    ) -> RuntimeState:
        """Orchestrates query request processing through all pipeline stages.

        Accepts parameters, starts execution timing, compiles contexts/states,
        manages stage-level retries, and catches faults.

        Args:
            query: Input prompt text search query.
            conversation: Active session conversation thread.
            preferences: User search preferences.
            developer_mode: If True, executes debugging traces.
            config_snapshot: Optional snapshot overrides of current configurations.
            request_metadata: Optional logging metadata dictionary parameters.

        Returns:
            RuntimeState: Post-execution tracked status variables state.
        """
        if not self._initialized:
            self.initialize()

        # 1. Generate request correlation tokens
        req_uuid = str(uuid.uuid4())
        corr_uuid = str(uuid.uuid4())

        request_id = RequestId(value=req_uuid)
        correlation_id = CorrelationId(value=corr_uuid)

        token_req = request_id_var.set(req_uuid)
        token_corr = correlation_id_var.set(corr_uuid)

        try:
            # 2. Build Context and State
            context = RuntimeContext(
                request_id=request_id,
                correlation_id=correlation_id,
                user_query=query,
                conversation=conversation,
                user_preferences=preferences,
                developer_mode=developer_mode,
                configuration_snapshot=config_snapshot or {},
                request_metadata=request_metadata or {},
            )

            state = RuntimeState(
                current_stage=PipelineStage.INITIALIZE,
                status=AgentStatus.RUNNING,
                started_at=datetime.utcnow(),
            )

            # 3. Emit start notification event
            await self._emit_event(
                RuntimeStarted(
                    request_id=request_id,
                    correlation_id=correlation_id,
                    query=query,
                )
            )

            stages = [
                PipelineStage.INITIALIZE,
                PipelineStage.INPUT_GUARDRAILS,
                PipelineStage.LOAD_MEMORY,
                PipelineStage.PLAN,
                PipelineStage.RETRIEVE,
                PipelineStage.RERANK,
                PipelineStage.GENERATE,
                PipelineStage.OUTPUT_GUARDRAILS,
                PipelineStage.EVALUATE,
                PipelineStage.FINALIZE,
            ]

            try:
                for stage in stages:
                    # Validate cancellation request before executing stage
                    if self._is_cancelled:
                        raise PipelineCancelledException(
                            "Request execution was cancelled."
                        )

                    # Transition tracking metadata
                    state.transition_to(stage)

                    await self._emit_event(
                        StageStarted(
                            request_id=request_id,
                            correlation_id=correlation_id,
                            stage=stage,
                        )
                    )

                    stage_start_time = datetime.utcnow()
                    max_retries = int(
                        context.configuration_snapshot.get("max_retries", 3)
                    )
                    retry_count = 0

                    while True:
                        try:
                            await self.executor.execute_stage(stage, context, state)
                            break
                        except Exception as e:
                            # Direct bypass cancellations
                            if isinstance(e, PipelineCancelledException):
                                raise

                            retry_count += 1
                            logger.warning(
                                "Pipeline stage failed, attempting retry",
                                stage=stage,
                                attempt=retry_count,
                                max_retries=max_retries,
                                error=str(e),
                            )

                            if retry_count >= max_retries:
                                stage_duration = (
                                    datetime.utcnow() - stage_start_time
                                ).total_seconds()
                                await self._emit_event(
                                    StageFailed(
                                        request_id=request_id,
                                        correlation_id=correlation_id,
                                        stage=stage,
                                        error_message=str(e),
                                        duration_seconds=stage_duration,
                                    )
                                )
                                raise RetryExceededException(
                                    f"Stage '{stage}' failed "
                                    f"after {max_retries} attempts."
                                ) from e

                            # Exponential backoff delay execution
                            await asyncio.sleep(0.1 * (2 ** (retry_count - 1)))

                    stage_duration = (
                        datetime.utcnow() - stage_start_time
                    ).total_seconds()
                    await self._emit_event(
                        StageCompleted(
                            request_id=request_id,
                            correlation_id=correlation_id,
                            stage=stage,
                            duration_seconds=stage_duration,
                        )
                    )

                # Complete trace pipeline
                state.complete()
                await self._emit_event(
                    RuntimeCompleted(
                        request_id=request_id,
                        correlation_id=correlation_id,
                        total_duration_seconds=state.duration_seconds,
                    )
                )

            except PipelineCancelledException as e:
                state.fail(str(e))
                await self._emit_event(
                    RuntimeCancelled(
                        request_id=request_id,
                        correlation_id=correlation_id,
                        reason=str(e),
                        total_duration_seconds=state.duration_seconds,
                    )
                )
            except Exception as e:
                state.fail(str(e))
                await self._emit_event(
                    RuntimeErrorEvent(
                        request_id=request_id,
                        correlation_id=correlation_id,
                        error_message=str(e),
                        total_duration_seconds=state.duration_seconds,
                    )
                )
        finally:
            request_id_var.reset(token_req)
            correlation_id_var.reset(token_corr)

        return state


class RuntimeContextRef:
    """Mock handle mapping references during module evaluations."""

    pass
