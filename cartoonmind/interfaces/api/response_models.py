"""FastAPI API Request and Response envelope schemas.

Defines the standard API response structure and router-specific payloads
with rich OpenAPI example values.
"""

from typing import Any

from pydantic import BaseModel, Field


class ApiResponse[T](BaseModel):
    """Standardized production API response envelope."""

    success: bool = Field(
        ..., description="Flag indicating if the call was successful."
    )
    request_id: str = Field(
        ..., description="Unique Request Identifier tracking execution."
    )
    correlation_id: str = Field(
        ..., description="Unique correlation token mapping end-to-end logs."
    )
    data: T | None = Field(default=None, description="Actual payload data.")
    metadata: dict[str, Any] = Field(
        default_factory=dict, description="Observations metadata metrics."
    )
    errors: list[str] = Field(
        default_factory=list, description="List of error explanations."
    )


# Routers Chat payloads
class ChatMessagePayload(BaseModel):
    """Dialogue turn message."""

    role: str = Field(
        ...,
        examples=["user", "assistant"],
        description="Role of message sender.",
    )
    content: str = Field(
        ...,
        examples=["Tell me about Mickey Mouse in retro cartoons."],
        description="Content text of message.",
    )


class ChatRequest(BaseModel):
    """Payload initiating a new chat session dialogue turn."""

    query: str = Field(
        ...,
        min_length=1,
        examples=["How many episodes does Mickey Mouse appear in?"],
    )
    conversation_id: str = Field(
        default="session_default_123",
        examples=["session_mickey_456"],
        description="Active chat history correlation key.",
    )
    history: list[ChatMessagePayload] = Field(
        default_factory=list, description="Past conversation dialogue turns."
    )
    stream: bool = Field(
        default=False, description="Enable Server-Sent Events (SSE) streaming."
    )


class CitationResponse(BaseModel):
    """Transcript citation segment mapping video source context."""

    chunk_id: str = Field(..., examples=["chunk_abc_123"])
    video_id: str = Field(..., examples=["video_mickey_456"])
    video_title: str = Field(..., examples=["Mickey Mouse Steamboat Willie"])
    start_time_seconds: float = Field(..., examples=[22.5])
    text_snippet: str = Field(..., examples=["Mickey whistle controls the boat..."])


class ChatResponseData(BaseModel):
    """Output answer returned by chat router."""

    answer: str = Field(..., examples=["Mickey Mouse appears in over 130 cartoons..."])
    citations: list[CitationResponse] = Field(default_factory=list)
    evaluation_metrics: dict[str, Any] = Field(
        default_factory=dict,
        examples=[
            {
                "faithfulness": 0.95,
                "answer_relevance": 0.92,
                "context_precision": 0.88,
            }
        ],
    )


# Routers Search payloads
class SearchRequest(BaseModel):
    """Search request criteria payload."""

    query: str = Field(
        ...,
        min_length=1,
        examples=["Steamboat Willie whistle scene"],
    )
    views_min: int | None = Field(default=None, ge=0)
    views_max: int | None = Field(default=None, ge=0)
    duration_min_seconds: int | None = Field(default=None, ge=0)
    duration_max_seconds: int | None = Field(default=None, ge=0)
    channel_id: str | None = Field(default=None, min_length=1)
    cartoon_name: str | None = Field(default=None, min_length=1)
    top_k: int = Field(default=5, ge=1, le=50)


class SearchResultItem(BaseModel):
    """A single semantic search hit."""

    video_id: str = Field(..., examples=["video_mickey_456"])
    video_title: str = Field(..., examples=["Mickey Mouse Steamboat Willie"])
    chunk_id: str = Field(..., examples=["chunk_abc_123"])
    text_snippet: str = Field(..., examples=["Mickey whistle controls the boat..."])
    start_seconds: float = Field(..., examples=[22.5])
    end_seconds: float = Field(..., examples=[32.5])
    score: float = Field(..., examples=[0.89])


# Routers Ingest payloads
class IngestRequest(BaseModel):
    """Payload to trigger asynchronous video ingestion."""

    youtube_url: str = Field(
        ...,
        min_length=1,
        examples=["https://www.youtube.com/watch?v=r9PEeJnbTGA"],
    )
    namespace: str = Field(default="", examples=[""])
    collection_version: str = Field(default="v1", examples=["v1"])


class IngestResponseData(BaseModel):
    """Status details returned immediately upon job submission."""

    job_id: str = Field(..., examples=["job_789_uuid"])
    state: str = Field(..., examples=["PENDING"])


# Routers Admin payloads
class SwitchVersionRequest(BaseModel):
    """Payload to promote a versioned collection alias."""

    version: str = Field(..., examples=["v2"])
