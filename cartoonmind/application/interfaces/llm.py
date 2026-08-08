"""Abstract Model Gateway interface (Port).

Defines the contract for calling large language models (LLMs),
parsing schemas, and tracking token limits.
"""

from abc import ABC, abstractmethod
from collections.abc import AsyncGenerator
from typing import TypeVar

from pydantic import BaseModel

from cartoonmind.domain.models import ConversationMessage

T = TypeVar("T", bound=BaseModel)


class IModelGateway(ABC):
    """Abstract Port representing gateway endpoints targeting LLMs
    (Gemini and fallback models).
    """

    @abstractmethod
    async def generate_chat_completion(
        self,
        messages: list[ConversationMessage],
        temperature: float = 0.2,
        max_tokens: int | None = None,
    ) -> ConversationMessage:
        """Sends messages list and returns response completion message.

        Args:
            messages: List of domain conversation messages.
            temperature: Response generation creativity variance.
            max_tokens: Limit boundary for returned tokens.

        Returns:
            ConversationMessage: Generated assistant response.
        """
        pass

    @abstractmethod
    async def generate_structured_output(
        self,
        prompt: str,
        response_schema: type[T],
    ) -> T:
        """Asks LLM to parse prompt input and return validated structured models.

        Args:
            prompt: Text prompt input string.
            response_schema: Validation Pydantic target subclass.

        Returns:
            T: Instantiated schema model.
        """
        pass

    @abstractmethod
    def stream_chat_completion(
        self,
        messages: list[ConversationMessage],
        temperature: float = 0.2,
    ) -> AsyncGenerator[str]:
        """Asynchronously streams response token chunks.

        Args:
            messages: List of domain conversation messages.
            temperature: Response generation creativity variance.

        Yields:
            str: Token response chunks.
        """
        pass

    @abstractmethod
    async def count_tokens(self, text: str) -> int:
        """Evaluates token count in text input to prevent payload overflow.

        Args:
            text: Input message string.

        Returns:
            int: Token count size.
        """
        pass
