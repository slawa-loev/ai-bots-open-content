# One image for all Python services (fixtures, verifier, gateway, bulk, bots).
# Each service picks its own command in compose.yml.
FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:0.9 /uv /usr/local/bin/uv

ENV UV_PROJECT_ENVIRONMENT=/opt/venv \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PATH=/opt/venv/bin:$PATH

WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-default-groups --no-install-project

COPY src/ ./src/
RUN uv sync --frozen --no-default-groups

COPY fixtures/ ./fixtures/
