"""System System Prompt.

Exposes prompt constants and builder functions for overall system instruction sets.
"""

from typing import Any

SYSTEM_SYSTEM_PROMPT = """You are CartoonMind AI, a conversational discovery
engine for YouTube cartoon videos.
Maintain helpfulness, family-friendly tones, and focus answers on retrieved
cartoon segments context.
"""


def build_system_prompt(
    conversation_history: list[Any] | None = None,
    retrieved_context: list[Any] | None = None,
    user_preferences: dict[str, Any] | None = None,
    runtime_config: dict[str, Any] | None = None,
    memory: dict[str, Any] | None = None,
) -> str:
    """Constructs the system system prompt with context overrides.

    Args:
        conversation_history: Optional chat history messages.
        retrieved_context: Optional context list.
        user_preferences: Optional custom user settings.
        runtime_config: Optional execution params.
        memory: Optional session context summary.

    Returns:
        str: Main system guidelines instructions.
    """
    return SYSTEM_SYSTEM_PROMPT
