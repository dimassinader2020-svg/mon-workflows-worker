# syntax=docker/dockerfile:1
FROM python:3.14-slim AS build
COPY --from=ghcr.io/astral-sh/uv:0.13.7 /uv /uvx /bin/
RUN apt-get update && \
    apt-get install -y --no-install-recommends build-essential && \
    rm -rf /var/lib/apt/lists/*
WORKDIR /app
ENV UV_PYTHON_PREFERENCE=only-system \
    UV_NO_PYTHON_DOWNLOADS=1 \
    UV_LINK_MODE=copy \
    UV_COMPILE_BYTECODE=1 \
    UV_COMPILE_BYTECODE_TIMEOUT=900
COPY pyproject.toml uv.lock ./
RUN uv sync --all-packages --frozen --no-dev --no-install-local
COPY . .
RUN uv sync --all-packages --frozen --no-dev

FROM python:3.14-slim AS runtime
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/app/.venv/bin:${PATH}" \
    HEALTH_SERVER_HOST=127.0.0.1 \
    HEALTH_SERVER_PORT=3001 \
    PORT=7860
COPY --from=build /app /app
EXPOSE 7860
CMD ["sh", "-c", "echo \"[boot] $(date -u +%FT%TZ) cwd=$(pwd) python=$(command -v python || echo MISSING)\"; exec python -u space_health.py"]
