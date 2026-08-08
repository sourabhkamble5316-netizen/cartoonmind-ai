"""Dependency Injection Container.

Defines the core wiring container for the Clean Architecture dependency
injection structure, allowing dependencies to be swapped for tests.
"""

from typing import Any

import structlog

from cartoonmind.config import Settings
from cartoonmind.infrastructure.database.chroma import ChromaConnectionManager
from cartoonmind.infrastructure.database.postgres import PostgresConnectionManager
from cartoonmind.infrastructure.database.redis_client import RedisConnectionManager
from cartoonmind.interfaces.repositories import RepositoryFactory

logger = structlog.get_logger()


class Container:
    """Dependency injection registry for CartoonMind AI backend.

    Holds references to core database connection drivers and registers
    application use-cases and service adapters.
    """

    def __init__(self, settings: Settings) -> None:
        """Initializes the container with loaded configuration settings.

        Args:
            settings: Loaded configuration settings instance.
        """
        self.settings = settings

        # Database connection managers
        self.postgres_manager = PostgresConnectionManager(settings.DATABASE_URL)
        self.redis_manager = RedisConnectionManager(settings.REDIS_URL)
        self.chroma_manager = ChromaConnectionManager(settings.CHROMA_PATH)

        # Initialize Repository Factory
        self.repository_factory = RepositoryFactory(self.postgres_manager)

        # Domain Repositories (Wired in Interfaces/Repositories layer)
        self.metadata_repository = self.repository_factory.create_metadata_repository()
        self.transcript_repository = (
            self.repository_factory.create_transcript_repository()
        )
        self.memory_repository = self.repository_factory.create_memory_repository()
        self.recommendation_repository = (
            self.repository_factory.create_recommendation_repository()
        )

        # Initialize Shared Google Client Factory
        from cartoonmind.infrastructure.google.client_factory import GoogleClientFactory

        self.google_client_factory = GoogleClientFactory(settings.GOOGLE_API_KEY)

        # 1. Initialize Model Gateway
        from cartoonmind.application.model_gateway import (
            GoogleProvider,
            LocalMockProvider,
            MemoryGatewayCache,
            ModelGateway,
            ModelRouter,
            ProviderRegistry,
            RateLimiter,
            TokenCounter,
        )

        mg_registry = ProviderRegistry()
        self.mock_provider = LocalMockProvider()
        mg_registry.register("mock", self.mock_provider)

        if settings.ENABLE_MOCK_LLM:
            logger.info(
                "ENABLE_MOCK_LLM=true. Wiring LocalMockProvider as primary provider."
            )
            mg_registry.register("google", self.mock_provider)
        else:
            mg_google = GoogleProvider(
                settings.GOOGLE_API_KEY,
                client_factory=self.google_client_factory,
            )
            mg_registry.register("google", mg_google)

        self.model_gateway = ModelGateway(
            router=ModelRouter(),
            registry=mg_registry,
            cache=MemoryGatewayCache(),
            rate_limiter=RateLimiter(requests_per_minute=60),
            token_counter=TokenCounter(),
            fallback_provider=self.mock_provider,
        )

        # 2. Initialize Embedding Service
        from cartoonmind.application.embedding import (
            EmbeddingBatcher,
            EmbeddingRegistry,
            EmbeddingRouter,
            EmbeddingService,
            GoogleEmbeddingProvider,
            MemoryEmbeddingCache,
        )

        emb_registry = EmbeddingRegistry()
        emb_google = GoogleEmbeddingProvider(
            settings.GOOGLE_API_KEY,
            client_factory=self.google_client_factory,
        )
        emb_registry.register("google", emb_google)
        self.embedding_service = EmbeddingService(
            router=EmbeddingRouter(),
            registry=emb_registry,
            cache=MemoryEmbeddingCache(),
            batcher=EmbeddingBatcher(),
        )

        # 3. Initialize Planner Service
        from cartoonmind.application.planner import Planner, PlannerService

        self.planner = Planner(model_gateway=self.model_gateway)
        self.planner_service = PlannerService(planner=self.planner)

        # Initialize Background Jobs and Rate Limiter
        from cartoonmind.interfaces.api.background_jobs import (
            FastAPIBackgroundJobManager,
        )
        from cartoonmind.interfaces.api.rate_limiter import InMemoryRateLimiter

        self.background_job_manager = FastAPIBackgroundJobManager()
        self.rate_limiter = InMemoryRateLimiter()

        # Initialize Chroma Vector Store Adapter
        from cartoonmind.infrastructure.database.chroma_vector_store import (
            ChromaVectorStore,
        )

        self.chroma_vector_store = ChromaVectorStore(
            connection_manager=self.chroma_manager,
            active_embedding_model=settings.EMBEDDING_MODEL,
        )

        # Initialize Transcript Indexer
        from cartoonmind.application.retrieval.indexer import TranscriptIndexer

        self.indexer = TranscriptIndexer(
            embedding_service=self.embedding_service,
            vector_store=self.chroma_vector_store,
        )

        # 4. Initialize Retrieval Service
        from cartoonmind.application.retrieval import (
            BM25Retriever,
            DenseRetriever,
            HybridRetriever,
            MemoryRetrievalCache,
            MetadataRetriever,
            ParentChildRetriever,
            QueryRewriter,
            ReciprocalRankFusion,
            Reranker,
            RetrievalService,
        )

        dense_ret = DenseRetriever(
            self.embedding_service,
            self.chroma_vector_store,
        )
        rerank_util = Reranker()
        hybrid_ret = HybridRetriever(
            metadata_retriever=MetadataRetriever(),
            bm25_retriever=BM25Retriever(),
            dense_retriever=dense_ret,
            parent_child_retriever=ParentChildRetriever(self.transcript_repository),
            fusion=ReciprocalRankFusion(),
            reranker=rerank_util,
        )
        self.retrieval_service = RetrievalService(
            query_rewriter=QueryRewriter(),
            hybrid_retriever=hybrid_ret,
            cache=MemoryRetrievalCache(),
        )

        # 5. Initialize Memory Service
        from cartoonmind.application.memory import (
            MemoryManager,
            MemoryMemoryCache,
            MemoryPruner,
            MemoryRanker,
            MemoryRetriever,
            MemorySelector,
            MemoryService,
            MemorySummarizer,
        )
        from cartoonmind.application.memory.memory_policy import MemoryPolicy

        mem_policy = MemoryPolicy()
        mem_ret = MemoryRetriever(self.memory_repository)
        mem_mgr = MemoryManager(
            selector=MemorySelector(),
            retriever=mem_ret,
            ranker=MemoryRanker(mem_policy.ranking),
            summarizer=MemorySummarizer(mem_policy.summarization),
            pruner=MemoryPruner(mem_policy.pruning),
        )
        self.memory_service = MemoryService(
            manager=mem_mgr,
            cache=MemoryMemoryCache(),
        )

        # 6. Initialize Generator Service
        from cartoonmind.application.generator import (
            CitationBuilder as GenCitationBuilder,
        )
        from cartoonmind.application.generator import (
            GeneratorManager,
            GeneratorPipeline,
            GeneratorService,
            MemoryGeneratorCache,
        )
        from cartoonmind.application.generator import (
            PromptBuilder as GenPromptBuilder,
        )
        from cartoonmind.application.generator import (
            ResponseFormatter as GenResponseFormatter,
        )
        from cartoonmind.application.generator import (
            ResponseValidator as GenResponseValidator,
        )
        from cartoonmind.application.generator.generator_policy import GeneratorPolicy

        gen_policy = GeneratorPolicy()
        gen_pipeline = GeneratorPipeline(
            model_gateway=self.model_gateway,
            prompt_builder=GenPromptBuilder(gen_policy.prompt),
            validator=GenResponseValidator(gen_policy.validation),
            citation_builder=GenCitationBuilder(),
            formatter=GenResponseFormatter(),
        )
        self.generator_service = GeneratorService(
            manager=GeneratorManager(pipeline=gen_pipeline),
            cache=MemoryGeneratorCache(),
        )

        # 7. Initialize Guardrail Service
        from cartoonmind.application.guardrails import (
            GuardrailManager,
            GuardrailPipeline,
            GuardrailService,
            GuardrailsPolicy,
            InputModerator,
            MemoryGuardrailCache,
            OutputModerator,
            TopicFilter,
        )

        grd_policy = GuardrailsPolicy()
        grd_pipeline = GuardrailPipeline(
            input_moderator=InputModerator(grd_policy.safety),
            output_moderator=OutputModerator(grd_policy.safety),
            topic_filter=TopicFilter(grd_policy.topic),
        )
        self.guardrail_service = GuardrailService(
            manager=GuardrailManager(pipeline=grd_pipeline),
            cache=MemoryGuardrailCache(),
        )

        # 8. Initialize Evaluation Service
        from cartoonmind.application.evaluation import (
            BenchmarkManager,
            EvaluationManager,
            EvaluationPipeline,
            EvaluationPolicy,
            EvaluationService,
            MemoryEvaluationCache,
            MetricsEngine,
        )

        eval_policy = EvaluationPolicy()
        eval_pipeline = EvaluationPipeline(
            metrics_engine=MetricsEngine(eval_policy.thresholds),
            benchmark_manager=BenchmarkManager(eval_policy.benchmark),
        )
        self.evaluation_service = EvaluationService(
            manager=EvaluationManager(pipeline=eval_pipeline),
            cache=MemoryEvaluationCache(),
        )

        # 9. Initialize Graph Node Registry and Register Nodes
        from cartoonmind.application.runtime import AIRuntime, PipelineStage
        from cartoonmind.application.runtime.graph.builder import GraphBuilder
        from cartoonmind.application.runtime.graph.compiler import GraphCompiler
        from cartoonmind.application.runtime.graph.executor import (
            LangGraphPipelineExecutor,
        )
        from cartoonmind.application.runtime.graph.nodes import (
            EvaluateNode,
            FinalizeNode,
            GenerateNode,
            InitializeNode,
            InputGuardrailsNode,
            LoadMemoryNode,
            OutputGuardrailsNode,
            PlannerNode,
            RerankNode,
            RetrieveNode,
        )
        from cartoonmind.application.runtime.graph.registry import NodeRegistry

        self.node_registry = NodeRegistry()
        self.node_registry.register(PipelineStage.INITIALIZE, InitializeNode())
        self.node_registry.register(
            PipelineStage.INPUT_GUARDRAILS,
            InputGuardrailsNode(self.guardrail_service),
        )
        self.node_registry.register(
            PipelineStage.LOAD_MEMORY, LoadMemoryNode(self.memory_service)
        )
        self.node_registry.register(
            PipelineStage.PLAN, PlannerNode(self.planner_service)
        )
        self.node_registry.register(
            PipelineStage.RETRIEVE, RetrieveNode(self.retrieval_service)
        )
        self.node_registry.register(PipelineStage.RERANK, RerankNode(rerank_util))
        self.node_registry.register(
            PipelineStage.GENERATE, GenerateNode(self.generator_service)
        )
        self.node_registry.register(
            PipelineStage.OUTPUT_GUARDRAILS,
            OutputGuardrailsNode(self.guardrail_service),
        )
        self.node_registry.register(
            PipelineStage.EVALUATE, EvaluateNode(self.evaluation_service)
        )
        self.node_registry.register(PipelineStage.FINALIZE, FinalizeNode())

        # 10. Compile LangGraph and wire AIRuntime
        self.graph_builder = GraphBuilder(self.node_registry)
        self.graph_compiler = GraphCompiler(self.graph_builder)
        self.compiled_graph = self.graph_compiler.compile()

        self.pipeline_executor = LangGraphPipelineExecutor(self.compiled_graph)
        self.ai_runtime = AIRuntime(self.pipeline_executor)

        # Placeholder Recommendations service
        self.recommendation_service: Any = None

        # 11. Initialize API Job Manager, Rate Limiter & Pipeline
        from cartoonmind.interfaces.api.background_jobs import (
            FastAPIBackgroundJobManager,
        )
        from cartoonmind.interfaces.api.rate_limiter import InMemoryRateLimiter

        self.background_job_manager = FastAPIBackgroundJobManager()
        self.rate_limiter = InMemoryRateLimiter()

        from cartoonmind.application.ingestion.ingestion_pipeline import (
            IngestionPipeline,
        )
        from cartoonmind.application.ingestion.transcript_chunker import (
            TranscriptChunker,
        )
        from cartoonmind.application.ingestion.transcript_extractor import (
            TranscriptExtractor,
        )
        from cartoonmind.infrastructure.ingestion.whisper_transcript_provider import (
            WhisperTranscriptProvider,
        )
        from cartoonmind.infrastructure.ingestion.youtube_discovery_service import (
            YouTubeDiscoveryService,
        )
        from cartoonmind.infrastructure.ingestion.youtube_transcript_provider import (
            YoutubeTranscriptProvider,
        )
        from cartoonmind.infrastructure.ingestion.yt_dlp_metadata_provider import (
            YtDlpMetadataProvider,
        )

        metadata_prov = YtDlpMetadataProvider()
        yt_trans_prov = YoutubeTranscriptProvider()
        whisp_trans_prov = WhisperTranscriptProvider()

        self.discovery_service = YouTubeDiscoveryService(
            metadata_provider=metadata_prov
        )
        self.transcript_extractor = TranscriptExtractor(
            providers=[yt_trans_prov, whisp_trans_prov]
        )
        self.document_processor = TranscriptChunker()

        from cartoonmind.application.ingestion.video_enricher import VideoEnricher

        self.video_enricher = VideoEnricher(
            model_gateway=self.model_gateway
        )

        self.ingestion_pipeline = IngestionPipeline(
            discovery_service=self.discovery_service,
            transcript_extractor=self.transcript_extractor,
            document_processor=self.document_processor,
            metadata_repository=self.metadata_repository,
            transcript_repository=self.transcript_repository,
            indexer=self.indexer,
            vector_store=self.chroma_vector_store,
            video_enricher=self.video_enricher,
        )

    async def initialize(self) -> None:
        """Asynchronously initializes database connections and client engines.

        This method should be called during the application lifespan startup.
        """
        logger.info("Initializing database connection manager lifecycles...")
        self.postgres_manager.initialize()
        try:
            await self.postgres_manager.create_tables()
        except Exception as e:
            logger.warning("Error creating database tables", error=str(e))
        self.redis_manager.initialize()
        self.chroma_manager.initialize()
        logger.info("Database connection managers successfully initialized.")

    async def shutdown(self) -> None:
        """Asynchronously closes open connections and client engines.

        This method should be called during the application lifespan shutdown.
        """
        logger.info("Starting database connection shutdown sequences...")
        if self.model_gateway:
            try:
                await self.model_gateway.close()
            except Exception as e:
                logger.warning("Error closing ModelGateway providers", error=str(e))

        if self.google_client_factory:
            try:
                await self.google_client_factory.close()
            except Exception as e:
                logger.warning("Error closing GoogleClientFactory", error=str(e))

        if self.chroma_vector_store:
            try:
                await self.chroma_vector_store.close()
            except Exception as e:
                logger.warning("Error closing ChromaVectorStore", error=str(e))

        if hasattr(self, "background_job_manager") and self.background_job_manager:
            try:
                await self.background_job_manager.cancel_all_jobs()
            except Exception as e:
                logger.warning("Error closing background job manager", error=str(e))

        await self.postgres_manager.shutdown()
        await self.redis_manager.shutdown()
        logger.info("Database connections successfully closed.")
