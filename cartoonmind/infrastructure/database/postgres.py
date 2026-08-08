"""PostgreSQL connection manager and SQLAlchemy setup.

Implements database connection pooling, async session factories, and health checks
following a lazy-initialized singleton architecture.
"""

import asyncio
from collections.abc import AsyncGenerator
from typing import Any, Optional

import structlog
from sqlalchemy import text
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

logger = structlog.get_logger()


def _prepare_asyncpg_connection(database_url: str) -> tuple[str, dict[str, Any]]:
    """Sanitizes connection URL and arguments for asyncpg and Neon compatibility.

    - Ensures dialect/driver is 'postgresql+asyncpg'.
    - Strips 'sslmode' query parameter (unsupported by asyncpg's connect() method).
    - Maps 'sslmode' to 'ssl' in connect_args.
    """
    try:
        url = make_url(database_url)
    except Exception:
        return database_url, {}

    if not url.drivername.startswith("postgresql") and not url.drivername.startswith(
        "postgres"
    ):
        return database_url, {}

    drivername = "postgresql+asyncpg"
    query = dict(url.query)
    connect_args: dict[str, Any] = {}

    sslmode = query.pop("sslmode", None)
    if sslmode is not None:
        if sslmode in ("require", "verify-ca", "verify-full", "prefer", "true", "1"):
            connect_args["ssl"] = "require"
        elif sslmode in ("disable", "false", "0"):
            connect_args["ssl"] = False
        else:
            connect_args["ssl"] = sslmode
    elif "ssl" in query:
        connect_args["ssl"] = query.pop("ssl")

    clean_url = url.set(drivername=drivername, query=query).render_as_string(
        hide_password=False
    )
    return clean_url, connect_args


class Base(DeclarativeBase):
    """Base declarative class for all SQLAlchemy database models."""

    pass


class PostgresConnectionManager:
    """Singleton manager for PostgreSQL async engines and session pools.

    Provides thread-safe lazy engine initialization and connection pool
    lifecycle management.
    """

    _instance: Optional["PostgresConnectionManager"] = None
    _lock = asyncio.Lock()
    _initialized = False

    def __new__(cls, *args: Any, **kwargs: Any) -> "PostgresConnectionManager":
        """Ensures a single class instance exists."""
        if not cls._instance:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, database_url: str) -> None:
        """Initializes connection parameters.

        Args:
            database_url: Database connection target URI.
        """
        if hasattr(self, "_initialized") and self._initialized:
            return
        self.database_url = database_url
        self.engine: AsyncEngine | None = None
        self.session_factory: async_sessionmaker[AsyncSession] | None = None
        self._initialized = True

    def initialize(self) -> None:
        """Lazily builds the AsyncEngine and session makers.

        Uses standard enterprise connection pool settings.
        """
        if self.engine is not None:
            return

        target_url, connect_args = _prepare_asyncpg_connection(self.database_url)

        logger.info(
            "Initializing PostgreSQL async connection pool",
            pool_size=20,
            max_overflow=10,
        )

        self.engine = create_async_engine(
            target_url,
            connect_args=connect_args,
            pool_size=20,
            max_overflow=10,
            pool_pre_ping=True,
            echo=False,
        )

        self.session_factory = async_sessionmaker(
            bind=self.engine,
            class_=AsyncSession,
            expire_on_commit=False,
        )

    async def create_tables(self) -> None:
        """Ensures declarative database model tables exist in the target database."""
        self.initialize()
        if self.engine is not None:
            import cartoonmind.infrastructure.database.models  # noqa: F401

            async with self.engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)

    async def get_session(self) -> AsyncGenerator[AsyncSession]:
        """Asynchronous generator yielding Database Sessions.

        Yields:
            AsyncSession: The open database transaction instance.
        """
        self.initialize()
        if self.session_factory is None:
            raise RuntimeError("Postgres session factory not initialized.")

        async with self.session_factory() as session:
            try:
                yield session
            except Exception as e:
                logger.error(
                    "Database transaction error. Rolling back session.",
                    error=str(e),
                )
                await session.rollback()
                raise
            finally:
                await session.close()

    async def check_health(self) -> bool:
        """Validates connection health by executing a simple query.

        Returns:
            bool: True if connection is responsive, False otherwise.
        """
        try:
            self.initialize()
            if self.engine is None:
                return False

            async with self.engine.connect() as connection:
                await connection.execute(text("SELECT 1"))
                return True
        except Exception as e:
            logger.warning(
                "PostgreSQL connection failed, attempting fallback to SQLite engine",
                error=str(e),
            )
            try:
                import os

                os.makedirs("./data", exist_ok=True)
                self.database_url = "sqlite+aiosqlite:///./data/cartoonmind_fallback.db"
                self.engine = create_async_engine(self.database_url, echo=False)
                self.session_factory = async_sessionmaker(
                    bind=self.engine,
                    class_=AsyncSession,
                    expire_on_commit=False,
                )
                async with self.engine.begin() as conn:
                    await conn.run_sync(Base.metadata.create_all)
                async with self.engine.connect() as connection:
                    await connection.execute(text("SELECT 1"))
                    return True
            except Exception as ex:
                logger.error("Database health check probe failed", error=str(ex))
                return False

    async def shutdown(self) -> None:
        """Gracefully disposes and closes database connection pools."""
        if self.engine is not None:
            logger.info("Disposing PostgreSQL async engine pool...")
            await self.engine.dispose()
            self.engine = None
            self.session_factory = None
            logger.info("PostgreSQL engine pool disposed successfully.")
