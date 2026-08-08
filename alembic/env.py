"""Alembic migrations environment script.

Configures Alembic to dynamically load PostgreSQL URIs from our Pydantic settings
and execute migrations asynchronously using the AsyncPG database driver.
"""

import asyncio
from logging.config import fileConfig

from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config

import cartoonmind.infrastructure.database.models  # noqa: F401
from alembic import context
from cartoonmind.config import settings
from cartoonmind.infrastructure.database.postgres import (
    Base,
    _prepare_asyncpg_connection,
)

# Alembic configuration context
config = context.config

# Interpret the config file for Python logging
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Set declarative models metadata target for autogenerate
target_metadata = Base.metadata

# Inject sanitized database URL from global configurations
clean_db_url, connect_args = _prepare_asyncpg_connection(settings.DATABASE_URL)
config.set_main_option("sqlalchemy.url", clean_db_url)


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    Configures migrations context using only connection URIs.
    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    """Helper method to run migrations synchronously within transactional context.

    Args:
        connection: SQLAlchemy connection handler.
    """
    context.configure(connection=connection, target_metadata=target_metadata)

    with context.begin_transaction():
        context.run_migrations()


async def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    Creates an async engine connection pool to run migrations asynchronously.
    """
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
        connect_args=connect_args,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())
