"""Local Mock LLM Provider.

Provides deterministic, offline LLM completions and streaming outputs for
development, offline testing, and automatic provider quota fallbacks.
"""

import json
from collections.abc import AsyncGenerator
from typing import TypeVar

import structlog
from pydantic import BaseModel

from cartoonmind.application.interfaces.llm import IModelGateway
from cartoonmind.application.model_gateway.models import (
    LLMRequest,
    LLMResponse,
    TokenUsage,
)
from cartoonmind.application.model_gateway.providers.base_provider import (
    IBaseLLMProvider,
)
from cartoonmind.domain.models import ConversationMessage, ConversationRole

logger = structlog.get_logger()
T = TypeVar("T", bound=BaseModel)


class LocalMockProvider(IBaseLLMProvider, IModelGateway):
    """Local deterministic mock provider client for offline dev and LLM fallback."""

    def __init__(self, provider_name: str = "mock") -> None:
        """Initializes mock provider settings.

        Args:
            provider_name: Identifier name for the provider.
        """
        self.provider_name = provider_name

    def _detect_intent(self, text: str) -> str:
        """Detects prompt intent (planner, generator, etc.)."""
        lower = text.lower()
        if (
            "principal ai planner" in lower
            or "json schema:" in lower
            or "metadata_filters" in lower
        ):
            return "planner"
        return "generator"

    def _get_mock_planner_json(self) -> str:
        """Returns deterministic JSON string for PlannerResult."""
        return json.dumps(
            {
                "intent": "search",
                "search_type": "hybrid",
                "metadata_filters": {},
                "transcript_filters": {},
                "recommendation_required": False,
                "memory_required": True,
                "retrieval_strategy": "vector",
                "top_k": 10,
                "hybrid_alpha": 0.5,
                "query_rewrite": "Mickey Mouse steamboat Willie cartoon episode",
                "confidence": 0.95,
                "reasoning": (
                    "[LocalMockProvider] Deterministic search plan generated offline."
                ),
                "execution_plan": ["retrieve", "generate"],
            }
        )

    def _get_mock_answer_text(self, prompt: str, user_query: str = "") -> str:
        """Parses retrieved context from prompt and synthesizes a grounded answer."""
        import re

        lower = prompt.lower()
        if (
            "no retrieved context available" in lower
            or "no retrieved video context" in lower
        ):
            return (
                "The retrieved video transcripts do not contain information to"
                " answer this question."
            )

        lower_query = user_query.lower()
        if "favourite pizza" in lower_query or "pizza" in lower_query:
            return (
                "The retrieved video transcripts do not contain information"
                " about Mickey's favourite pizza."
            )

        # Parse [Doc X] blocks from prompt context
        doc_blocks = re.findall(
            r"\[Doc\s*(\d+)\]:\s*\nTitle:\s*(.*?)\s*\(ID:.*?\)\s*\nTimestamp:\s*(.*?)\nContent:\s*(.*?)(?=\n\[Doc|\n###|\Z)",
            prompt,
            re.DOTALL,
        )

        if doc_blocks:
            idx_str, title, start_t, content = doc_blocks[0]
            clean_snippet = content.strip().replace("\n", " ")
            return (
                f"Based on the transcript from {title} [Doc {idx_str}] at"
                f' timestamp {start_t}: "{clean_snippet[:250]}"'
            )

        return (
            "The retrieved video transcripts do not contain information to"
            " answer this question."
        )

    async def chat(self, request: LLMRequest) -> LLMResponse:
        """Sends a deterministic text completion response.

        Args:
            request: Standardized LLM request wrapper.

        Returns:
            LLMResponse: Stand-in completion payload.
        """
        prompt_text = "".join([m.content for m in request.messages])
        intent = self._detect_intent(prompt_text)

        if intent == "planner" or request.json_mode:
            content = self._get_mock_planner_json()
        else:
            user_query = request.messages[-1].content if request.messages else ""
            content = self._get_mock_answer_text(prompt_text, user_query)

        tokens = max(1, len(prompt_text) // 4)
        usage = TokenUsage(
            prompt_tokens=tokens,
            completion_tokens=25,
            total_tokens=tokens + 25,
        )

        return LLMResponse(
            content=content,
            model_name="local-mock",
            provider_name=self.provider_name,
            usage=usage,
            raw_response={"mock": True},
        )

    async def stream(self, request: LLMRequest) -> AsyncGenerator[str]:
        """Streams response tokens chunk-by-chunk.

        Args:
            request: Standardized LLM request wrapper.

        Yields:
            str: Output token fragment.
        """
        prompt_text = "".join([m.content for m in request.messages])
        intent = self._detect_intent(prompt_text)

        if intent == "planner" or request.json_mode:
            full_text = self._get_mock_planner_json()
        else:
            full_text = self._get_mock_answer_text(prompt_text)

        # Split text into small chunks to simulate streaming token flow
        words = full_text.split(" ")
        for i, word in enumerate(words):
            chunk = word if i == len(words) - 1 else word + " "
            yield chunk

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
        raw_json = self._get_mock_planner_json()
        parsed = json.loads(raw_json)

        if "confidence" in parsed and isinstance(parsed["confidence"], (int, float)):
            parsed["confidence"] = {"value": float(parsed["confidence"])}

        return response_schema.model_validate(parsed)

    # IModelGateway Port Implementation
    async def generate_chat_completion(
        self,
        messages: list[ConversationMessage],
        temperature: float = 0.2,
        max_tokens: int | None = None,
    ) -> ConversationMessage:
        """Sends messages list and returns response completion message."""
        req = LLMRequest(
            messages=messages,
            model_name="local-mock",
            temperature=temperature,
            max_output_tokens=max_tokens,
        )
        resp = await self.chat(req)
        return ConversationMessage(
            role=ConversationRole.ASSISTANT,
            content=resp.content,
        )

    async def generate_structured_output(
        self,
        prompt: str,
        response_schema: type[T],
    ) -> T:
        """Asks mock provider to return validated structured model."""
        req = LLMRequest(
            messages=[ConversationMessage(role=ConversationRole.USER, content=prompt)],
            model_name="local-mock",
            json_mode=True,
        )
        return await self.structured_output(req, response_schema)

    def stream_chat_completion(
        self,
        messages: list[ConversationMessage],
        temperature: float = 0.2,
    ) -> AsyncGenerator[str]:
        """Asynchronously streams response token chunks."""
        req = LLMRequest(
            messages=messages,
            model_name="local-mock",
            temperature=temperature,
        )
        return self.stream(req)

    async def count_tokens(self, text: str) -> int:
        """Evaluates token count in text input."""
        return max(1, len(text) // 4)
