"""CartoonMind AI Backend Entry Point.

Configures and initializes the FastAPI application, registers global
lifespan hooks, maps structured logs, and exposes health utilities.
"""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

from cartoonmind.config import settings
from cartoonmind.infrastructure.container import Container
from cartoonmind.infrastructure.observability.logging import configure_logging
from cartoonmind.interfaces.api import api_v1_router
from cartoonmind.interfaces.api.exception_handlers import register_exception_handlers
from cartoonmind.interfaces.api.middleware import TracingAndLoggingMiddleware

# Create module-level logger instance
logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    """Manages the startup and shutdown lifecycles of the FastAPI application.

    Initializes application configurations, logging contexts, and wires
    dependency inject registers.
    """
    # 1. Initialize logging context based on the application environment
    is_prod_or_staging = settings.APP_ENV.lower() in ("prod", "production", "staging")
    configure_logging(
        log_level=settings.LOG_LEVEL,
        json_format=is_prod_or_staging,
    )

    logger.info(
        "Initializing CartoonMind AI Foundation Services",
        app_name=settings.APP_NAME,
        environment=settings.APP_ENV,
        debug_mode=settings.DEBUG,
    )

    # 2. Wire Dependency Injection Container
    container = Container(settings=settings)
    app.state.container = container
    await container.initialize()

    logger.info("Application successfully bootstrapped. Serving traffic.")

    yield

    # 3. Clean up container and database handles during shutdown
    logger.info("Shutting down Application Services...")
    await container.shutdown()
    logger.info("Cleanup completed. System exited.")


app = FastAPI(
    title="CartoonMind AI Backend API",
    description=(
        "Enterprise-grade search and recommendation engine for cartoon transcripts."
    ),
    version="0.1.0",
    lifespan=lifespan,
)

# 1. Register Standard HTTP Middlewares
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(GZipMiddleware, minimum_size=1000)
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["*"],  # configure specific domains in settings if needed
)
app.add_middleware(TracingAndLoggingMiddleware)

# 2. Register Centralized Exception Handlers
register_exception_handlers(app)

# 3. Mount unified API routes
app.include_router(api_v1_router)
