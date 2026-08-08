"""Summarizer System Prompt.

Exposes prompt constants and builder functions for chat summaries generation.
"""

from typing import Any

SUMMARIZER_SYSTEM_PROMPT = """You are the Conversation Summarizer Agent
for CartoonMind AI.
Generate a concise summary of the conversation history, retaining key topics.
"""


def build_summarizer_prompt(
    conversation_history: list[Any] | None = None,
    retrieved_context: list[Any] | None = None,
    user_preferences: dict[str, Any] | None = None,
    runtime_config: dict[str, Any] | None = None,
    memory: dict[str, Any] | None = None,
) -> str:
    """Constructs the summarizer system prompt with context overrides.

    Args:
        conversation_history: Optional chat history messages.
        retrieved_context: Optional context list.
        user_preferences: Optional custom user settings.
        runtime_config: Optional execution params.
        memory: Optional session context summary.

    Returns:
        str: Summarization guidelines.
    """
    return SUMMARIZER_SYSTEM_PROMPT
