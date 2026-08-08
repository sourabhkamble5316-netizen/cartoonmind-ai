"""Chat endpoint router.

Exposes REST and Server-Sent Events (SSE) interfaces to execute the AI runtime.
"""

import asyncio
import json
from collections.abc import AsyncGenerator
from typing import Any

import structlog
from fastapi import APIRouter, Depends, Request
from fastapi.responses import StreamingResponse

from cartoonmind.application.interfaces.rate_limiter import IRateLimiter
from cartoonmind.application.runtime.events import (
    RuntimeCompleted,
    RuntimeEvent,
    StageCompleted,
    StageFailed,
    StageStarted,
)
from cartoonmind.application.runtime.runtime import AIRuntime
from cartoonmind.domain.models import (
    Conversation,
    ConversationMessage,
    ConversationRole,
    UserPreference,
)
from cartoonmind.interfaces.api.dependencies import get_ai_runtime, get_rate_limiter
from cartoonmind.interfaces.api.response_models import (
    ApiResponse,
    ChatRequest,
    ChatResponseData,
    CitationResponse,
)

router = APIRouter()
logger = structlog.get_logger()


@router.post("/chat", response_model=ApiResponse[ChatResponseData])
async def chat_endpoint(
    request: Request,
    payload: ChatRequest,
    runtime: AIRuntime = Depends(get_ai_runtime),
    rate_limiter: IRateLimiter = Depends(get_rate_limiter),
) -> Any:
    """Executes search and dialogue completions, returning structured answers.

    Supports Server-Sent Events (SSE) token chunks streaming when requested.
    """
    req_id = request.state.request_id
    corr_id = request.state.correlation_id

    # 1. Enforce optional Rate Limiting check
    quota_key = f"rate_limit:chat:{req_id}"
    allowed = await rate_limiter.is_allowed(quota_key, limit=10, window_seconds=60)
    if not allowed:
        envelope = ApiResponse[None](
            success=False,
            request_id=req_id,
            correlation_id=corr_id,
            errors=["Rate limit exceeded. Try again in a minute."],
        )
        from fastapi import HTTPException

        raise HTTPException(status_code=429, detail=envelope.model_dump())

    # 2. Map payload message history to domain Conversation structure
    domain_messages = []
    for msg in payload.history:
        role = (
            ConversationRole.USER
            if msg.role.lower() == "user"
            else ConversationRole.ASSISTANT
        )
        domain_messages.append(ConversationMessage(role=role, content=msg.content))

    # Append current user prompt
    domain_messages.append(
        ConversationMessage(role=ConversationRole.USER, content=payload.query)
    )

    conversation = Conversation(
        id=payload.conversation_id,
        messages=domain_messages,
    )

    preferences = UserPreference(
        favorite_channels=[],
    )

    if not payload.stream:
        # Non-streaming normal execution
        state = await runtime.run(
            query=payload.query,
            conversation=conversation,
            preferences=preferences,
        )

        if state.errors:
            envelope = ApiResponse[None](
                success=False,
                request_id=req_id,
                correlation_id=corr_id,
                errors=state.errors,
            )
            return envelope

        # Compile final GeneratorResult from state metadata
        gen_data = state.metadata.get("generator_result", {})
        answer_text = gen_data.get("answer", {}).get(
            "formatted_content", "No response synthesized."
        )
        citations_raw = gen_data.get("answer", {}).get("citations", [])

        citations = [
            CitationResponse(
                chunk_id=cit.get("chunk_id", ""),
                video_id=cit.get("video_id", ""),
                video_title=cit.get("video_title", ""),
                start_time_seconds=float(cit.get("start_time_seconds", 0.0)),
                text_snippet=cit.get("text_snippet", ""),
            )
            for cit in citations_raw
        ]

        # Read evaluation metrics
        eval_data = state.metadata.get("evaluation_result", {})
        retrieval_meta = state.metadata.get("retrieval_result", {})
        candidates_count = len(retrieval_meta.get("candidates", []))

        response_data = ChatResponseData(
            answer=answer_text,
            citations=citations,
            evaluation_metrics=eval_data.get("scores", {}),
        )

        provider_used = getattr(
            request.app.state.container.model_gateway,
            "last_provider_used",
            "GoogleProvider",
        )

        return ApiResponse[ChatResponseData](
            success=True,
            request_id=req_id,
            correlation_id=corr_id,
            data=response_data,
            metadata={
                "duration_seconds": state.duration_seconds,
                "latency_seconds": state.duration_seconds,
                "current_stage": str(state.current_stage),
                "provider_used": provider_used,
                "chunk_count": len(citations) if citations else candidates_count,
                "retrieval_metrics": {
                    "retrieved_chunks": candidates_count,
                    "candidates_evaluated": candidates_count,
                },
            },
        )

    # SSE Streaming mode execution using async generator
    async def sse_event_generator() -> AsyncGenerator[str]:
        queue: asyncio.Queue[RuntimeEvent] = asyncio.Queue()

        async def event_handler(event: RuntimeEvent) -> None:
            await queue.put(event)

        runtime.register_event_listener(event_handler)

        # Run pipeline in separate task
        run_task = asyncio.create_task(
            runtime.run(
                query=payload.query,
                conversation=conversation,
                preferences=preferences,
            )
        )

        try:
            while not run_task.done() or not queue.empty():
                try:
                    # Non-blocking fetch of events with quick timeouts to
                    # poll run_task status
                    event = await asyncio.wait_for(queue.get(), timeout=0.1)

                    # Stream specific pipeline stage changes to client
                    event_type = "unknown"
                    event_data: dict[str, Any] = {}

                    if isinstance(event, StageStarted):
                        event_type = "stage_started"
                        event_data = {"stage": str(event.stage)}
                    elif isinstance(event, StageCompleted):
                        event_type = "stage_completed"
                        event_data = {
                            "stage": str(event.stage),
                            "duration": event.duration_seconds,
                        }
                    elif isinstance(event, StageFailed):
                        event_type = "stage_failed"
                        event_data = {
                            "stage": str(event.stage),
                            "error": event.error_message,
                        }
                    elif isinstance(event, RuntimeCompleted):
                        event_type = "runtime_completed"

                    yield f"event: {event_type}\ndata: {json.dumps(event_data)}\n\n"

                except TimeoutError:
                    continue

            # Wait for execution run task to yield final state
            state = await run_task

            # Stream generated tokens (simulating typewriter effect for existing nodes)
            gen_data = state.metadata.get("generator_result", {})
            answer_text = gen_data.get("answer", {}).get(
                "formatted_content", "No response synthesized."
            )
            citations_raw = gen_data.get("answer", {}).get("citations", [])

            citations = [
                CitationResponse(
                    chunk_id=cit.get("chunk_id", ""),
                    video_id=cit.get("video_id", ""),
                    video_title=cit.get("video_title", ""),
                    start_time_seconds=float(cit.get("start_time_seconds", 0.0)),
                    text_snippet=cit.get("text_snippet", ""),
                )
                for cit in citations_raw
            ]

            words = answer_text.split(" ")
            for idx, word in enumerate(words):
                space = " " if idx < len(words) - 1 else ""
                token_data = {"token": word + space}
                yield f"event: token\ndata: {json.dumps(token_data)}\n\n"
                await asyncio.sleep(0.01)  # Flush immediately with short delay

            # Final completed payload message containing final unified model
            # answer and citations
            final_data = {
                "answer": answer_text,
                "citations": [c.model_dump() for c in citations],
                "evaluation_metrics": state.metadata.get("evaluation_result", {}).get(
                    "scores", {}
                ),
            }
            yield f"event: final_result\ndata: {json.dumps(final_data)}\n\n"

        except asyncio.CancelledError:
            logger.warning(
                "Client connection disconnected. Cancelling active runtime execution.",
                request_id=req_id,
            )
            runtime.cancel()
            raise
        finally:
            if hasattr(runtime, "_listeners") and event_handler in runtime._listeners:
                runtime._listeners.remove(event_handler)

    return StreamingResponse(
        sse_event_generator(),
        media_type="text/event-stream",
    )
