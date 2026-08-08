"""SQLAlchemy database tables schema definitions.

Defines the relational mappings for videos, channels, transcripts,
and conversation memories.
"""

from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from cartoonmind.infrastructure.database.postgres import Base


class ChannelTable(Base):
    """SQLAlchemy model for channels table."""

    __tablename__ = "channels"

    id: Mapped[str] = mapped_column(String(128), primary_key=True)
    title: Mapped[str] = mapped_column(String(256), nullable=False)
    custom_url: Mapped[str | None] = mapped_column(String(512), nullable=True)

    videos = relationship("VideoTable", back_populates="channel")


class VideoTable(Base):
    """SQLAlchemy model for videos table."""

    __tablename__ = "videos"

    id: Mapped[str] = mapped_column(String(128), primary_key=True)
    channel_id: Mapped[str] = mapped_column(
        String(128), ForeignKey("channels.id"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(512), nullable=False)
    duration_seconds: Mapped[int] = mapped_column(Integer, nullable=False)
    view_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    published_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    thumbnail_url: Mapped[str] = mapped_column(String(1024), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")

    channel = relationship("ChannelTable", back_populates="videos")
    chunks = relationship("TranscriptChunkTable", back_populates="video")


class TranscriptChunkTable(Base):
    """SQLAlchemy model for transcript_chunks table."""

    __tablename__ = "transcript_chunks"

    id: Mapped[str] = mapped_column(String(128), primary_key=True)
    video_id: Mapped[str] = mapped_column(
        String(128), ForeignKey("videos.id"), nullable=False
    )
    text: Mapped[str] = mapped_column(Text, nullable=False)
    start_seconds: Mapped[float] = mapped_column(Float, nullable=False)
    end_seconds: Mapped[float] = mapped_column(Float, nullable=False)

    video = relationship("VideoTable", back_populates="chunks")


class ConversationTable(Base):
    """SQLAlchemy model for conversations table."""

    __tablename__ = "conversations"

    id: Mapped[str] = mapped_column(String(128), primary_key=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow
    )

    messages = relationship(
        "ConversationMessageTable",
        back_populates="conversation",
        cascade="all, delete-orphan",
    )


class ConversationMessageTable(Base):
    """SQLAlchemy model for conversation messages table."""

    __tablename__ = "conversation_messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    conversation_id: Mapped[str] = mapped_column(
        String(128), ForeignKey("conversations.id"), nullable=False
    )
    role: Mapped[str] = mapped_column(String(64), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    timestamp: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow
    )

    conversation = relationship("ConversationTable", back_populates="messages")


class MemoryRecordTable(Base):
    """SQLAlchemy model for long-term semantic memory records."""

    __tablename__ = "memory_records"

    id: Mapped[str] = mapped_column(String(128), primary_key=True)
    conversation_id: Mapped[str] = mapped_column(String(128), nullable=False)
    key: Mapped[str] = mapped_column(String(256), nullable=False)
    value: Mapped[str] = mapped_column(Text, nullable=False)
    type: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow
    )
