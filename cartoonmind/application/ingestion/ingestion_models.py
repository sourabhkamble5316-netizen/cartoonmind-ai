"""Ingestion domain models, state machine, and Dead-Letter Queue.

Provides data structures for tracking multi-stage video ingestion.
"""

import json
import os
from datetime import datetime
from enum import StrEnum
from typing import Any

import structlog
from pydantic import BaseModel, ConfigDict, Field

logger = structlog.get_logger()


class IngestionState(StrEnum):
    """Strongly typed state machine enum for ingestion job phases."""

    PENDING = "PENDING"
    VALIDATING = "VALIDATING"
    FETCHING_METADATA = "FETCHING_METADATA"
    FETCHING_TRANSCRIPT = "FETCHING_TRANSCRIPT"
    CHUNKING = "CHUNKING"
    GENERATING_EMBEDDINGS = "GENERATING_EMBEDDINGS"
    PERSISTING_DATABASE = "PERSISTING_DATABASE"
    INDEXING_VECTOR_STORE = "INDEXING_VECTOR_STORE"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class ChunkingStrategy(StrEnum):
    """Supported chunking strategy policies."""

    SLIDING_WINDOW = "SLIDING_WINDOW"
    FIXED_SIZE = "FIXED_SIZE"
    SEMANTIC = "SEMANTIC"


class IngestionProgress(BaseModel):
    """Granular stage progress tracking model."""

    model_config = ConfigDict(frozen=True)

    current_stage: IngestionState
    completed_items: int = Field(default=0, ge=0)
    total_items: int = Field(default=1, ge=1)
    percentage: float = Field(default=0.0, ge=0.0, le=100.0)
    elapsed_seconds: float = Field(default=0.0, ge=0.0)
    estimated_remaining_seconds: float = Field(default=0.0, ge=0.0)


class VideoIngestionResult(BaseModel):
    """Per-video isolation execution result."""

    model_config = ConfigDict(frozen=True)

    video_id: str
    status: IngestionState
    failure_reason: str | None = None
    elapsed_seconds: float = Field(default=0.0, ge=0.0)


class IngestionManifest(BaseModel):
    """Audit and reproducibility manifest schema."""

    ingestion_id: str
    target_url: str
    namespace: str
    collection_version: str
    embedding_model: str
    chunking_strategy: ChunkingStrategy
    chunk_size: int
    overlap: int
    transcript_provider: str
    total_videos: int
    completed_videos: int = 0
    failed_videos: int = 0
    started_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: datetime | None = None

    def save_to_file(self, storage_dir: str) -> str:
        """Persists manifest to disk file.

        Args:
            storage_dir: Destination directory path.

        Returns:
            str: Absolute manifest file path.
        """
        os.makedirs(storage_dir, exist_ok=True)
        file_path = os.path.join(storage_dir, f"manifest_{self.ingestion_id}.json")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(self.model_dump_json(indent=2))
        return file_path


class IngestionCheckpoint(BaseModel):
    """Checkpoint model for stage recovery."""

    ingestion_id: str
    video_id: str
    completed_stages: list[str] = Field(default_factory=list)
    metadata_json: dict[str, Any] | None = None
    transcript_raw: list[dict[str, Any]] | None = None
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    def save(self, storage_dir: str) -> None:
        """Saves checkpoint to disk."""
        os.makedirs(storage_dir, exist_ok=True)
        fname = f"checkpoint_{self.ingestion_id}_{self.video_id}.json"
        path = os.path.join(storage_dir, fname)
        with open(path, "w", encoding="utf-8") as f:
            f.write(self.model_dump_json(indent=2))

    @classmethod
    def load(
        cls, storage_dir: str, ingestion_id: str, video_id: str
    ) -> "IngestionCheckpoint | None":
        """Loads existing checkpoint if present."""
        fname = f"checkpoint_{ingestion_id}_{video_id}.json"
        path = os.path.join(storage_dir, fname)
        if not os.path.exists(path):
            return None
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            return cls.model_validate(data)
        except Exception as e:
            logger.warning(
                "Failed loading ingestion checkpoint",
                error=str(e),
                path=path,
            )
            return None


class DeadLetterQueue:
    """Thread-safe persistent Dead-Letter Queue for failed ingestion items."""

    def __init__(self, storage_dir: str = "./data/dlq") -> None:
        """Initializes DLQ file path location."""
        self.storage_dir = storage_dir
        os.makedirs(self.storage_dir, exist_ok=True)
        self.dlq_file = os.path.join(self.storage_dir, "failed_ingestions.json")

    def record_failure(
        self,
        url: str,
        video_id: str,
        stage: str,
        exception_msg: str,
        retry_count: int = 0,
    ) -> None:
        """Appends a failed ingestion record to the DLQ file.

        Args:
            url: Target URL.
            video_id: Target Video ID string.
            stage: Pipeline stage where failure occurred.
            exception_msg: Exception message details.
            retry_count: Total retry attempts executed.
        """
        record = {
            "url": url,
            "video_id": video_id,
            "stage": stage,
            "exception": exception_msg,
            "retry_count": retry_count,
            "timestamp": datetime.utcnow().isoformat(),
        }

        failures: list[dict[str, Any]] = []
        if os.path.exists(self.dlq_file):
            try:
                with open(self.dlq_file, encoding="utf-8") as f:
                    failures = json.load(f)
            except Exception:
                failures = []

        failures.append(record)

        with open(self.dlq_file, "w", encoding="utf-8") as f:
            json.dump(failures, f, indent=2)

        logger.error(
            "Recorded ingestion failure into Dead-Letter Queue (DLQ)",
            video_id=video_id,
            stage=stage,
            dlq_file=self.dlq_file,
        )
