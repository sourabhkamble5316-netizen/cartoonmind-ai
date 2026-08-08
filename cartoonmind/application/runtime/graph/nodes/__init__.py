"""LangGraph node execution handlers.

Provides concrete implementations for the execution nodes mapped to the runtime
pipeline stages.
"""

from abc import ABC, abstractmethod
from typing import Any

import structlog

from cartoonmind.application.evaluation.evaluation_models import EvaluationRequest
from cartoonmind.application.evaluation.evaluation_service import EvaluationService
from cartoonmind.application.generator.generator_models import (
    GenerationRequest,
    GeneratorResult,
)
from cartoonmind.application.generator.generator_service import GeneratorService
from cartoonmind.application.guardrails.guardrails_models import GuardrailRequest
from cartoonmind.application.guardrails.guardrails_service import GuardrailService
from cartoonmind.application.memory.memory_models import (
    MemoryMetadata,
    MemoryQuery,
    MemoryResult,
    MemoryStatistics,
)
from cartoonmind.application.memory.memory_service import MemoryService
from cartoonmind.application.planner.planner_models import PlannerResult
from cartoonmind.application.planner.planner_service import PlannerService
from cartoonmind.application.retrieval import Reranker
from cartoonmind.application.retrieval.retrieval_models import (
    RetrievalMetadata,
    RetrievalResult,
    RetrievalStatistics,
)
from cartoonmind.application.retrieval.retrieval_service import RetrievalService
from cartoonmind.application.runtime.context import RuntimeContext
from cartoonmind.application.runtime.graph.graph import GraphState
from cartoonmind.application.runtime.pipeline import PipelineStage
from cartoonmind.domain.models import CorrelationId, RequestId, Score

logger = structlog.get_logger()


class IBaseNode(ABC):
    """Abstract Port representing a generic LangGraph node execution step."""

    @abstractmethod
    async def execute(self, state: GraphState) -> dict[str, Any]:
        """Runs processing tasks for the node and updates graph state.

        Args:
            state: Current state graph data dictionary.

        Returns:
            dict[str, Any]: State changes to update.
        """
        pass


class InitializeNode(IBaseNode):
    """Initializes session variables and logging contexts."""

    async def execute(self, state: GraphState) -> dict[str, Any]:
        if state["current_stage"] != PipelineStage.INITIALIZE:
            return {}

        logger.info(
            "InitializeNode execution triggered",
            request_id=state["request_id"],
        )
        # Perform basic initialization setup tasks
        return {"state_data": {"initialized": True}}


class InputGuardrailsNode(IBaseNode):
    """Executes pre-LLM safety checks and classification on user prompts."""

    def __init__(self, guardrail_service: GuardrailService) -> None:
        """Initializes with guardrails service.

        Args:
            guardrail_service: Active safety guardrail service instance.
        """
        self.guardrail_service = guardrail_service

    async def execute(self, state: GraphState) -> dict[str, Any]:
        if state["current_stage"] != PipelineStage.INPUT_GUARDRAILS:
            return {}

        logger.info(
            "InputGuardrailsNode execution triggered", request_id=state["request_id"]
        )
        req = GuardrailRequest(
            text=state["user_query"],
            session_id=state["request_id"],
            stage="input_moderation",
        )
        res = await self.guardrail_service.validate_request(req)
        return {"state_data": {"input_guardrails_result": res.model_dump()}}


class LoadMemoryNode(IBaseNode):
    """Loads session conversation message history and semantic facts."""

    def __init__(self, memory_service: MemoryService) -> None:
        """Initializes with memory service.

        Args:
            memory_service: Active memory service instance.
        """
        self.memory_service = memory_service

    async def execute(self, state: GraphState) -> dict[str, Any]:
        if state["current_stage"] != PipelineStage.LOAD_MEMORY:
            return {}

        logger.info(
            "LoadMemoryNode execution triggered",
            request_id=state["request_id"],
        )
        conv = state["context_data"].get("conversation")
        session_id = getattr(conv, "id", None) or state["request_id"]

        query = MemoryQuery(
            query_text=state["user_query"],
            session_id=session_id,
            top_k=5,
        )
        res = await self.memory_service.get_relevant_memories(query)
        return {"state_data": {"memory_result": res.model_dump()}}


class PlannerNode(IBaseNode):
    """Decomposes complex user queries into metadata filters and search plans."""

    def __init__(self, planner_service: PlannerService) -> None:
        """Initializes with planner service.

        Args:
            planner_service: Active planner service instance.
        """
        self.planner_service = planner_service

    async def execute(self, state: GraphState) -> dict[str, Any]:
        if state["current_stage"] != PipelineStage.PLAN:
            return {}

        logger.info("PlannerNode execution triggered", request_id=state["request_id"])
        context_data = state["context_data"]
        context = RuntimeContext(
            request_id=RequestId(value=state["request_id"]),
            correlation_id=CorrelationId(value=state["correlation_id"]),
            user_query=state["user_query"],
            conversation=context_data["conversation"],
            user_preferences=context_data["preferences"],
            developer_mode=context_data["developer_mode"],
            configuration_snapshot=context_data["configuration_snapshot"],
        )
        res = await self.planner_service.plan(state["user_query"], context)
        return {"state_data": {"planner_result": res.model_dump()}}


class RetrieveNode(IBaseNode):
    """Retrieves document transcript segments matching search queries."""

    def __init__(self, retrieval_service: RetrievalService) -> None:
        """Initializes with retrieval service.

        Args:
            retrieval_service: Active retrieval service instance.
        """
        self.retrieval_service = retrieval_service

    async def execute(self, state: GraphState) -> dict[str, Any]:
        if state["current_stage"] != PipelineStage.RETRIEVE:
            return {}

        logger.info("RetrieveNode execution triggered", request_id=state["request_id"])
        planner_data = state["state_data"].get("planner_result")
        if planner_data:
            plan = PlannerResult.model_validate(planner_data)
        else:
            plan = PlannerResult(
                success=True,
                intent="search",
                query_rewrite=state["user_query"],
                confidence=Score(value=1.0),
                reasoning="Fallback plan.",
            )

        res = await self.retrieval_service.retrieve(state["user_query"], plan)
        return {"state_data": {"retrieval_result": res.model_dump()}}


class RerankNode(IBaseNode):
    """Reranks retrieved document chunks using semantic similarity scorers."""

    def __init__(self, reranker: Reranker) -> None:
        """Initializes with reranker utility.

        Args:
            reranker: Active reranking strategy component.
        """
        self.reranker = reranker

    async def execute(self, state: GraphState) -> dict[str, Any]:
        if state["current_stage"] != PipelineStage.RERANK:
            return {}

        logger.info("RerankNode execution triggered", request_id=state["request_id"])
        ret_data = state["state_data"].get("retrieval_result")
        if not ret_data:
            return {}

        ret_res = RetrievalResult.model_validate(ret_data)
        reranked = await self.reranker.rerank(state["user_query"], ret_res.candidates)
        ret_res.candidates = reranked
        return {"state_data": {"retrieval_result": ret_res.model_dump()}}


class GenerateNode(IBaseNode):
    """Synthesizes structured LLM responses using memories and transcripts."""

    def __init__(self, generator_service: GeneratorService) -> None:
        """Initializes with generator service.

        Args:
            generator_service: Active response generator service instance.
        """
        self.generator_service = generator_service

    async def execute(self, state: GraphState) -> dict[str, Any]:
        if state["current_stage"] != PipelineStage.GENERATE:
            return {}

        logger.info("GenerateNode execution triggered", request_id=state["request_id"])
        plan_data = state["state_data"].get("planner_result")
        ret_data = state["state_data"].get("retrieval_result")
        mem_data = state["state_data"].get("memory_result")

        plan = (
            PlannerResult.model_validate(plan_data)
            if plan_data
            else PlannerResult(
                success=True,
                intent="search",
                query_rewrite=state["user_query"],
                confidence=Score(value=1.0),
                reasoning="Fallback plan.",
            )
        )
        retrieval = (
            RetrievalResult.model_validate(ret_data)
            if ret_data
            else RetrievalResult(
                success=True,
                candidates=[],
                metadata=RetrievalMetadata(
                    query=state["user_query"],
                    statistics=RetrievalStatistics(
                        total_candidates=0,
                        dense_candidates=0,
                        sparse_candidates=0,
                        latency_seconds=0.0,
                        cache_hit=False,
                    ),
                ),
            )
        )
        memory = (
            MemoryResult.model_validate(mem_data)
            if mem_data
            else MemoryResult(
                success=True,
                memories=[],
                summary=None,
                metadata=MemoryMetadata(
                    query=state["user_query"],
                    statistics=MemoryStatistics(
                        total_candidates=0,
                        returned_candidates=0,
                        latency_seconds=0.0,
                        cache_hit=False,
                    ),
                ),
            )
        )

        gen_req = GenerationRequest(
            query=state["user_query"],
            planner_result=plan,
            retrieval_result=retrieval,
            memory_result=memory,
        )
        res = await self.generator_service.generate_response(gen_req)
        return {"state_data": {"generator_result": res.model_dump()}}


class OutputGuardrailsNode(IBaseNode):
    """Executes post-generation safety moderation checks on LLM answers."""

    def __init__(self, guardrail_service: GuardrailService) -> None:
        """Initializes with guardrails service.

        Args:
            guardrail_service: Active safety guardrail service instance.
        """
        self.guardrail_service = guardrail_service

    async def execute(self, state: GraphState) -> dict[str, Any]:
        if state["current_stage"] != PipelineStage.OUTPUT_GUARDRAILS:
            return {}

        logger.info(
            "OutputGuardrailsNode execution triggered", request_id=state["request_id"]
        )
        gen_data = state["state_data"].get("generator_result")
        gen_res = GeneratorResult.model_validate(gen_data) if gen_data else None
        answer_text = (
            gen_res.answer.formatted_content if (gen_res and gen_res.answer) else ""
        )

        req = GuardrailRequest(
            text=answer_text,
            session_id=state["request_id"],
            stage="output_moderation",
        )
        res = await self.guardrail_service.validate_request(req)
        return {"state_data": {"output_guardrails_result": res.model_dump()}}


class EvaluateNode(IBaseNode):
    """Calculates accuracy, precision, and faithfulness scores for validation."""

    def __init__(self, evaluation_service: EvaluationService) -> None:
        """Initializes with evaluation service.

        Args:
            evaluation_service: Active evaluation service instance.
        """
        self.evaluation_service = evaluation_service

    async def execute(self, state: GraphState) -> dict[str, Any]:
        if state["current_stage"] != PipelineStage.EVALUATE:
            return {}

        logger.info("EvaluateNode execution triggered", request_id=state["request_id"])
        gen_data = state["state_data"].get("generator_result")
        ret_data = state["state_data"].get("retrieval_result")

        gen_res = GeneratorResult.model_validate(gen_data) if gen_data else None
        ret_res = RetrievalResult.model_validate(ret_data) if ret_data else None

        answer_text = (
            gen_res.answer.formatted_content if (gen_res and gen_res.answer) else ""
        )
        contexts = (
            [c.chunk.text for c in ret_res.candidates if c.chunk is not None]
            if (ret_res and ret_res.candidates)
            else []
        )

        eval_req = EvaluationRequest(
            query=state["user_query"],
            context_documents=contexts,
            answer=answer_text,
        )
        res = await self.evaluation_service.evaluate_run(eval_req)
        return {"state_data": {"evaluation_result": res.model_dump()}}


class FinalizeNode(IBaseNode):
    """Aggregates outcomes, logging metadata, and compiles final traces."""

    async def execute(self, state: GraphState) -> dict[str, Any]:
        if state["current_stage"] != PipelineStage.FINALIZE:
            return {}

        logger.info("FinalizeNode execution triggered", request_id=state["request_id"])
        return {"state_data": {"finalized": True}}
