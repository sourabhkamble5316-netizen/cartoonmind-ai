"""Query Rewriter System Prompt.

Exposes prompt constants and builder functions for rewriting queries.
"""

from typing import Any

QUERY_REWRITER_SYSTEM_PROMPT = """You are the Search Query Rewriter Agent
for CartoonMind AI.
Expand query terms and remove conversational filler to optimize
matching indexes.
"""


def build_query_rewriter_prompt(
    conversation_history: list[Any] | None = None,
    retrieved_context: list[Any] | None = None,
    user_preferences: dict[str, Any] | None = None,
    runtime_config: dict[str, Any] | None = None,
    memory: dict[str, Any] | None = None,
) -> str:
    """Constructs the rewriter system prompt with context variables.

    Args:
        conversation_history: Optional chat history messages.
        retrieved_context: Optional context list.
        user_preferences: Optional custom user settings.
        runtime_config: Optional execution params.
        memory: Optional session context summary.

    Returns:
        str: Rewriting guidelines.
    """
    return QUERY_REWRITER_SYSTEM_PROMPT
