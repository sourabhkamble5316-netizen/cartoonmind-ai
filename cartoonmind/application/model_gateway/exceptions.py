"""Model Gateway Exceptions.

Defines standard exception objects representing Model Gateway failures.
"""


class ModelGatewayException(Exception):
    """Base exception for all Model Gateway operation failures."""

    pass


class RateLimitExceededException(ModelGatewayException):
    """Exception raised when API request rates or token limits are exceeded."""

    pass


class ProviderUnavailableException(ModelGatewayException):
    """Exception raised when target LLM providers cannot be reached."""

    pass


class ResponseValidationException(ModelGatewayException):
    """Exception raised when LLM outputs fail format validations."""

    pass


class TokenLimitExceededException(ModelGatewayException):
    """Exception raised when context lengths exceed model capacity boundaries."""

    pass
