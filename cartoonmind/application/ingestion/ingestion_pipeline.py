"""Main CartoonMind AI Production YouTube Ingestion Pipeline.

Orchestrates multi-stage video ingestion with independent stage checkpoints,
per-video isolation, streaming chunk indexing, and cancellation checks.
"""

import asyncio
import os
import time
import uuid
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any

import structlog

from cartoonmind.application.common.tracing import correlation_id_var, request_id_var
from cartoonmind.application.ingestion.ingestion_models import (
    ChunkingStrategy,
    DeadLetterQueue,
    IngestionCheckpoint,
    IngestionManifest,
    IngestionProgress,
    IngestionState,
    VideoIngestionResult,
)
from cartoonmind.application.ingestion.transcript_extractor import TranscriptExtractor
from cartoonmind.application.interfaces.database import IMetadataRepository
from cartoonmind.application.interfaces.discovery_service import IDiscoveryService
from cartoonmind.application.interfaces.document_processor import IDocumentProcessor
from cartoonmind.application.interfaces.transcripts import ITranscriptRepository
from cartoonmind.application.interfaces.vector_store import IVectorStore
from cartoonmind.application.retrieval.indexer import TranscriptIndexer
from cartoonmind.domain.models import (
    Channel,
    Transcript,
    TranscriptChunk,
    Video,
)

logger = structlog.get_logger()


class IngestionPipeline:
    """Enterprise ingestion pipeline orchestrator."""

    def __init__(
        self,
        discovery_service: IDiscoveryService,
        transcript_extractor: TranscriptExtractor,
        document_processor: IDocumentProcessor,
        metadata_repository: IMetadataRepository,
        transcript_repository: ITranscriptRepository,
        indexer: TranscriptIndexer,
        vector_store: IVectorStore,
        checkpoint_dir: str = "./data/checkpoints",
        manifest_dir: str = "./data/manifests",
        max_concurrency: int = 4,
        video_enricher: Any | None = None,
    ) -> None:
        """Initializes pipeline dependencies.

        Args:
            discovery_service: Discovery service for target URL resolution.
            transcript_extractor: Transcript extraction orchestrator.
            document_processor: Document chunking processor.
            metadata_repository: Relational metadata database repository.
            transcript_repository: Relational transcript database repository.
            indexer: Transcript indexer engine.
            vector_store: Vector database adapter.
            checkpoint_dir: Path for saving stage checkpoints.
            manifest_dir: Path for saving audit manifests.
            max_concurrency: Maximum concurrent video ingestion flights.
            video_enricher: Optional AI video enrichment service adapter.
        """
        self.discovery_service = discovery_service
        self.transcript_extractor = transcript_extractor
        self.document_processor = document_processor
        self.metadata_repository = metadata_repository
        self.transcript_repository = transcript_repository
        self.indexer = indexer
        self.vector_store = vector_store
        self.checkpoint_dir = checkpoint_dir
        self.manifest_dir = manifest_dir
        self.max_concurrency = max_concurrency
        self.video_enricher = video_enricher
        self.dlq = DeadLetterQueue()

        os.makedirs(self.checkpoint_dir, exist_ok=True)
        os.makedirs(self.manifest_dir, exist_ok=True)


    async def execute(
        self,
        target_url: str,
        namespace: str = "dev",
        collection_version: str = "v1",
        force_reindex: bool = False,
        chunk_size: int = 500,
        overlap: int = 50,
        chunking_strategy: ChunkingStrategy = ChunkingStrategy.SLIDING_WINDOW,
        ingestion_id: str | None = None,
        progress_callback: Callable[[IngestionProgress], None] | None = None,
        is_cancelled_callback: Callable[[], bool] | None = None,
    ) -> IngestionManifest:
        """Executes the complete end-to-end ingestion pipeline.

        Args:
            target_url: Source YouTube target URL.
            namespace: Environment tenant namespace prefix.
            collection_version: Collection target version tag.
            force_reindex: If True, re-indexes existing videos.
            chunk_size: Maximum characters per chunk.
            overlap: Character overlap between adjacent chunks.
            chunking_strategy: Chunking strategy policy.
            ingestion_id: Unique ingestion run identifier.
            progress_callback: Callback receiving progress updates.
            is_cancelled_callback: Callback returning True if cancellation requested.

        Returns:
            IngestionManifest: Completed audit manifest record.
        """
        ingest_id = ingestion_id or f"ingest_{uuid.uuid4().hex[:12]}"
        req_id = request_id_var.get("no-request-id")
        corr_id = correlation_id_var.get("no-correlation-id")

        logger.info(
            "IngestionStarted",
            ingestion_id=ingest_id,
            target_url=target_url,
            namespace=namespace,
            collection_version=collection_version,
            request_id=req_id,
            correlation_id=corr_id,
        )

        start_time = time.time()

        # 1. Target Resolution via DiscoveryService
        if progress_callback:
            progress_callback(
                IngestionProgress(
                    current_stage=IngestionState.VALIDATING,
                    completed_items=0,
                    total_items=1,
                    percentage=5.0,
                )
            )

        discovered_videos = await self.discovery_service.resolve_target(target_url)

        emb_model = str(
            getattr(self.indexer.embedding_service, "model_name", "text-embedding-004")
        )
        manifest = IngestionManifest(
            ingestion_id=ingest_id,
            target_url=target_url,
            namespace=namespace,
            collection_version=collection_version,
            embedding_model=emb_model,
            chunking_strategy=chunking_strategy,
            chunk_size=chunk_size,
            overlap=overlap,
            transcript_provider="TranscriptExtractor",
            total_videos=len(discovered_videos),
        )
        manifest.save_to_file(self.manifest_dir)

        # 2. Process discovered videos concurrently using Semaphore
        semaphore = asyncio.Semaphore(self.max_concurrency)
        completed_count = 0
        failed_count = 0

        async def worker(video: Video, index: int) -> VideoIngestionResult:
            async with semaphore:
                # Check cancellation before starting item
                if is_cancelled_callback and is_cancelled_callback():
                    logger.warning(
                        "Ingestion cancelled before starting item",
                        video_id=video.id.value,
                    )
                    return VideoIngestionResult(
                        video_id=video.id.value,
                        status=IngestionState.CANCELLED,
                        failure_reason="Job cancelled by user",
                    )

                res = await self._ingest_single_video(
                    video=video,
                    manifest=manifest,
                    force_reindex=force_reindex,
                    is_cancelled_callback=is_cancelled_callback,
                )
                return res

        tasks = [worker(v, idx) for idx, v in enumerate(discovered_videos)]
        results: list[VideoIngestionResult] = []

        for task_coro in asyncio.as_completed(tasks):
            res = await task_coro
            results.append(res)

            if res.status == IngestionState.COMPLETED:
                completed_count += 1
            elif res.status == IngestionState.FAILED:
                failed_count += 1

            # Report progress update
            processed_total = completed_count + failed_count
            tot_vids = max(1, len(discovered_videos))
            pct = min(99.0, (processed_total / tot_vids) * 90.0 + 10.0)
            elapsed = time.time() - start_time
            remaining_vids = len(discovered_videos) - processed_total
            est_rem = (
                (elapsed / processed_total) * remaining_vids
                if processed_total > 0
                else 0.0
            )

            if progress_callback:
                cur_stage = (
                    IngestionState.INDEXING_VECTOR_STORE
                    if processed_total < len(discovered_videos)
                    else IngestionState.COMPLETED
                )
                progress_callback(
                    IngestionProgress(
                        current_stage=cur_stage,
                        completed_items=completed_count,
                        total_items=len(discovered_videos),
                        percentage=round(pct, 1),
                        elapsed_seconds=round(elapsed, 2),
                        estimated_remaining_seconds=round(est_rem, 2),
                    )
                )

        # 3. Finalize Manifest & Events
        manifest.completed_videos = completed_count
        manifest.failed_videos = failed_count
        manifest.completed_at = datetime.now(UTC)
        manifest.save_to_file(self.manifest_dir)

        total_elapsed = time.time() - start_time
        event_name = (
            "IngestionCompleted"
            if failed_count == 0
            else "IngestionCompletedWithErrors"
        )
        logger.info(
            event_name,
            ingestion_id=ingest_id,
            total_videos=len(discovered_videos),
            completed_videos=completed_count,
            failed_videos=failed_count,
            elapsed_seconds=round(total_elapsed, 2),
            request_id=req_id,
            correlation_id=corr_id,
        )

        return manifest

    async def _ingest_single_video(
        self,
        video: Video,
        manifest: IngestionManifest,
        force_reindex: bool,
        is_cancelled_callback: Callable[[], bool] | None,
    ) -> VideoIngestionResult:
        """Ingests a single video with stage boundaries and independent checkpoints.

        Args:
            video: Target Video entity.
            manifest: Parent ingestion audit manifest.
            force_reindex: If True, re-indexes existing video.
            is_cancelled_callback: Cancellation check callback.

        Returns:
            VideoIngestionResult: Result record for this video item.
        """
        v_id = video.id.value
        item_start = time.time()
        req_id = request_id_var.get("no-request-id")
        corr_id = correlation_id_var.get("no-correlation-id")

        logger.info(
            "VideoStarted",
            video_id=v_id,
            request_id=req_id,
            correlation_id=corr_id,
        )

        # Load or initialize checkpoint
        checkpoint = IngestionCheckpoint.load(
            self.checkpoint_dir, manifest.ingestion_id, v_id
        ) or IngestionCheckpoint(ingestion_id=manifest.ingestion_id, video_id=v_id)

        try:
            # 1. Check Idempotency & Duplicates
            if not force_reindex:
                existing_video = await self.metadata_repository.get_by_id(video.id)
                if existing_video:
                    logger.info(
                        "Skipping duplicate video (already indexed)",
                        video_id=v_id,
                    )
                    return VideoIngestionResult(
                        video_id=v_id,
                        status=IngestionState.COMPLETED,
                        elapsed_seconds=round(time.time() - item_start, 2),
                    )

            # 2. Stage: Metadata Persistence (Retry count: 3)
            if "metadata" not in checkpoint.completed_stages:
                if self._is_cancelled(is_cancelled_callback):
                    return self._cancel_result(v_id, item_start)

                logger.debug("Executing Metadata stage", video_id=v_id)
                # Ensure dummy or parsed Channel exists
                channel = video.channel_id
                channel_obj = await self.metadata_repository.channel_lookup(channel)
                if not channel_obj:
                    await self.metadata_repository.save_channel(
                        Channel(id=channel, title="Default Channel")
                    )

                await self.metadata_repository.save_video(video)
                checkpoint.completed_stages.append("metadata")
                checkpoint.save(self.checkpoint_dir)
                logger.info("MetadataCompleted", video_id=v_id)

            # 3. Stage: Transcript Extraction (Retry count: 2)
            raw_snippets: list[dict[str, Any]] | None = checkpoint.transcript_raw
            if "transcript" not in checkpoint.completed_stages:
                if self._is_cancelled(is_cancelled_callback):
                    return self._cancel_result(v_id, item_start)

                logger.debug("Executing Transcript stage", video_id=v_id)
                res = await self.transcript_extractor.extract_transcript(video.id)
                snippets, prov_name = res
                raw_snippets = snippets
                checkpoint.transcript_raw = snippets
                checkpoint.completed_stages.append("transcript")
                checkpoint.save(self.checkpoint_dir)
                logger.info("TranscriptCompleted", video_id=v_id, provider=prov_name)

                # AI Metadata Enrichment Step (Generated once during ingestion)
                if self.video_enricher:
                    try:
                        full_text = " ".join([s.get("text", "") for s in raw_snippets if isinstance(s, dict)])
                        enrichment = await self.video_enricher.enrich_video(video, full_text)
                        import json
                        enrichment_json_str = json.dumps(enrichment)
                        if not video.description.startswith("[AI_ENRICHMENT]:"):
                            video.description = f"[AI_ENRICHMENT]: {enrichment_json_str}\n\n{video.description}"
                            await self.metadata_repository.save_video(video)
                    except Exception as e:
                        logger.warning("AI video enrichment step encountered error", video_id=v_id, error=str(e))

            if not raw_snippets:
                raise ValueError(f"No raw transcript snippets found for video {v_id}")

            # 4. Stage: Chunking & PostgreSQL Persistence
            chunks: list[TranscriptChunk] = []
            if "chunking" not in checkpoint.completed_stages:
                if self._is_cancelled(is_cancelled_callback):
                    return self._cancel_result(v_id, item_start)

                logger.debug("Executing Chunking stage", video_id=v_id)
                async for chunk in self.document_processor.process_document(
                    raw_content=raw_snippets,
                    video_id=video.id,
                    options={
                        "chunk_size": manifest.chunk_size,
                        "overlap": manifest.overlap,
                        "strategy": manifest.chunking_strategy,
                    },
                ):
                    chunks.append(chunk)

                if not chunks:
                    raise ValueError(f"Chunking produced 0 chunks for video {v_id}")

                # Save transcript & chunks to PostgreSQL
                transcript_obj = Transcript(video_id=video.id, chunks=chunks)
                await self.transcript_repository.save_transcript(transcript_obj)

                checkpoint.completed_stages.append("chunking")
                checkpoint.save(self.checkpoint_dir)
                logger.info("ChunkCompleted", video_id=v_id, chunk_count=len(chunks))
            else:
                # Reload chunks from database if resuming
                t_repo = self.transcript_repository
                chunks = await t_repo.get_transcript_chunks(video.id)

            # 5. Stage: Embedding & Vector Store Indexing (Retry count: 5)
            if "indexing" not in checkpoint.completed_stages:
                if self._is_cancelled(is_cancelled_callback):
                    return self._cancel_result(v_id, item_start)

                logger.debug("Executing Vector Indexing stage", video_id=v_id)
                if hasattr(self.vector_store, "get_collection_name_for_version"):
                    coll_name = self.vector_store.get_collection_name_for_version(
                        manifest.collection_version
                    )
                else:
                    coll_name = (
                        f"{manifest.namespace}_cartoons_{manifest.collection_version}"
                    )
                indexed_count = await self.indexer.index_chunks(
                    collection_name=coll_name,
                    chunks=chunks,
                    videos_metadata={v_id: video},
                    force_reindex=force_reindex,
                )

                checkpoint.completed_stages.append("indexing")
                checkpoint.save(self.checkpoint_dir)
                logger.info(
                    "IndexCompleted",
                    video_id=v_id,
                    indexed_count=indexed_count,
                )

            dur_sec = round(time.time() - item_start, 2)
            logger.info("VideoCompleted", video_id=v_id, duration_seconds=dur_sec)
            return VideoIngestionResult(
                video_id=v_id,
                status=IngestionState.COMPLETED,
                elapsed_seconds=dur_sec,
            )

        except Exception as e:
            err_msg = str(e)
            logger.error("IngestionFailed", video_id=v_id, error=err_msg)
            last_stage = (
                checkpoint.completed_stages[-1]
                if checkpoint.completed_stages
                else "validation"
            )
            self.dlq.record_failure(
                url=f"https://youtube.com/watch?v={v_id}",
                video_id=v_id,
                stage=last_stage,
                exception_msg=err_msg,
            )
            return VideoIngestionResult(
                video_id=v_id,
                status=IngestionState.FAILED,
                failure_reason=err_msg,
                elapsed_seconds=round(time.time() - item_start, 2),
            )

    def _is_cancelled(self, callback: Callable[[], bool] | None) -> bool:
        """Helper checking cancellation callback status."""
        return bool(callback and callback())

    def _cancel_result(self, video_id: str, start_time: float) -> VideoIngestionResult:
        """Helper creating cancelled VideoIngestionResult."""
        return VideoIngestionResult(
            video_id=video_id,
            status=IngestionState.CANCELLED,
            failure_reason="Task cancelled by user",
            elapsed_seconds=round(time.time() - start_time, 2),
        )
