"""Application ports interfaces package index.

Exposes pure abstract classes defining systemic contracts for repositories, gateways,
and execution helpers.
"""

from cartoonmind.application.interfaces.database import (
    IMemoryRepository,
    IMetadataRepository,
)
from cartoonmind.application.interfaces.embeddings import IEmbeddingService
from cartoonmind.application.interfaces.evaluation import IEvaluationService
from cartoonmind.application.interfaces.guardrails import IGuardrailService
from cartoonmind.application.interfaces.llm import IModelGateway
from cartoonmind.application.interfaces.plugin import IPluginManager
from cartoonmind.application.interfaces.recommendations import (
    IRecommendationRepository,
)
from cartoonmind.application.interfaces.transcripts import ITranscriptRepository

__all__ = [
    "IMetadataRepository",
    "IMemoryRepository",
    "ITranscriptRepository",
    "IRecommendationRepository",
    "IModelGateway",
    "IEmbeddingService",
    "IGuardrailService",
    "IPluginManager",
    "IEvaluationService",
]
