"""Google Client Factory.

Manages, pools, and releases google-genai Client instances configured by timeout.
"""

import structlog
from google import genai
from google.genai import types

logger = structlog.get_logger()


class GoogleClientFactory:
    """Factory responsible for constructing and caching google-genai Client sessions."""

    def __init__(self, api_key: str) -> None:
        """Initializes with connection key.

        Args:
            api_key: Target Google API key credentials.
        """
        self._api_key = api_key
        self._clients: dict[int, genai.Client] = {}

    def get_client(self, timeout_ms: int) -> genai.Client:
        """Retrieves or creates a Client instance cached for the target timeout."""
        client = self._clients.get(timeout_ms)
        if not client:
            logger.debug(
                "Constructing new google-genai client instance",
                timeout_ms=timeout_ms,
            )
            client = genai.Client(
                api_key=self._api_key,
                http_options=types.HttpOptions(timeout=timeout_ms),
            )
            self._clients[timeout_ms] = client
        return client

    async def close(self) -> None:
        """Gracefully closes all cached clients and releases transport sockets."""
        logger.info("Closing GoogleClientFactory connection pool...")
        for client in self._clients.values():
            try:
                # Close synchronous clients
                client.close()
            except Exception:
                pass
            try:
                # Close asynchronous clients
                await client.aio.aclose()
            except Exception:
                pass
        self._clients.clear()
        logger.info("GoogleClientFactory connections successfully closed.")
