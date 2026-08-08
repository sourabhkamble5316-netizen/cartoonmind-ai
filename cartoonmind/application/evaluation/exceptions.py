"""Evaluation Subsystem Exceptions.

Defines custom exception classes representing metric calculation and
benchmarking failures.
"""


class EvaluationException(Exception):
    """Base exception for all evaluation subsystem failures."""

    pass


class MetricCalculationError(EvaluationException):
    """Exception raised when calculating evaluation metrics fails."""

    pass


class ScoreValidationError(EvaluationException):
    """Exception raised when metric scores violate constraint boundaries."""

    pass


class BenchmarkError(EvaluationException):
    """Exception raised when running benchmark regression checks fails."""

    pass
