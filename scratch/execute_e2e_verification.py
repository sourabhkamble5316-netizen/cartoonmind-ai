"""End-to-End Verification Script for Phase 1.

Executes real POST /api/v1/chat request with ENABLE_MOCK_LLM=false
and prints exact request payload, response, and provider information.
"""

import asyncio
import json

import httpx
from httpx import ASGITransport

from cartoonmind.config import settings
from main import app


async def main():
    print("=== END-TO-END PHASE 1 VERIFICATION ===")
    print(f"ENABLE_MOCK_LLM: {settings.ENABLE_MOCK_LLM}")
    print(f"GEMINI_MODEL: {settings.GEMINI_MODEL}")

    request_payload = {
        "query": "Tell me about Mickey Mouse in Steamboat Willie.",
        "conversation_id": "e2e_phase1_verification",
        "stream": False,
    }

    print("\n1. REQUEST PAYLOAD:")
    print(json.dumps(request_payload, indent=2))

    async with app.router.lifespan_context(app):
        async with httpx.AsyncClient(
            transport=ASGITransport(app=app), base_url="http://testserver"
        ) as client:
            resp = await client.post("/api/v1/chat", json=request_payload)
            print("\n2. HTTP RESPONSE STATUS:", resp.status_code)
            body = resp.json()
            print("\n3. RESPONSE BODY:")
            print(json.dumps(body, indent=2))

            provider_used = body.get("metadata", {}).get("provider_used", "Unknown")
            print(f"\n4. EXPLICIT PROVIDER IDENTIFIER IN RESPONSE: {provider_used}")


if __name__ == "__main__":
    asyncio.run(main())
