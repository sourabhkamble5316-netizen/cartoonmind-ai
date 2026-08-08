"""LangGraph Node Registry.

Provides central lookup registries mapping stage keys to concrete
Node execution instances.
"""

import structlog

from cartoonmind.application.runtime.graph.nodes import IBaseNode

logger = structlog.get_logger()


class NodeRegistry:
    """Registry managing active node adapter instances."""

    def __init__(self) -> None:
        """Initializes the registry dict."""
        self._nodes: dict[str, IBaseNode] = {}

    def register(self, name: str, node: IBaseNode) -> None:
        """Registers a node instance.

        Args:
            name: Identifier string.
            node: Target executing node instance.
        """
        logger.debug("Registering graph execution node", name=name)
        self._nodes[name] = node

    def get(self, name: str) -> IBaseNode | None:
        """Lookup node handler from the registry.

        Args:
            name: Target identifier string.

        Returns:
            IBaseNode: Handled node instance, or None if missing.
        """
        return self._nodes.get(name)
