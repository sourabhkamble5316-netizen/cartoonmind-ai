"""Prompt Builder.

Assembles structured prompts from components without raw concatenation.
"""

import structlog

from cartoonmind.application.common import build_generator_prompt
from cartoonmind.application.generator.generator_models import (
    GenerationRequest,
    PromptContext,
    PromptSection,
)
from cartoonmind.application.generator.generator_policy import PromptPolicy

logger = structlog.get_logger()


class PromptBuilder:
    """Assembles prompt segments systematically using structured sections."""

    def __init__(self, policy: PromptPolicy) -> None:
        """Initializes prompt policy options.

        Args:
            policy: System prompt options configuration.
        """
        self.policy = policy

    def build_prompt(self, request: GenerationRequest) -> PromptContext:
        """Constructs prompt sections from structural request inputs.

        Args:
            request: Active generation request.

        Returns:
            PromptContext: Structured context model.
        """
        logger.debug("PromptBuilder initiating prompt block compilation")
        sections: list[PromptSection] = []

        # 1. System Prompt
        sys_prompt = build_generator_prompt()
        sections.append(PromptSection(header="System Prompt", content=sys_prompt))

        # 2. Planner Analysis
        if self.policy.include_planner_reasoning:
            planner_content = (
                f"Intent: {request.planner_result.intent}\n"
                f"Query Rewrite: {request.planner_result.query_rewrite}\n"
                f"Reasoning: {request.planner_result.reasoning}"
            )
            sections.append(
                PromptSection(header="Planner Analysis", content=planner_content)
            )

        # 3. Retrieved Transcript Context
        doc_elements = []
        candidates = request.retrieval_result.candidates
        limit = self.policy.max_retrieved_documents
        for idx, cand in enumerate(candidates[:limit]):
            video_title = cand.video.title
            start_t = cand.chunk.timestamps.start_seconds if cand.chunk else 0.0
            snippet = cand.chunk.text if cand.chunk else ""
            doc_elements.append(
                f"[Doc {idx}]:\n"
                f"Title: {video_title} (ID: {cand.video.id.value})\n"
                f"Timestamp: {start_t}s\n"
                f"Content: {snippet}"
            )
        doc_content = (
            "\n\n".join(doc_elements)
            if doc_elements
            else "No retrieved context available."
        )
        sections.append(
            PromptSection(header="Retrieved Video Context", content=doc_content)
        )

        # 4. Retrieved Memories
        mem_elements = []
        memories = request.memory_result.memories
        for idx, mem in enumerate(memories):
            mem_elements.append(f"[Mem {idx}]: {mem.content} (Type: {mem.memory_type})")
        mem_content = (
            "\n".join(mem_elements) if mem_elements else "No retrieved memory contexts."
        )
        sections.append(
            PromptSection(header="Retrieved Memory Context", content=mem_content)
        )

        # 5. Instructions
        instructions = (
            "CRITICAL GROUNDED RAG INSTRUCTIONS:\n"
            "1. You MUST answer the user's question ONLY using the retrieved "
            "transcript context provided under 'Retrieved Video Context'.\n"
            "2. If the retrieved context is empty, or does NOT contain sufficient "
            "details or facts to answer the question, state explicitly: 'The "
            "retrieved video transcripts do not contain information to answer this "
            "question.'\n"
            "3. Do NOT make up facts, assume details, or invent any answers "
            "outside the retrieved transcript context.\n"
            "4. Include inline citations like [Doc X] to reference the retrieved "
            "source chunks used in your answer."
        )
        sections.append(PromptSection(header="Instructions", content=instructions))

        # 6. User Query
        sections.append(PromptSection(header="User Query", content=request.query))

        logger.info("PromptBuilder completed block compilation", sections=len(sections))
        return PromptContext(sections=sections)
