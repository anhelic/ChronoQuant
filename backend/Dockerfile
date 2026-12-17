# Backend API image: Python 3.13 + dependencies installed by uv from uv.lock.

FROM python:3.13-slim

# uv binary copied from the official image (same minor version as locally).
COPY --from=ghcr.io/astral-sh/uv:0.13 /uv /uvx /bin/

ENV PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PATH="/app/.venv/bin:$PATH"

WORKDIR /app

# 1) Dependencies only. This layer is rebuilt only when pyproject.toml or uv.lock change,
#    so editing code does not reinstall all packages.
COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-dev --no-install-project

# 2) Application code + install the project itself.
COPY . .
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-dev

# Run as an unprivileged user. /data holds the SQLite file (mounted as a volume).
RUN useradd --create-home appuser \
    && mkdir /data \
    && chown appuser /data
USER appuser

EXPOSE 8000

# On every start: apply migrations, make sure the admin account exists, start the API.
# `exec` replaces the shell with uvicorn, so it receives stop signals from Docker directly.
CMD ["sh", "-c", "alembic upgrade head && python -m scripts.seed && exec uvicorn app.main:app --host 0.0.0.0 --port 8000"]
