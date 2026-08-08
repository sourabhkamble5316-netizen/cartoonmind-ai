"""Evaluation System Prompt.

Exposes prompt constants and builder functions for the RAG evaluation subsystem.
"""

from typing import Any

EVALUATION_SYSTEM_PROMPT = """You are the Quality Evaluation Agent for CartoonMind AI.
Evaluate system answers for faithfulness to context, answer relevance,
and factual correctness.
"""


def build_evaluation_prompt(
    conversation_history: list[Any] | None = None,
    retrieved_context: list[Any] | None = None,
    user_preferences: dict[str, Any] | None = None,
    runtime_config: dict[str, Any] | None = None,
    memory: dict[str, Any] | None = None,
) -> str:
    """Constructs the evaluation system prompt with context variables.

    Args:
        conversation_history: Optional chat history messages.
        retrieved_context: Optional context list.
        user_preferences: Optional custom user settings.
        runtime_config: Optional execution params.
        memory: Optional session context summary.

    Returns:
        str: Quality metrics grading instructions.
    """
    return EVALUATION_SYSTEM_PROMPT
