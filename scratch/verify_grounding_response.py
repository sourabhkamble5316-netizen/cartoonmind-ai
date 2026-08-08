import asyncio
import json

import httpx
from httpx import ASGITransport

from main import app


async def main():
    async with app.router.lifespan_context(app):
        async with httpx.AsyncClient(
            transport=ASGITransport(app=app), base_url="http://testserver"
        ) as client:
            resp = await client.post(
                "/api/v1/chat",
                json={
                    "query": "What happens in the video?",
                    "conversation_id": "conv_verify_grounding_1",
                },
            )
            print("Chat Endpoint Response:")
            print(json.dumps(resp.json(), indent=2))


if __name__ == "__main__":
    asyncio.run(main())
