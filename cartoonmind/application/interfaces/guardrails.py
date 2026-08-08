"""Abstract Guardrail Service interface (Port).

Defines validation checks protecting inputs and outputs from malicious prompts
and structural hallucinations.
"""

from abc import ABC, abstractmethod


class IGuardrailService(ABC):
    """Abstract Port representing input and output guard verification services."""

    @abstractmethod
    async def validate_input(self, user_input: str) -> bool:
        """Validates incoming client prompts.

        Verifies prompt injection attempts, toxic keywords, and restricted topics.

        Args:
            user_input: Raw string queried by client.

        Returns:
            bool: True if input is safe and passed checks, False otherwise.
        """
        pass

    @abstractmethod
    async def validate_output(self, generated_output: str) -> bool:
        """Validates generated assistant responses.

        Verifies structured boundaries, schema alignments, and semantic contents.

        Args:
            generated_output: Assistant generated text output.

        Returns:
            bool: True if safe and matches requirements, False otherwise.
        """
        pass

    @abstractmethod
    async def get_confidence_score(
        self, query: str, contexts: list[str], answer: str
    ) -> float:
        """Calculates system confidence score verifying answer correctness.

        Args:
            query: User search query request text.
            contexts: Retrieved source contexts text snippets list.
            answer: Generated assistant response string.

        Returns:
            float: Bounded compliance score between 0.0 and 1.0.
        """
        pass
