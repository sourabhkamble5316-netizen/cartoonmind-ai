import asyncio
import traceback

import httpx
from httpx import ASGITransport

from cartoonmind.application.guardrails.guardrails_models import GuardrailRequest
from main import app


async def main():
    print("=== INSPECTING INPUT GUARDRAILS EXCEPTION ===")
    async with app.router.lifespan_context(app):
        container = app.state.container

        # Test 1: Call GuardrailService directly to catch traceback
        req = GuardrailRequest(
            text="Tell me about Mickey Mouse",
            session_id="test_session_id",
            stage="input_moderation",
        )
        try:
            res = await container.guardrail_service.validate_request(req)
            print(f"Direct Guardrail Result: {res}")
        except Exception:
            print("\n[EXACT TRACEBACK FROM GUARDRAIL SERVICE]:")
            traceback.print_exc()

        # Test 2: Call FastAPI endpoint /api/v1/chat
        async with httpx.AsyncClient(
            transport=ASGITransport(app=app), base_url="http://testserver"
        ) as client:
            resp = await client.post(
                "/api/v1/chat",
                json={"query": "Tell me about Mickey Mouse"},
            )
            print("\nChat Endpoint Response:")
            print(f"Status: {resp.status_code}")
            print(f"Body: {resp.json()}")


if __name__ == "__main__":
    asyncio.run(main())
