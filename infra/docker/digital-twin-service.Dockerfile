# --- Build Stage ---
FROM python:3.11-slim AS builder

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    gcc \
    libffi-dev \
    && rm -rf /var/lib/apt/lists/*

COPY apps/digital-twin-service/requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# --- Runtime Stage ---
FROM python:3.11-slim AS runner

WORKDIR /app

RUN groupadd -g 999 appuser && useradd -r -u 999 -g appuser appuser

# Copy installed pip packages
COPY --from=builder /root/.local /home/appuser/.local
COPY --chown=appuser:appuser apps/digital-twin-service/src/ /app/src/
COPY --chown=appuser:appuser libs/core-domain/ /app/libs/core-domain/
COPY --chown=appuser:appuser libs/event-schemas/ /app/libs/event-schemas/
COPY --chown=appuser:appuser libs/knowledge-graph-client/ /app/libs/knowledge-graph-client/
COPY --chown=appuser:appuser libs/neuromorphic-bridge/ /app/libs/neuromorphic-bridge/

ENV PATH=/home/appuser/.local/bin:$PATH
ENV PYTHONPATH=/app:/app/libs/core-domain:/app/libs/event-schemas:/app/libs/knowledge-graph-client:/app/libs/neuromorphic-bridge

USER appuser

EXPOSE 50055

ENTRYPOINT ["python", "src/main.py"]
