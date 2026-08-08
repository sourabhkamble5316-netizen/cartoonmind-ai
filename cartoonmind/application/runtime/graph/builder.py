"""LangGraph workflow builder.

Builds the StateGraph structure, registers nodes wrapper handlers,
and wires sequential edges.
"""

from typing import Any

import structlog
from langgraph.graph import END, StateGraph

from cartoonmind.application.runtime.graph.graph import GraphState
from cartoonmind.application.runtime.graph.registry import NodeRegistry
from cartoonmind.application.runtime.pipeline import PipelineStage

logger = structlog.get_logger()


class GraphBuilder:
    """Builder class constructing the LangGraph execution flow."""

    def __init__(self, registry: NodeRegistry) -> None:
        """Initializes with the node registry instance.

        Args:
            registry: Node registry instance.
        """
        self.registry = registry

    def build(self) -> StateGraph[GraphState]:
        """Builds and wires the StateGraph.

        Returns:
            StateGraph: Wired uncompiled LangGraph workflow.
        """
        logger.info("Building LangGraph StateGraph workflow...")
        workflow = StateGraph(GraphState)

        # Define wrapper runners matching LangGraph expectations
        async def run_initialize(state: GraphState) -> dict[str, Any]:
            node = self.registry.get(PipelineStage.INITIALIZE)
            if node:
                return await node.execute(state)
            return {}

        async def run_input_guardrails(state: GraphState) -> dict[str, Any]:
            node = self.registry.get(PipelineStage.INPUT_GUARDRAILS)
            if node:
                return await node.execute(state)
            return {}

        async def run_load_memory(state: GraphState) -> dict[str, Any]:
            node = self.registry.get(PipelineStage.LOAD_MEMORY)
            if node:
                return await node.execute(state)
            return {}

        async def run_plan(state: GraphState) -> dict[str, Any]:
            node = self.registry.get(PipelineStage.PLAN)
            if node:
                return await node.execute(state)
            return {}

        async def run_retrieve(state: GraphState) -> dict[str, Any]:
            node = self.registry.get(PipelineStage.RETRIEVE)
            if node:
                return await node.execute(state)
            return {}

        async def run_rerank(state: GraphState) -> dict[str, Any]:
            node = self.registry.get(PipelineStage.RERANK)
            if node:
                return await node.execute(state)
            return {}

        async def run_generate(state: GraphState) -> dict[str, Any]:
            node = self.registry.get(PipelineStage.GENERATE)
            if node:
                return await node.execute(state)
            return {}

        async def run_output_guardrails(state: GraphState) -> dict[str, Any]:
            node = self.registry.get(PipelineStage.OUTPUT_GUARDRAILS)
            if node:
                return await node.execute(state)
            return {}

        async def run_evaluate(state: GraphState) -> dict[str, Any]:
            node = self.registry.get(PipelineStage.EVALUATE)
            if node:
                return await node.execute(state)
            return {}

        async def run_finalize(state: GraphState) -> dict[str, Any]:
            node = self.registry.get(PipelineStage.FINALIZE)
            if node:
                return await node.execute(state)
            return {}

        # Add Nodes to workflow
        workflow.add_node(PipelineStage.INITIALIZE, run_initialize)
        workflow.add_node(PipelineStage.INPUT_GUARDRAILS, run_input_guardrails)
        workflow.add_node(PipelineStage.LOAD_MEMORY, run_load_memory)
        workflow.add_node(PipelineStage.PLAN, run_plan)
        workflow.add_node(PipelineStage.RETRIEVE, run_retrieve)
        workflow.add_node(PipelineStage.RERANK, run_rerank)
        workflow.add_node(PipelineStage.GENERATE, run_generate)
        workflow.add_node(PipelineStage.OUTPUT_GUARDRAILS, run_output_guardrails)
        workflow.add_node(PipelineStage.EVALUATE, run_evaluate)
        workflow.add_node(PipelineStage.FINALIZE, run_finalize)

        # Wire edges sequentially
        workflow.set_entry_point(PipelineStage.INITIALIZE)
        workflow.add_edge(PipelineStage.INITIALIZE, PipelineStage.INPUT_GUARDRAILS)
        workflow.add_edge(PipelineStage.INPUT_GUARDRAILS, PipelineStage.LOAD_MEMORY)
        workflow.add_edge(PipelineStage.LOAD_MEMORY, PipelineStage.PLAN)
        workflow.add_edge(PipelineStage.PLAN, PipelineStage.RETRIEVE)
        workflow.add_edge(PipelineStage.RETRIEVE, PipelineStage.RERANK)
        workflow.add_edge(PipelineStage.RERANK, PipelineStage.GENERATE)
        workflow.add_edge(PipelineStage.GENERATE, PipelineStage.OUTPUT_GUARDRAILS)
        workflow.add_edge(PipelineStage.OUTPUT_GUARDRAILS, PipelineStage.EVALUATE)
        workflow.add_edge(PipelineStage.EVALUATE, PipelineStage.FINALIZE)
        workflow.add_edge(PipelineStage.FINALIZE, END)

        return workflow
