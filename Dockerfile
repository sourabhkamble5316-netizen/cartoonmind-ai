# Production Backend Dockerfile for CartoonMind AI
FROM python:3.13-slim

WORKDIR /app

# Install system dependencies (curl for healthchecks, git, build tools)
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    git \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy uv binary from astral-sh container
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Copy dependency descriptors first for efficient caching
COPY pyproject.toml uv.lock ./

# Install python dependencies
RUN uv sync --frozen --no-cache

# Copy application source code
COPY . .

# Expose FastAPI backend port
EXPOSE 8000

# Container healthcheck
HEALTHCHECK --interval=10s --timeout=5s --start-period=15s --retries=3 \
  CMD curl -f http://localhost:8000/live || exit 1
  
# Launch production server via uvicorn
CMD ["uv", "run", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
