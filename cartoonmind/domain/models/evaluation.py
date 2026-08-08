"""Domain entities representing RAG evaluation outcomes.

Defines structural models for validation reporting metrics.
"""

from datetime import datetime

from pydantic import BaseModel, Field

from cartoonmind.domain.models.search import Score


class EvaluationResult(BaseModel):
    """Domain model tracking retrieval and synthesis accuracy evaluation scores."""

    run_id: str = Field(min_length=1, max_length=128)
    faithfulness: Score
    answer_relevance: Score
    context_recall: Score
    context_precision: Score
    evaluated_at: datetime = Field(default_factory=datetime.utcnow)
