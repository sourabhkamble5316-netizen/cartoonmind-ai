"""FastAPI Middleware for structured logging, timing, and request correlation IDs.

Propagates request_id and correlation_id context variables across the request lifespan.
"""

import time
import uuid
from collections.abc import Awaitable, Callable

import structlog
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from cartoonmind.application.common.tracing import correlation_id_var, request_id_var

logger = structlog.get_logger()


class TracingAndLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware validating request timelines and propagating correlation tokens."""

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        """Processes request tracing context maps.

        Args:
            request: Incoming HTTP request details.
            call_next: Next request processing middleware node.

        Returns:
            Response: Outgoing HTTP response parameters.
        """
        # Resolve request correlation tokens
        req_id = request.headers.get("x-request-id")
        if not req_id:
            req_id = str(uuid.uuid4())

        corr_id = request.headers.get("x-correlation-id")
        if not corr_id:
            corr_id = str(uuid.uuid4())

        # Set transaction boundaries in thread-local ContextVars
        token_req = request_id_var.set(req_id)
        token_corr = correlation_id_var.set(corr_id)

        # Store IDs on request state for easy endpoint access
        request.state.request_id = req_id
        request.state.correlation_id = corr_id

        start_time = time.time()
        logger.info(
            "HTTP Request Started",
            method=request.method,
            endpoint=request.url.path,
            request_id=req_id,
            correlation_id=corr_id,
        )

        try:
            response = await call_next(request)
            duration = time.time() - start_time

            # Log request completion metrics
            logger.info(
                "HTTP Request Completed",
                method=request.method,
                endpoint=request.url.path,
                status_code=response.status_code,
                duration_seconds=duration,
                request_id=req_id,
                correlation_id=corr_id,
            )

            # Inject tracking tokens into output HTTP response headers
            response.headers["x-request-id"] = req_id
            response.headers["x-correlation-id"] = corr_id
            response.headers["x-process-time"] = f"{duration:.4f}"
            return response

        except Exception as e:
            duration = time.time() - start_time
            logger.error(
                "HTTP Request Errored",
                method=request.method,
                endpoint=request.url.path,
                error=str(e),
                duration_seconds=duration,
                request_id=req_id,
                correlation_id=corr_id,
            )
            raise
        finally:
            request_id_var.reset(token_req)
            correlation_id_var.reset(token_corr)
