"""Structured Logging Configuration.

Integrates Structlog and Loguru to provide both human-readable console
logging for local development and structured JSON logging for production.
"""

import logging
import sys
from types import FrameType
from typing import Any

import structlog
from loguru import logger


class InterceptHandler(logging.Handler):
    """Custom logging handler to intercept standard library logs.

    Redirects standard logging events to Loguru.
    """

    def emit(self, record: logging.LogRecord) -> None:
        # Get corresponding Loguru level if it exists
        level: str | int
        try:
            level = logger.level(record.levelname).name
        except ValueError:
            level = record.levelno

        # Find caller from where the logged message originated
        frame: FrameType | None = logging.currentframe()
        depth = 2
        while frame and frame.f_code.co_filename == logging.__file__:
            frame = frame.f_back
            depth += 1

        logger.opt(depth=depth, exception=record.exc_info).log(
            level, record.getMessage()
        )


def configure_logging(log_level: str = "INFO", json_format: bool = False) -> None:
    """Configures system-wide structured logging.

    Interceptors are configured to route all Python standard logs through Loguru,
    which acts as the engine writer. Structlog is set up as the frontend interface
    for application logs, supporting dynamic bindings.

    Args:
        log_level: Severity threshold (e.g., DEBUG, INFO, WARNING, ERROR).
        json_format: If True, outputs logs as JSON lines. If False, outputs
            colored, human-readable lines.
    """
    # 1. Clear standard logging root handlers
    logging.root.handlers = []

    # 2. Reset Loguru logger config
    logger.remove()

    # Define log level mappings
    numeric_level = logging.getLevelName(log_level.upper())
    if not isinstance(numeric_level, int):
        numeric_level = logging.INFO

    # 3. Configure Loguru output formats
    if json_format:
        # Output strictly structured JSON strings
        logger.add(
            sys.stdout,
            level=log_level.upper(),
            format="{message}",
            serialize=True,
        )
    else:
        # Output human-readable logs for development
        logger.add(
            sys.stdout,
            level=log_level.upper(),
            format=(
                "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
                "<level>{level: <8}</level> | "
                "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
                "<level>{message}</level>"
            ),
            colorize=True,
        )

    # 4. Configure Structlog pipeline processors
    shared_processors: list[Any] = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
    ]

    if json_format:
        # Render outputs as JSON strings
        processors = shared_processors + [structlog.processors.JSONRenderer()]
    else:
        # Render console-formatted outputs
        processors = shared_processors + [structlog.dev.ConsoleRenderer(colors=True)]

    structlog.configure(
        processors=processors,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )

    # 5. Intercept standard logs from frameworks (e.g. FastAPI, uvicorn)
    logging.basicConfig(handlers=[InterceptHandler()], level=0, force=True)

    # Set external libraries to warning by default to avoid noise
    for log_name in ["uvicorn", "uvicorn.access", "fastapi", "asyncio"]:
        logging_logger = logging.getLogger(log_name)
        logging_logger.handlers = [InterceptHandler()]
        logging_logger.setLevel(numeric_level)
        logging_logger.propagate = False
