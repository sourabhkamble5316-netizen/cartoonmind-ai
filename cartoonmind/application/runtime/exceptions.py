"""AI Runtime exceptions.

Defines standard exceptions representing failures during the request execution lifecycle
and pipeline stages orchestrations.
"""


class RuntimeException(Exception):
    """Base exception for all AI Runtime execution errors."""

    pass


class PipelineException(RuntimeException):
    """Exception raised when an orchestrator pipeline error occurs."""

    pass


class StageExecutionException(PipelineException):
    """Exception raised when execution fails inside a specific pipeline stage.

    Attributes:
        stage_name: Name of the failed execution stage.
        message: Standard error details.
    """

    def __init__(self, stage_name: str, message: str) -> None:
        self.stage_name = stage_name
        super().__init__(f"Failure executing stage '{stage_name}': {message}")


class RetryExceededException(PipelineException):
    """Exception raised when a stage exceeds its maximum allowed retry limit."""

    pass


class PipelineCancelledException(PipelineException):
    """Exception raised when execution is cancelled by context handles."""

    pass
