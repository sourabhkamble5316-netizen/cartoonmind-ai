"""AI Runtime tracking state.

Defines the mutable state tracking executions timelines, stage transitions,
and errors during a request.
"""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from cartoonmind.application.runtime.pipeline import PipelineStage
from cartoonmind.domain.models import AgentStatus


class RuntimeState(BaseModel):
    """Mutable request tracking execution state."""

    current_stage: PipelineStage = Field(default=PipelineStage.INITIALIZE)
    previous_stage: PipelineStage | None = Field(default=None)
    status: AgentStatus = Field(default=AgentStatus.IDLE)
    started_at: datetime = Field(default_factory=datetime.utcnow)
    finished_at: datetime | None = Field(default=None)
    duration_seconds: float = Field(default=0.0)
    metadata: dict[str, Any] = Field(default_factory=dict)
    errors: list[str] = Field(default_factory=list)
    event_timeline: list[dict[str, Any]] = Field(default_factory=list)

    def transition_to(self, new_stage: PipelineStage) -> None:
        """Transitions execution tracking to a new pipeline stage.

        Args:
            new_stage: Target pipeline stage.
        """
        self.previous_stage = self.current_stage
        self.current_stage = new_stage
        now = datetime.utcnow()
        self.duration_seconds = (now - self.started_at).total_seconds()
        self.event_timeline.append(
            {
                "timestamp": now.isoformat(),
                "action": "transition_stage",
                "from_stage": str(self.previous_stage),
                "to_stage": str(self.current_stage),
            }
        )

    def complete(self) -> None:
        """Sets execution status to completed."""
        self.status = AgentStatus.COMPLETED
        self.finished_at = datetime.utcnow()
        self.duration_seconds = (self.finished_at - self.started_at).total_seconds()
        self.event_timeline.append(
            {
                "timestamp": self.finished_at.isoformat(),
                "action": "execution_completed",
                "duration": self.duration_seconds,
            }
        )

    def fail(self, error_message: str) -> None:
        """Sets execution status to failed and logs errors.

        Args:
            error_message: Detailed failure explanation.
        """
        self.status = AgentStatus.FAILED
        self.errors.append(error_message)
        self.finished_at = datetime.utcnow()
        self.duration_seconds = (self.finished_at - self.started_at).total_seconds()
        self.event_timeline.append(
            {
                "timestamp": self.finished_at.isoformat(),
                "action": "execution_failed",
                "error": error_message,
                "duration": self.duration_seconds,
            }
        )
