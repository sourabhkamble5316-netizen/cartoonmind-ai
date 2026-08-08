"""Centralized FastAPI Exception Handlers.

Intercepts framework and domain exceptions, returning standardized JSON response
envelopes.
"""

import structlog
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from cartoonmind.application.common.tracing import correlation_id_var, request_id_var
from cartoonmind.interfaces.api.response_models import ApiResponse

logger = structlog.get_logger()


def register_exception_handlers(app: FastAPI) -> None:
    """Registers custom handler callbacks to FastAPI application instance.

    Args:
        app: Active FastAPI application.
    """

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        """Handles Pydantic validation and schema decoding errors."""
        req_id = request_id_var.get()
        corr_id = correlation_id_var.get()
        errors_list = [
            f"{'.'.join(str(p) for p in err['loc'])}: {err['msg']}"
            for err in exc.errors()
        ]

        logger.warning(
            "Request Schema Validation Failed",
            request_id=req_id,
            correlation_id=corr_id,
            errors=errors_list,
        )

        envelope = ApiResponse[None](
            success=False,
            request_id=req_id,
            correlation_id=corr_id,
            data=None,
            errors=errors_list,
        )
        return JSONResponse(status_code=422, content=envelope.model_dump())

    @app.exception_handler(ValueError)
    async def value_error_handler(request: Request, exc: ValueError) -> JSONResponse:
        """Handles standard python ValueError checks."""
        req_id = request_id_var.get()
        corr_id = correlation_id_var.get()

        logger.warning(
            "ValueError encountered during processing",
            request_id=req_id,
            correlation_id=corr_id,
            error=str(exc),
        )

        envelope = ApiResponse[None](
            success=False,
            request_id=req_id,
            correlation_id=corr_id,
            data=None,
            errors=[str(exc)],
        )
        return JSONResponse(status_code=400, content=envelope.model_dump())

    @app.exception_handler(Exception)
    async def generic_exception_handler(
        request: Request, exc: Exception
    ) -> JSONResponse:
        """Catches all unhandled system exceptions."""
        req_id = request_id_var.get()
        corr_id = correlation_id_var.get()

        logger.exception(
            "Unhandled System Exception Intercepted",
            request_id=req_id,
            correlation_id=corr_id,
            error=str(exc),
        )

        envelope = ApiResponse[None](
            success=False,
            request_id=req_id,
            correlation_id=corr_id,
            data=None,
            errors=[f"Internal Server Error: {str(exc)}"],
        )
        return JSONResponse(status_code=500, content=envelope.model_dump())
