"""FastAPI API interfaces package.

Exposes routing, middlewares, and dependencies ports.
"""

from cartoonmind.interfaces.api.routers import router as api_v1_router

__all__ = ["api_v1_router"]
