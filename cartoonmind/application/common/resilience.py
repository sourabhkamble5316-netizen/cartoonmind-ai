"""Resilience utilities for Google GenAI Providers.

Provides CircuitBreaker and AsyncRetryPolicy to manage transient network faults
and api rate limiters.
"""

import asyncio
import time
from collections.abc import Callable
from typing import Any

import structlog
from google.genai import errors

from cartoonmind.application.common.tracing import correlation_id_var, request_id_var

logger = structlog.get_logger()


class CircuitBreaker:
    """Internal Circuit Breaker for transient fault protection."""

    def __init__(
        self, failure_threshold: int = 5, recovery_timeout_seconds: float = 30.0
    ) -> None:
        self.failure_threshold = failure_threshold
        self.recovery_timeout_seconds = recovery_timeout_seconds
        self.state = "CLOSED"  # CLOSED, OPEN, HALF-OPEN
        self.consecutive_failures = 0
        self.last_state_change = time.time()

    def allow_request(self) -> bool:
        now = time.time()
        if self.state == "OPEN":
            if now - self.last_state_change > self.recovery_timeout_seconds:
                self.state = "HALF-OPEN"
                self.last_state_change = now
                logger.info("Circuit breaker transitioned to HALF-OPEN state.")
                return True
            return False
        return True

    def record_success(self) -> None:
        if self.state == "HALF-OPEN":
            self.state = "CLOSED"
            self.consecutive_failures = 0
            self.last_state_change = time.time()
            logger.info(
                "Circuit breaker transitioned to CLOSED state (Successful recovery)."
            )
        elif self.state == "CLOSED":
            self.consecutive_failures = 0

    def record_failure(self) -> None:
        self.consecutive_failures += 1
        now = time.time()
        if self.state in ("CLOSED", "HALF-OPEN"):
            if (
                self.state == "HALF-OPEN"
                or self.consecutive_failures >= self.failure_threshold
            ):
                self.state = "OPEN"
                self.last_state_change = now
                logger.warning(
                    "Circuit breaker transitioned to OPEN state due to failure.",
                    consecutive_failures=self.consecutive_failures,
                )


class AsyncRetryPolicy:
    """Handles automatic exponential backoff retries for transient Google API errors."""

    def __init__(
        self,
        circuit_breaker: CircuitBreaker,
        max_retries: int = 3,
        initial_backoff: float = 1.0,
    ) -> None:
        self.circuit_breaker = circuit_breaker
        self.max_retries = max_retries
        self.initial_backoff = initial_backoff

    async def execute(
        self, func: Callable[[], Any], execution_meta: dict[str, Any]
    ) -> Any:
        """Executes the callable, handling retries and updating execution_meta."""
        request_id = request_id_var.get()
        correlation_id = correlation_id_var.get()

        if not self.circuit_breaker.allow_request():
            logger.warning(
                "Circuit breaker is OPEN. Request blocked.",
                request_id=request_id,
                correlation_id=correlation_id,
            )
            raise errors.APIError(
                code=503,
                response_json={"error": "Circuit breaker is OPEN. Request blocked."},
            )

        retries = 0
        backoff = self.initial_backoff

        while True:
            try:
                result = await func()
                self.circuit_breaker.record_success()
                return result
            except asyncio.CancelledError:
                logger.info(
                    "Request execution was cancelled. Propagating exception.",
                    request_id=request_id,
                    correlation_id=correlation_id,
                )
                raise
            except TimeoutError:
                logger.info(
                    "Request execution timed out. Propagating exception.",
                    request_id=request_id,
                    correlation_id=correlation_id,
                )
                raise
            except errors.APIError as e:
                status_code = getattr(e, "code", None)
                is_retryable = status_code in (429, 500, 503)

                if is_retryable and retries < self.max_retries:
                    retries += 1
                    execution_meta["retries"] = retries
                    logger.warning(
                        "Resilience helper encountered transient APIError. Retrying...",
                        status_code=status_code,
                        attempt=retries,
                        backoff_seconds=backoff,
                        request_id=request_id,
                        correlation_id=correlation_id,
                    )
                    await asyncio.sleep(backoff)
                    backoff *= 2.0
                    continue

                if is_retryable:
                    self.circuit_breaker.record_failure()
                raise
            except Exception as e:
                logger.error(
                    "Resilience helper encountered non-retryable exception.",
                    error=str(e),
                    request_id=request_id,
                    correlation_id=correlation_id,
                )
                raise
