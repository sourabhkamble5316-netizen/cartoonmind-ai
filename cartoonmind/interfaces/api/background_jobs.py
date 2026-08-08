"""FastAPI / Asyncio Background Job Manager implementation.

Runs async tasks in-process on the current event loop and caches job metrics.
"""

import asyncio
import uuid
from collections.abc import Awaitable, Callable
from datetime import datetime
from typing import Any

import structlog

from cartoonmind.application.interfaces.background_jobs import (
    IBackgroundJobManager,
    JobStatus,
)

logger = structlog.get_logger()


class FastAPIBackgroundJobManager(IBackgroundJobManager):
    """Event-loop backed background job manager tracking thread-safe task states."""

    def __init__(self) -> None:
        """Initializes memory status storage registries."""
        self._jobs: dict[str, JobStatus] = {}
        self._active_tasks: dict[str, asyncio.Task[None]] = {}

    async def submit_job(
        self,
        func: Callable[..., Awaitable[None]],
        *args: Any,
        **kwargs: Any,
    ) -> str:
        """Schedules job execution on the active event loop.

        Args:
            func: Async target executor routine.
            args: Target positional arguments.
            kwargs: Target keyword arguments.

        Returns:
            str: Generated unique job ID.
        """
        job_id = str(uuid.uuid4())
        now = datetime.utcnow().isoformat()

        status = JobStatus(
            job_id=job_id,
            state="PENDING",
            progress_percentage=0.0,
            current_stage="queued",
            started_at=now,
            updated_at=now,
        )
        self._jobs[job_id] = status

        # Schedule execution wrapper
        task = asyncio.create_task(self._run_job_wrapper(job_id, func, *args, **kwargs))
        self._active_tasks[job_id] = task

        logger.info("Background job submitted successfully", job_id=job_id)
        return job_id

    async def get_job_status(self, job_id: str) -> JobStatus | None:
        """Retrieves job status from dictionary."""
        return self._jobs.get(job_id)

    async def update_job_status(self, job_id: str, **kwargs: Any) -> None:
        """Updates parameters of a running job."""
        status = self._jobs.get(job_id)
        if not status:
            return

        now = datetime.utcnow().isoformat()
        updated_dict = status.model_dump()
        updated_dict.update(kwargs)
        updated_dict["updated_at"] = now

        # Recalculate duration if started
        try:
            started = datetime.fromisoformat(status.started_at)
            updated_dict["duration"] = (datetime.utcnow() - started).total_seconds()
        except Exception:
            pass

        self._jobs[job_id] = JobStatus.model_validate(updated_dict)

    async def cancel_all_jobs(self) -> None:
        """Gracefully cancels all active tasks on shutdown."""
        logger.info(
            "Cancelling all running background jobs...",
            active_count=len(self._active_tasks),
        )
        for job_id, task in list(self._active_tasks.items()):
            if not task.done():
                task.cancel()
                await self.update_job_status(
                    job_id,
                    state="FAILED",
                    current_stage="cancelled",
                    error_message="Job was cancelled during system shutdown.",
                )
        self._active_tasks.clear()

    async def cancel_job(self, job_id: str) -> bool:
        """Cancels a single running task by job_id."""
        task = self._active_tasks.get(job_id)
        if task and not task.done():
            task.cancel()
            await self.update_job_status(
                job_id,
                state="FAILED",
                current_stage="cancelled",
                error_message="Job was cancelled by user.",
            )
            self._active_tasks.pop(job_id, None)
            return True
        return False

    async def _run_job_wrapper(
        self,
        job_id: str,
        func: Callable[..., Awaitable[None]],
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Wrapper capturing job states, timers, and errors."""
        await self.update_job_status(job_id, state="RUNNING", current_stage="started")
        logger.debug("Background job transition to RUNNING", job_id=job_id)

        try:
            if "job_id" not in kwargs:
                kwargs["job_id"] = job_id
            if "job_manager" not in kwargs:
                kwargs["job_manager"] = self
        except Exception:
            pass

        try:
            await func(*args, **kwargs)

            # Mark completed successfully
            now = datetime.utcnow().isoformat()
            await self.update_job_status(
                job_id,
                state="COMPLETED",
                progress_percentage=100.0,
                current_stage="completed",
                completed_at=now,
            )
            logger.info("Background job completed successfully", job_id=job_id)
        except asyncio.CancelledError:
            logger.warning("Background job execution cancelled", job_id=job_id)
            now = datetime.utcnow().isoformat()
            await self.update_job_status(
                job_id,
                state="FAILED",
                current_stage="cancelled",
                completed_at=now,
                error_message="Job execution was cancelled.",
            )
            raise
        except Exception as e:
            logger.error("Background job execution failed", job_id=job_id, error=str(e))
            now = datetime.utcnow().isoformat()
            await self.update_job_status(
                job_id,
                state="FAILED",
                current_stage="failed",
                completed_at=now,
                error_message=str(e),
            )
        finally:
            self._active_tasks.pop(job_id, None)
