"""Memory Retriever.

Queries candidate memories from IMemoryRepository and maps them to
Application MemoryItems.
"""

import structlog

from cartoonmind.application.interfaces.database import IMemoryRepository
from cartoonmind.application.memory.memory_models import MemoryItem, MemoryQuery
from cartoonmind.domain.models import ConversationRole

logger = structlog.get_logger()


class MemoryRetriever:
    """Queries candidate memories from database ports and maps them to MemoryItems."""

    def __init__(self, repository: IMemoryRepository) -> None:
        """Initializes with injected memory repository port.

        Args:
            repository: Database operations port.
        """
        self.repository = repository

    async def retrieve_candidates(
        self, query: MemoryQuery, selected_types: list[str]
    ) -> list[MemoryItem]:
        """Queries database ports and maps outcomes to structured MemoryItems.

        Args:
            query: Input user query parameters.
            selected_types: Target memory categories list.

        Returns:
            list[MemoryItem]: Combined list of matching memories.
        """
        logger.debug(
            "MemoryRetriever querying repository port",
            session=query.session_id,
            types=selected_types,
        )
        candidates: list[MemoryItem] = []

        # 1. Fetch Session conversations from database
        if any(
            t in selected_types for t in ("short_term", "working", "user_preference")
        ):
            conversation = await self.repository.retrieve_conversation(query.session_id)
            if conversation and conversation.messages:
                total_msgs = len(conversation.messages)
                for idx, msg in enumerate(conversation.messages):
                    m_type = (
                        "short_term" if msg.role == ConversationRole.USER else "working"
                    )
                    candidates.append(
                        MemoryItem(
                            memory_id=f"msg_{idx}",
                            session_id=query.session_id,
                            user_id=query.user_id,
                            memory_type=m_type,
                            content=msg.content,
                            recency=1.0 - (idx / total_msgs),
                            relevance=1.0,
                            importance=0.8,
                            created_at=msg.timestamp,
                        )
                    )

        # 2. Fetch Semantic memories from vector search queries
        if "semantic" in selected_types:
            records = await self.repository.retrieve_semantic_memory(
                conversation_id=query.session_id,
                query=query.query_text or "",
                limit=query.top_k,
            )
            for rec in records:
                candidates.append(
                    MemoryItem(
                        memory_id=rec.id,
                        session_id=query.session_id,
                        user_id=query.user_id,
                        memory_type="semantic",
                        content=f"{rec.key}: {rec.value}",
                        recency=0.7,
                        relevance=0.9,
                        importance=0.9,
                        created_at=rec.created_at,
                    )
                )

        logger.info(
            "MemoryRetriever mapped candidates from repository",
            count=len(candidates),
        )
        return candidates
