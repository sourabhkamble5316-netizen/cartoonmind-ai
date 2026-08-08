"""Generator Subsystem Exceptions.

Defines custom exception classes representing failures inside the Response
Generator layer.
"""


class GeneratorException(Exception):
    """Base exception for all generator subsystem failures."""

    pass


class PromptBuildError(GeneratorException):
    """Exception raised when prompt builder compilation fails."""

    pass


class ValidationError(GeneratorException):
    """Exception raised when LLM generated output fails safety or syntax checks."""

    pass


class CitationError(GeneratorException):
    """Exception raised when mapping document citations fails."""

    pass
