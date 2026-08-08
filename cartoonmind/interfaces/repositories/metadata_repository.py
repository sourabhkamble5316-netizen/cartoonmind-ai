"""Concrete SQLAlchemy implementation of IMetadataRepository port.

Manages relational database querying for YouTube video metadata.
"""

from typing import Any

import structlog
from sqlalchemy import or_
from sqlalchemy.future import select

from cartoonmind.application.interfaces.database import IMetadataRepository
from cartoonmind.domain.models import Channel, ChannelId, SearchQuery, Video, VideoId
from cartoonmind.infrastructure.database.models import ChannelTable, VideoTable
from cartoonmind.infrastructure.database.postgres import PostgresConnectionManager

logger = structlog.get_logger()


class MetadataRepository(IMetadataRepository):
    """SQLAlchemy implementation of the IMetadataRepository port."""

    def __init__(self, postgres_manager: PostgresConnectionManager) -> None:
        """Initializes repository with the PostgreSQL connection manager.

        Args:
            postgres_manager: Active connection manager database instance.
        """
        self.postgres_manager = postgres_manager

    async def get_by_id(self, video_id: VideoId) -> Video | None:
        """Retrieves a specific video record.

        Args:
            video_id: Unique Video domain identifier.

        Returns:
            Video: Domain video entity, or None if not found.
        """
        logger.debug("MetadataRepository.get_by_id", video_id=video_id.value)
        if not self.postgres_manager.session_factory:
            raise RuntimeError("Database pool not initialized.")

        async with self.postgres_manager.session_factory() as session:
            stmt = select(VideoTable).where(VideoTable.id == video_id.value)
            result = await session.execute(stmt)
            db_video = result.scalar_one_or_none()
            if not db_video:
                return None
            return Video(
                id=VideoId(value=db_video.id),
                channel_id=ChannelId(value=db_video.channel_id),
                title=db_video.title,
                duration_seconds=db_video.duration_seconds,
                view_count=db_video.view_count,
                published_at=db_video.published_at,
                thumbnail_url=db_video.thumbnail_url,
                description=db_video.description,
            )

    async def search_videos(self, query: SearchQuery) -> list[Video]:
        """Searches videos by text matching.

        Args:
            query: The domain search query request.

        Returns:
            list[Video]: Matching domain video entities.
        """
        logger.debug("MetadataRepository.search_videos", query=query.text)
        if not self.postgres_manager.session_factory:
            raise RuntimeError("Database pool not initialized.")

        async with self.postgres_manager.session_factory() as session:
            q_text = f"%{query.text}%"
            limit_val = int(query.filters.get("limit", 10))
            stmt = (
                select(VideoTable)
                .where(
                    or_(
                        VideoTable.title.ilike(q_text),
                        VideoTable.description.ilike(q_text),
                    )
                )
                .limit(limit_val)
            )
            result = await session.execute(stmt)
            db_videos = result.scalars().all()
            return [
                Video(
                    id=VideoId(value=db_v.id),
                    channel_id=ChannelId(value=db_v.channel_id),
                    title=db_v.title,
                    duration_seconds=db_v.duration_seconds,
                    view_count=db_v.view_count,
                    published_at=db_v.published_at,
                    thumbnail_url=db_v.thumbnail_url,
                    description=db_v.description,
                )
                for db_v in db_videos
            ]

    async def filter_by_metadata(self, filters: dict[str, Any]) -> list[Video]:
        """Applies exact structured filters against properties.

        Args:
            filters: Key-value filters dictionary.

        Returns:
            list[Video]: Matching domain video entities.
        """
        logger.debug("MetadataRepository.filter_by_metadata", filters=filters)
        if not self.postgres_manager.session_factory:
            raise RuntimeError("Database pool not initialized.")

        async with self.postgres_manager.session_factory() as session:
            stmt = select(VideoTable)
            for k, v in filters.items():
                if hasattr(VideoTable, k):
                    stmt = stmt.where(getattr(VideoTable, k) == v)
            result = await session.execute(stmt)
            db_videos = result.scalars().all()
            return [
                Video(
                    id=VideoId(value=db_v.id),
                    channel_id=ChannelId(value=db_v.channel_id),
                    title=db_v.title,
                    duration_seconds=db_v.duration_seconds,
                    view_count=db_v.view_count,
                    published_at=db_v.published_at,
                    thumbnail_url=db_v.thumbnail_url,
                    description=db_v.description,
                )
                for db_v in db_videos
            ]

    async def channel_lookup(self, channel_id: ChannelId) -> Channel | None:
        """Lookup channel metadata properties.

        Args:
            channel_id: Unique Channel domain identifier.

        Returns:
            Channel: Domain channel details, or None if not found.
        """
        logger.debug("MetadataRepository.channel_lookup", channel_id=channel_id.value)
        if not self.postgres_manager.session_factory:
            raise RuntimeError("Database pool not initialized.")

        async with self.postgres_manager.session_factory() as session:
            stmt = select(ChannelTable).where(ChannelTable.id == channel_id.value)
            result = await session.execute(stmt)
            db_chan = result.scalar_one_or_none()
            if not db_chan:
                return None
            return Channel(
                id=ChannelId(value=db_chan.id),
                title=db_chan.title,
                custom_url=db_chan.custom_url,
            )

    async def get_trending_videos(self, limit: int) -> list[Video]:
        """Retrieves the most viewed cartoon video records.

        Args:
            limit: Maximum number of records to return.

        Returns:
            list[Video]: Top viewed domain video entities.
        """
        logger.debug("MetadataRepository.get_trending_videos", limit=limit)
        if not self.postgres_manager.session_factory:
            raise RuntimeError("Database pool not initialized.")

        async with self.postgres_manager.session_factory() as session:
            stmt = (
                select(VideoTable).order_by(VideoTable.view_count.desc()).limit(limit)
            )
            result = await session.execute(stmt)
            db_videos = result.scalars().all()
            return [
                Video(
                    id=VideoId(value=db_v.id),
                    channel_id=ChannelId(value=db_v.channel_id),
                    title=db_v.title,
                    duration_seconds=db_v.duration_seconds,
                    view_count=db_v.view_count,
                    published_at=db_v.published_at,
                    thumbnail_url=db_v.thumbnail_url,
                    description=db_v.description,
                )
                for db_v in db_videos
            ]

    async def save_channel(self, channel: Channel) -> None:
        """Persists or updates a Channel record.

        Args:
            channel: Domain Channel object.
        """
        logger.debug("MetadataRepository.save_channel", channel_id=channel.id.value)
        if not self.postgres_manager.session_factory:
            raise RuntimeError("Database pool not initialized.")

        async with self.postgres_manager.session_factory() as session:
            async with session.begin():
                db_chan = ChannelTable(
                    id=channel.id.value,
                    title=channel.title,
                    custom_url=channel.custom_url,
                )
                await session.merge(db_chan)

    async def save_video(self, video: Video) -> None:
        """Persists or updates a Video record.

        Args:
            video: Domain Video object.
        """
        logger.debug("MetadataRepository.save_video", video_id=video.id.value)
        if not self.postgres_manager.session_factory:
            raise RuntimeError("Database pool not initialized.")

        async with self.postgres_manager.session_factory() as session:
            async with session.begin():
                pub_at = video.published_at
                if pub_at is not None and pub_at.tzinfo is not None:
                    pub_at = pub_at.replace(tzinfo=None)

                db_video = VideoTable(
                    id=video.id.value,
                    channel_id=video.channel_id.value,
                    title=video.title,
                    duration_seconds=video.duration_seconds,
                    view_count=video.view_count,
                    published_at=pub_at,
                    thumbnail_url=video.thumbnail_url,
                    description=video.description,
                )
                await session.merge(db_video)
