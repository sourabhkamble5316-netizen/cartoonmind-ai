"""Concrete SQLAlchemy implementation of IMemoryRepository port.

Manages conversational state history and long-term semantic preference memory.
"""

import structlog
from sqlalchemy import delete
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from cartoonmind.application.interfaces.database import IMemoryRepository
from cartoonmind.domain.models import (
    Conversation,
    ConversationMessage,
    ConversationRole,
    MemoryRecord,
    MemoryType,
)
from cartoonmind.infrastructure.database.models import (
    ConversationMessageTable,
    ConversationTable,
    MemoryRecordTable,
)
from cartoonmind.infrastructure.database.postgres import PostgresConnectionManager

logger = structlog.get_logger()


class MemoryRepository(IMemoryRepository):
    """SQLAlchemy implementation of the IMemoryRepository port."""

    def __init__(self, postgres_manager: PostgresConnectionManager) -> None:
        """Initializes with PostgreSQL connection pool manager.

        Args:
            postgres_manager: PostgreSQL database manager connection.
        """
        self.postgres_manager = postgres_manager

    async def store_conversation(self, conversation: Conversation) -> None:
        """Saves active conversation state context.

        Args:
            conversation: Domain conversation thread.
        """
        logger.debug(
            "MemoryRepository.store_conversation", conversation_id=conversation.id
        )
        if not self.postgres_manager.session_factory:
            raise RuntimeError("Database pool not initialized.")

        async with self.postgres_manager.session_factory() as session:
            stmt = select(ConversationTable).where(
                ConversationTable.id == conversation.id
            )
            result = await session.execute(stmt)
            db_conv = result.scalar_one_or_none()

            if not db_conv:
                db_conv = ConversationTable(
                    id=conversation.id, created_at=conversation.created_at
                )
                session.add(db_conv)

            db_conv.updated_at = conversation.updated_at

            # Delete old messages to preserve sync alignment
            await session.execute(
                delete(ConversationMessageTable).where(
                    ConversationMessageTable.conversation_id == conversation.id
                )
            )

            # Insert current conversation dialogue messages
            for msg in conversation.messages:
                db_msg = ConversationMessageTable(
                    conversation_id=conversation.id,
                    role=msg.role.value,
                    content=msg.content,
                    timestamp=msg.timestamp,
                )
                session.add(db_msg)

            await session.commit()

    async def retrieve_conversation(self, conversation_id: str) -> Conversation | None:
        """Retrieves conversation dialogue messages thread.

        Args:
            conversation_id: Target conversation session key.

        Returns:
            Conversation: The stored thread, or None if not found.
        """
        logger.debug(
            "MemoryRepository.retrieve_conversation", conversation_id=conversation_id
        )
        if not self.postgres_manager.session_factory:
            raise RuntimeError("Database pool not initialized.")

        async with self.postgres_manager.session_factory() as session:
            stmt = (
                select(ConversationTable)
                .options(selectinload(ConversationTable.messages))
                .where(ConversationTable.id == conversation_id)
            )
            result = await session.execute(stmt)
            db_conv = result.scalar_one_or_none()

            if not db_conv:
                return None

            messages = [
                ConversationMessage(
                    role=ConversationRole(msg.role),
                    content=msg.content,
                    timestamp=msg.timestamp,
                )
                for msg in db_conv.messages
            ]

            return Conversation(
                id=db_conv.id,
                messages=messages,
                created_at=db_conv.created_at,
                updated_at=db_conv.updated_at,
            )

    async def store_semantic_memory(self, record: MemoryRecord) -> None:
        """Saves long-term semantic user facts into memory database.

        Args:
            record: Context memory record.
        """
        logger.debug(
            "MemoryRepository.store_semantic_memory",
            id=record.id,
            conversation_id=record.conversation_id,
        )
        if not self.postgres_manager.session_factory:
            raise RuntimeError("Database pool not initialized.")

        async with self.postgres_manager.session_factory() as session:
            db_rec = MemoryRecordTable(
                id=record.id,
                conversation_id=record.conversation_id,
                key=record.key,
                value=record.value,
                type=record.type.value,
                created_at=record.created_at,
            )
            session.add(db_rec)
            await session.commit()

    async def retrieve_semantic_memory(
        self, conversation_id: str, query: str, limit: int
    ) -> list[MemoryRecord]:
        """Retrieves relevant semantic user memory contexts.

        Args:
            conversation_id: Target conversation session key.
            query: Semantic query pattern string.
            limit: Maximum count matching logs to return.

        Returns:
            list[MemoryRecord]: Matching domain memory records.
        """
        logger.debug(
            "MemoryRepository.retrieve_semantic_memory",
            conversation_id=conversation_id,
            limit=limit,
        )
        if not self.postgres_manager.session_factory:
            raise RuntimeError("Database pool not initialized.")

        async with self.postgres_manager.session_factory() as session:
            # Query memory records matching active conversation
            stmt = (
                select(MemoryRecordTable)
                .where(MemoryRecordTable.conversation_id == conversation_id)
                .limit(limit)
            )
            result = await session.execute(stmt)
            db_recs = result.scalars().all()

            return [
                MemoryRecord(
                    id=rec.id,
                    conversation_id=rec.conversation_id,
                    key=rec.key,
                    value=rec.value,
                    type=MemoryType(rec.type),
                    created_at=rec.created_at,
                )
                for rec in db_recs
            ]
