"""LangGraph State definitions.

Defines the GraphState structure used to share context data across nodes.
"""

from typing import Any, TypedDict


class GraphState(TypedDict):
    """Typed dictionary representing the shared state across LangGraph nodes."""

    request_id: str
    correlation_id: str
    user_query: str
    context_data: dict[str, Any]
    state_data: dict[str, Any]
    errors: list[str]
    current_stage: str
