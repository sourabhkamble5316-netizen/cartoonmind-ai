"""Guardrails Subsystem Exceptions.

Defines custom exception classes representing safety moderation and topic
filtering failures.
"""


class GuardrailException(Exception):
    """Base exception for all safety guardrail failures."""

    pass


class SafetyViolationError(GuardrailException):
    """Exception raised when input or output text triggers safety blocks."""

    pass


class TopicValidationError(GuardrailException):
    """Exception raised when user queries belong to out-of-scope non-cartoon topics."""

    pass


class ModerationError(GuardrailException):
    """Exception raised when safety moderation evaluation fail checks."""

    pass
