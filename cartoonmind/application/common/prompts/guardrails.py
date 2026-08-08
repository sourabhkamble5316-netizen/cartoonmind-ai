"""Guardrails System Prompt.

Exposes prompt constants and builder functions for the Guardrail Service subsystem.
"""

from typing import Any

GUARDRAILS_SYSTEM_PROMPT = """You are the Safety Guardrail Agent for CartoonMind AI.
Verify that inputs and answers do not contain toxic, unsafe, or
non-cartoon related content.
"""


def build_guardrail_prompt(
    conversation_history: list[Any] | None = None,
    retrieved_context: list[Any] | None = None,
    user_preferences: dict[str, Any] | None = None,
    runtime_config: dict[str, Any] | None = None,
    memory: dict[str, Any] | None = None,
) -> str:
    """Constructs the guardrails system prompt with context overrides.

    Args:
        conversation_history: Optional chat history messages.
        retrieved_context: Optional context list.
        user_preferences: Optional custom user settings.
        runtime_config: Optional execution params.
        memory: Optional session context summary.

    Returns:
        str: Guardrail verification instructions.
    """
    return GUARDRAILS_SYSTEM_PROMPT
