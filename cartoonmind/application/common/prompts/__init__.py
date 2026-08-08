"""Prompts Central Registry Package.

Consolidates and exposes system instruction prompt constants and builder functions.
"""

from cartoonmind.application.common.prompts.evaluation import (
    EVALUATION_SYSTEM_PROMPT,
    build_evaluation_prompt,
)
from cartoonmind.application.common.prompts.generator import (
    GENERATOR_SYSTEM_PROMPT,
    build_generator_prompt,
)
from cartoonmind.application.common.prompts.guardrails import (
    GUARDRAILS_SYSTEM_PROMPT,
    build_guardrail_prompt,
)
from cartoonmind.application.common.prompts.memory import (
    MEMORY_SYSTEM_PROMPT,
    build_memory_prompt,
)
from cartoonmind.application.common.prompts.planner import (
    PLANNER_SYSTEM_PROMPT,
    build_planner_prompt,
)
from cartoonmind.application.common.prompts.query_rewriter import (
    QUERY_REWRITER_SYSTEM_PROMPT,
    build_query_rewriter_prompt,
)
from cartoonmind.application.common.prompts.summarizer import (
    SUMMARIZER_SYSTEM_PROMPT,
    build_summarizer_prompt,
)
from cartoonmind.application.common.prompts.system import (
    SYSTEM_SYSTEM_PROMPT,
    build_system_prompt,
)

__all__ = [
    # Constants
    "PLANNER_SYSTEM_PROMPT",
    "GENERATOR_SYSTEM_PROMPT",
    "MEMORY_SYSTEM_PROMPT",
    "GUARDRAILS_SYSTEM_PROMPT",
    "EVALUATION_SYSTEM_PROMPT",
    "QUERY_REWRITER_SYSTEM_PROMPT",
    "SUMMARIZER_SYSTEM_PROMPT",
    "SYSTEM_SYSTEM_PROMPT",
    # Builders
    "build_planner_prompt",
    "build_generator_prompt",
    "build_memory_prompt",
    "build_guardrail_prompt",
    "build_evaluation_prompt",
    "build_query_rewriter_prompt",
    "build_summarizer_prompt",
    "build_system_prompt",
]
