"""Integration Test Suite for LocalMockProvider & Quota Fallbacks.

Covering:
1. Google Available (Mocked/Live successful completion)
2. Google Quota Exhausted (429 Exception -> Automatic Fallback)
3. Mock Provider Enabled (ENABLE_MOCK_LLM=True configuration)
4. Full offline pipeline progression:
   Guardrails -> Planner -> Retrieve -> Generate -> Evaluate -> Finalize.
"""

import unittest
from unittest.mock import AsyncMock

import httpx
from httpx import ASGITransport

from cartoonmind.application.model_gateway.exceptions import (
    ProviderUnavailableException,
)
from cartoonmind.application.model_gateway.providers.local_mock_provider import (
    LocalMockProvider,
)
from cartoonmind.application.planner.planner_models import PlannerResult
from cartoonmind.config import Settings
from cartoonmind.domain.models import ConversationMessage, ConversationRole
from main import app


class TestMockProviderAndFallback(unittest.IsolatedAsyncioTestCase):
    """Integration test suite for LocalMockProvider and ModelGateway fallback."""

    async def test_1_standalone_local_mock_provider(self):
        """Direct unit test of LocalMockProvider methods."""
        provider = LocalMockProvider()

        # 1. chat()
        from cartoonmind.application.model_gateway.models import LLMRequest

        req = LLMRequest(
            messages=[ConversationMessage(role=ConversationRole.USER, content="Hello")],
            model_name="local-mock",
        )
        res = await provider.chat(req)
        self.assertIsNotNone(res.content)
        self.assertEqual(res.provider_name, "mock")

        # 2. structured_output()
        struct_res = await provider.structured_output(req, PlannerResult)
        self.assertIsInstance(struct_res, PlannerResult)
        self.assertEqual(struct_res.intent, "search")

        # 3. stream()
        chunks = []
        async for chunk in provider.stream(req):
            chunks.append(chunk)
        self.assertTrue(len(chunks) > 0)

        # 4. count_tokens()
        tokens = await provider.count_tokens("Test prompt string")
        self.assertTrue(tokens > 0)

    async def test_2_google_quota_exhausted_automatic_fallback(self):
        """Tests automatic fallback when GoogleProvider throws 429 quota error."""
        async with app.router.lifespan_context(app):
            container = app.state.container

            # Simulate GoogleProvider throwing 429 Resource Exhausted exception
            failing_google_provider = AsyncMock()
            failing_google_provider.chat.side_effect = ProviderUnavailableException(
                "429 RESOURCE_EXHAUSTED: Quota exceeded for metric"
            )
            failing_google_provider.structured_output.side_effect = (
                ProviderUnavailableException(
                    "429 RESOURCE_EXHAUSTED: Quota exceeded for metric"
                )
            )
            container.model_gateway.registry.register("google", failing_google_provider)

            async with httpx.AsyncClient(
                transport=ASGITransport(app=app), base_url="http://testserver"
            ) as client:
                # Send valid cartoon query
                resp = await client.post(
                    "/api/v1/chat",
                    json={
                        "query": "What cartoon features Mickey Mouse on a steamboat?",
                        "conversation_id": "test_fallback_conv",
                    },
                )
                self.assertEqual(resp.status_code, 200)
                body = resp.json()

                # Pipeline should complete successfully via LocalMockProvider fallback
                self.assertTrue(
                    body.get("success"),
                    f"Pipeline failed during 429 fallback test: {body}",
                )
                self.assertEqual(body["metadata"].get("current_stage"), "finalize")
                self.assertIsNotNone(body["data"].get("answer"))

    async def test_3_mock_provider_enabled_configuration(self):
        """Tests DI container wiring when ENABLE_MOCK_LLM=True."""
        mock_settings = Settings(
            ENABLE_MOCK_LLM=True,
            DATABASE_URL="sqlite+aiosqlite:///:memory:",
            REDIS_URL="redis://localhost:6379/0",
        )
        from cartoonmind.infrastructure.container import Container

        container = Container(settings=mock_settings)
        await container.initialize()

        try:
            # ModelGateway should be wired with LocalMockProvider directly
            registered_google_provider = container.model_gateway.registry.get("google")
            self.assertIsInstance(registered_google_provider, LocalMockProvider)

            # Test generation through gateway
            msg = await container.model_gateway.generate_chat_completion(
                messages=[
                    ConversationMessage(
                        role=ConversationRole.USER, content="Hello mock LLM"
                    )
                ]
            )
            self.assertIsNotNone(msg.content)
        finally:
            await container.shutdown()

    async def test_4_full_pipeline_offline_no_external_api(self):
        """Verifies full multi-stage pipeline completion offline."""
        async with app.router.lifespan_context(app):
            async with httpx.AsyncClient(
                transport=ASGITransport(app=app), base_url="http://testserver"
            ) as client:
                resp = await client.post(
                    "/api/v1/chat",
                    json={
                        "query": "Which cartoon has Mickey Mouse sailing?",
                        "conversation_id": "test_offline_pipeline",
                    },
                )
                self.assertEqual(resp.status_code, 200)
                body = resp.json()

                self.assertTrue(body.get("success"))
                self.assertEqual(body["metadata"].get("current_stage"), "finalize")


if __name__ == "__main__":
    unittest.main()
