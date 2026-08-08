"""Base LLM Provider Interface.

Defines the contract that all concrete LLM API client wrapper implementations
must fulfill.
"""

from abc import ABC, abstractmethod
from collections.abc import AsyncGenerator
from typing import TypeVar

from pydantic import BaseModel

from cartoonmind.application.model_gateway.models import LLMRequest, LLMResponse

T = TypeVar("T", bound=BaseModel)


class IBaseLLMProvider(ABC):
    """Abstract interface defining the requirements for integrated LLM API providers."""

    @abstractmethod
    async def chat(self, request: LLMRequest) -> LLMResponse:
        """Sends a text completion request to the provider endpoint.

        Args:
            request: Standardized request parameters.

        Returns:
            LLMResponse: Consolidated API response.
        """
        pass

    @abstractmethod
    async def stream(self, request: LLMRequest) -> AsyncGenerator[str]:
        """Streams response tokens chunk-by-chunk.

        Args:
            request: Standardized request parameters.

        Yields:
            str: Output token fragment.
        """
        yield ""

    @abstractmethod
    async def structured_output(
        self, request: LLMRequest, response_schema: type[T]
    ) -> T:
        """Requests structured response matching Pydantic class schema.

        Args:
            request: Standardized request parameters.
            response_schema: Target validation schema class.

        Returns:
            T: Instantiated data schema model.
        """
        pass
