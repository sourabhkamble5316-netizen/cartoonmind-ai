"""Generator System Prompt.

Exposes prompt constants and builder functions for the response generation subsystem.
"""

from typing import Any

GENERATOR_SYSTEM_PROMPT = """You are the Lead Generator Agent for CartoonMind AI.
Using the retrieved cartoon metadata and transcript context, answer
the user's question clearly.
"""


def build_generator_prompt(
    conversation_history: list[Any] | None = None,
    retrieved_context: list[Any] | None = None,
    user_preferences: dict[str, Any] | None = None,
    runtime_config: dict[str, Any] | None = None,
    memory: dict[str, Any] | None = None,
) -> str:
    """Constructs the generator system prompt with dynamic context variables.

    Args:
        conversation_history: Optional chat history messages.
        retrieved_context: Optional retrieved context chunks list.
        user_preferences: Optional custom user settings.
        runtime_config: Optional execution params.
        memory: Optional session context summary.

    Returns:
        str: Response generation instructions.
    """
    return GENERATOR_SYSTEM_PROMPT
