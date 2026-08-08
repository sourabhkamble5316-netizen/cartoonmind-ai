"""Common Utilities.

Provides lightweight execution profiling, JSON serialization wrappers,
hash key derivations, and UUID generators.
"""

import hashlib
import json
import uuid
from collections.abc import Generator
from contextlib import contextmanager
from datetime import UTC, datetime
from typing import Any


def get_utc_now() -> datetime:
    """Returns a timezone-naive UTC datetime object matching utcnow.

    Returns:
        datetime: Current UTC date.
    """
    return datetime.now(UTC).replace(tzinfo=None)


def generate_uuid() -> str:
    """Generates a random UUID4 string identifier.

    Returns:
        str: UUID string.
    """
    return str(uuid.uuid4())


def generate_sha256_hash(text: str) -> str:
    """Generates SHA-256 hash hex digest.

    Args:
        text: Target text string.

    Returns:
        str: Encrypted hex digest signature.
    """
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def generate_checksum(payload: dict[str, Any]) -> str:
    """Generates unique checksum signature from dict content.

    Args:
        payload: Configurations options dict parameters.

    Returns:
        str: Hex hash digest.
    """
    serialized = json.dumps(payload, sort_keys=True)
    return generate_sha256_hash(serialized)


@contextmanager
def time_execution() -> Generator[dict[str, Any]]:
    """Context manager helper measuring execution timing.

    Yields:
        dict[str, Any]: Durations details dictionary.
    """
    started_at = get_utc_now()
    metrics = {
        "started_at": started_at,
        "finished_at": None,
        "duration_seconds": 0.0,
    }
    try:
        yield metrics
    finally:
        finished_at = get_utc_now()
        metrics["finished_at"] = finished_at
        delta = finished_at - started_at
        metrics["duration_seconds"] = delta.total_seconds()
