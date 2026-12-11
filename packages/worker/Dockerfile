# syntax=docker/dockerfile:1
FROM python:3.12-slim AS builder

ENV PIP_NO_CACHE_DIR=1 \
    POETRY_NO_INTERACTION=1 \
    POETRY_VIRTUALENVS_CREATE=false \
    VIRTUAL_ENV="/opt/venv" \
    PATH="/opt/venv/bin:$PATH"

RUN python -m venv /opt/venv && /opt/venv/bin/pip install --no-cache-dir poetry==2.4.2

WORKDIR /app

COPY packages/domain/ ./packages/domain/
COPY packages/shared/ ./packages/shared/
COPY packages/ai/ ./packages/ai/
COPY packages/worker/ ./packages/worker/

RUN cd packages/worker && poetry install --no-root --only main

# --- runtime ---------------------------------------------------------------

FROM python:3.12-slim

WORKDIR /app

COPY --from=builder /opt/venv /opt/venv
COPY packages/domain/ ./packages/domain/
COPY packages/shared/ ./packages/shared/
COPY packages/ai/ ./packages/ai/
COPY packages/worker/ ./packages/worker/

ENV PATH="/opt/venv/bin:$PATH"
ENV PYTHONPATH="/app/packages/domain:/app/packages/shared:/app/packages/ai:/app/packages/worker"

CMD ["arq", "worker.main.WorkerSettings"]
