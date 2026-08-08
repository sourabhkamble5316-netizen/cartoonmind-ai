"""Abstract Plugin Manager interface (Port).

Defines the contract for register loading and lifecycle management
of dynamic plugin modules.
"""

from abc import ABC, abstractmethod
from typing import Any

from cartoonmind.domain.models import Plugin


class IPluginManager(ABC):
    """Abstract Port representing dynamic plugin loader managers."""

    @abstractmethod
    async def register_plugin(self, plugin: Plugin) -> None:
        """Registers a new plugin to the central manifest registry database.

        Args:
            plugin: Domain plugin metadata record.
        """
        pass

    @abstractmethod
    async def load_plugin(self, plugin_id: str) -> Any:
        """Loads and returns dynamic executable instances.

        Args:
            plugin_id: Unique identifier of plugin module.

        Returns:
            Any: The loaded executable driver.
        """
        pass

    @abstractmethod
    async def enable_plugin(self, plugin_id: str) -> None:
        """Sets target plugin to active state in the registry.

        Args:
            plugin_id: Unique identifier of plugin module.
        """
        pass

    @abstractmethod
    async def disable_plugin(self, plugin_id: str) -> None:
        """Sets target plugin to inactive state in the registry.

        Args:
            plugin_id: Unique identifier of plugin module.
        """
        pass
