"""Configuration management module for CartoonMind AI.

Loads application configurations from environment variables or .env files
using Pydantic Settings.
"""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings and environment configurations.

    All configurations default to sensible development values but can be
    overridden via standard environment variables or a .env file.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Core Application Settings
    APP_NAME: str = Field(default="cartoonmind")
    APP_ENV: str = Field(default="local")
    DEBUG: bool = Field(default=True)
    HOST: str = Field(default="127.0.0.1")
    PORT: int = Field(default=8000)

    # Storage Settings
    DATABASE_URL: str = Field(
        default="postgresql+asyncpg://postgres:postgres@localhost:5432/cartoonmind"
    )
    REDIS_URL: str = Field(default="redis://localhost:6379/0")
    CHROMA_PATH: str = Field(default="./data/chromadb")

    # AI Models Settings
    GOOGLE_API_KEY: str = Field(default="")
    GEMINI_MODEL: str = Field(default="gemini-2.0-flash")
    EMBEDDING_MODEL: str = Field(default="text-embedding-004")
    ENABLE_MOCK_LLM: bool = Field(default=False)

    # Search & Retrieval Settings
    TOP_K: int = Field(default=10)
    CHUNK_SIZE: int = Field(default=500)
    CHUNK_OVERLAP: int = Field(default=50)
    HYBRID_ALPHA: float = Field(default=0.5)

    # Agentic & Guardrail Flags
    TEMPERATURE: float = Field(default=0.2)
    ENABLE_MEMORY: bool = Field(default=True)
    ENABLE_GUARDRAILS: bool = Field(default=True)
    ENABLE_EVALUATION: bool = Field(default=False)

    # Health Monitoring Settings
    HEALTH_POLL_INTERVAL: int = Field(default=10000)
    HEALTH_FAILURE_THRESHOLD: int = Field(default=3)
    HEALTH_TIMEOUT_MS: int = Field(default=5000)
    HEALTH_CACHE_TTL: int = Field(default=60)

    # Recommendation Scoring Weights
    RECOMMENDATION_VECTOR_WEIGHT: float = Field(default=0.70)
    RECOMMENDATION_METADATA_WEIGHT: float = Field(default=0.20)
    RECOMMENDATION_POPULARITY_WEIGHT: float = Field(default=0.10)

    # Observability
    LOG_LEVEL: str = Field(default="info")


# Global settings singleton
settings = Settings()
