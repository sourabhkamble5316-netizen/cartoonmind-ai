"""Abstract Background Job Manager Interface (Port).

Defines the contract for queueing long-running asynchronous tasks (like ingestion).
"""

from abc import ABC, abstractmethod
from collections.abc import Awaitable, Callable
from typing import Any

from pydantic import BaseModel, Field


class JobStatus(BaseModel):
    """Execution status and metrics representing a background task."""

    job_id: str = Field(min_length=1)
    state: str = Field(min_length=1)  # PENDING, RUNNING, COMPLETED, FAILED
    progress_percentage: float = Field(default=0.0, ge=0.0, le=100.0)
    current_stage: str = Field(default="queued")
    started_at: str
    updated_at: str
    completed_at: str | None = Field(default=None)
    duration: float = Field(default=0.0, ge=0.0)
    error_message: str | None = Field(default=None)


class IBackgroundJobManager(ABC):
    """Abstract port for asynchronous background jobs queues."""

    @abstractmethod
    async def submit_job(
        self,
        func: Callable[..., Awaitable[None]],
        *args: Any,
        **kwargs: Any,
    ) -> str:
        """Schedules a task to execute asynchronously in the background.

        Args:
            func: The async function to execute.
            args: Target positional arguments.
            kwargs: Target keyword arguments.

        Returns:
            str: Generated unique job identifier.
        """
        pass

    @abstractmethod
    async def get_job_status(self, job_id: str) -> JobStatus | None:
        """Retrieves current job status.

        Args:
            job_id: Target job identifier string.

        Returns:
            JobStatus: Matches details, or None if missing.
        """
        pass

    @abstractmethod
    async def update_job_status(self, job_id: str, **kwargs: Any) -> None:
        """Updates parameters of a running job.

        Args:
            job_id: Target job identifier string.
            kwargs: Fields to update.
        """
        pass

    @abstractmethod
    async def cancel_all_jobs(self) -> None:
        """Gracefully cancels all active jobs."""
        pass

    @abstractmethod
    async def cancel_job(self, job_id: str) -> bool:
        """Cancels a single running background job.

        Args:
            job_id: Target job identifier string.

        Returns:
            bool: True if job was found and cancelled, False otherwise.
        """
        pass
