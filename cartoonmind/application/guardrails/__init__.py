"""Safety Guardrails Node Subsystem Package.

Exposes safety moderators, filters, cache layers, and policies.
"""

from cartoonmind.application.guardrails.exceptions import (
    GuardrailException,
    ModerationError,
    SafetyViolationError,
    TopicValidationError,
)
from cartoonmind.application.guardrails.guardrails_cache import (
    IGuardrailCache,
    MemoryGuardrailCache,
)
from cartoonmind.application.guardrails.guardrails_manager import GuardrailManager
from cartoonmind.application.guardrails.guardrails_models import (
    GuardrailContext,
    GuardrailMetadata,
    GuardrailRequest,
    GuardrailResult,
    GuardrailStatistics,
    ModerationResult,
    SafetyEvaluation,
    TopicCheck,
)
from cartoonmind.application.guardrails.guardrails_pipeline import GuardrailPipeline
from cartoonmind.application.guardrails.guardrails_policy import (
    GuardrailsPolicy,
    SafetyPolicy,
    TopicPolicy,
)
from cartoonmind.application.guardrails.guardrails_service import GuardrailService
from cartoonmind.application.guardrails.input_moderator import InputModerator
from cartoonmind.application.guardrails.output_moderator import OutputModerator
from cartoonmind.application.guardrails.topic_filter import TopicFilter

__all__ = [
    # Core Services & Coordinators
    "GuardrailService",
    "GuardrailManager",
    "GuardrailPipeline",
    # Safety Checkers & Filters
    "InputModerator",
    "OutputModerator",
    "TopicFilter",
    # Cache & Policies
    "IGuardrailCache",
    "MemoryGuardrailCache",
    "GuardrailsPolicy",
    "SafetyPolicy",
    "TopicPolicy",
    # Models
    "GuardrailRequest",
    "GuardrailContext",
    "SafetyEvaluation",
    "TopicCheck",
    "ModerationResult",
    "GuardrailStatistics",
    "GuardrailMetadata",
    "GuardrailResult",
    # Exceptions
    "GuardrailException",
    "SafetyViolationError",
    "TopicValidationError",
    "ModerationError",
]
"""Mock handle mapping references during module evaluations."""


class GuardrailServiceRef:
    pass
