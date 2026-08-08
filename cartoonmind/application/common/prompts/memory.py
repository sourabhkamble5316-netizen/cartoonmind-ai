"""Memory System Prompt.

Exposes prompt constants and builder functions for the Memory Node subsystem.
"""

from typing import Any

MEMORY_SYSTEM_PROMPT = """You are the Memory Management Agent for CartoonMind AI.
Analyze the conversation timeline and summarize the core user
preferences and cartoon topics discussed.
"""


def build_memory_prompt(
    conversation_history: list[Any] | None = None,
    retrieved_context: list[Any] | None = None,
    user_preferences: dict[str, Any] | None = None,
    runtime_config: dict[str, Any] | None = None,
    memory: dict[str, Any] | None = None,
) -> str:
    """Constructs the memory aggregation system prompt with context variables.

    Args:
        conversation_history: Optional chat history messages.
        retrieved_context: Optional context list.
        user_preferences: Optional custom user settings.
        runtime_config: Optional execution params.
        memory: Optional session context summary.

    Returns:
        str: Memory processing instructions.
    """
    return MEMORY_SYSTEM_PROMPT
