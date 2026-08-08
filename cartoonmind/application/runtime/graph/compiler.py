"""LangGraph workflow compiler.

Compiles the uncompiled StateGraph structure into an executable graph client.
"""

from typing import Any

import structlog

from cartoonmind.application.runtime.graph.builder import GraphBuilder

logger = structlog.get_logger()


class GraphCompiler:
    """Compiler class for LangGraph workflows."""

    def __init__(self, builder: GraphBuilder) -> None:
        """Initializes with the workflow builder.

        Args:
            builder: Graph builder instance.
        """
        self.builder = builder

    def compile(self) -> Any:
        """Compiles the StateGraph into an executable graph.

        Returns:
            Any: Compiled executable graph client.
        """
        logger.info("Compiling LangGraph workflow...")
        uncompiled_graph = self.builder.build()
        compiled_graph = uncompiled_graph.compile()
        logger.info("LangGraph workflow compiled successfully.")
        return compiled_graph
