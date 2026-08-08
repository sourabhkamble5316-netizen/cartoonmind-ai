"""Domain entities representing recommendation operations.

Defines rules and metrics for video recommendations.
"""

from pydantic import BaseModel, Field

from cartoonmind.domain.models.search import Score
from cartoonmind.domain.models.video import Video, VideoId


class Recommendation(BaseModel):
    """Domain model representing a recommended video connection."""

    source_video_id: VideoId
    target_video: Video
    score: Score
    reasoning: str = Field(min_length=1, max_length=2048)
