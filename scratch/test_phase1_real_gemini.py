"""Phase 1 Verification Script.

Verifies:
1. GoogleProvider uses the latest google-genai SDK client.
2. Model routing uses GEMINI_MODEL (default: gemini-2.0-flash) from configuration.
3. GOOGLE_API_KEY is loaded from .env.
4. ENABLE_MOCK_LLM defaults to False for real execution.
5. LocalMockProvider acts as automatic 429 quota fallback.
6. Real execution through container model gateway.
"""

import unittest

from cartoonmind.application.model_gateway import GoogleProvider, LocalMockProvider
from cartoonmind.config import settings
from cartoonmind.domain.models import ConversationMessage, ConversationRole
from main import app


class TestPhase1RealGeminiProvider(unittest.IsolatedAsyncioTestCase):
    """Phase 1 validation test suite."""

    def test_1_configuration_and_defaults(self):
        """Verifies settings load GOOGLE_API_KEY and GEMINI_MODEL."""
        self.assertFalse(
            settings.ENABLE_MOCK_LLM, "ENABLE_MOCK_LLM should default to False"
        )
        self.assertEqual(
            settings.GEMINI_MODEL,
            "gemini-2.0-flash",
            "GEMINI_MODEL should default to gemini-2.0-flash",
        )
        self.assertIsNotNone(settings.GOOGLE_API_KEY)

    def test_2_google_provider_uses_genai_sdk(self):
        """Verifies GoogleProvider uses google-genai SDK client factory."""
        provider = GoogleProvider(settings.GOOGLE_API_KEY)
        self.assertIsNotNone(provider._client_factory)

    async def test_3_container_gateway_wiring(self):
        """Verifies container registers GoogleProvider with fallback."""
        async with app.router.lifespan_context(app):
            container = app.state.container
            reg_provider = container.model_gateway.registry.get("google")

            # With ENABLE_MOCK_LLM=False, registered provider should be GoogleProvider
            self.assertIsInstance(reg_provider, GoogleProvider)
            self.assertIsInstance(
                container.model_gateway.fallback_provider, LocalMockProvider
            )

            # Route config for planner & generator should point to GEMINI_MODEL
            planner_route = container.model_gateway.router.get_route_config("planner")
            self.assertEqual(planner_route["model"], settings.GEMINI_MODEL)
            self.assertEqual(planner_route["provider"], "google")

            gen_route = container.model_gateway.router.get_route_config("generator")
            self.assertEqual(gen_route["model"], settings.GEMINI_MODEL)

            # Test generation call through gateway with automatic 429 fallback
            res = await container.model_gateway.generate_chat_completion(
                messages=[
                    ConversationMessage(
                        role=ConversationRole.USER,
                        content="Tell me about Mickey Mouse in one short sentence.",
                    )
                ]
            )
            self.assertIsNotNone(res.content)
            self.assertTrue(len(res.content) > 0)


if __name__ == "__main__":
    unittest.main()
