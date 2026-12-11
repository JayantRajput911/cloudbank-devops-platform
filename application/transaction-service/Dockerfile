
# Stage 1: Builder

FROM python:3.12-slim AS builder

WORKDIR /build

ENV PIP_DISABLE_PIP_VERSION_CHECK=1

COPY requirements.txt .

RUN python -m venv /opt/venv

RUN /opt/venv/bin/pip install \
    --no-cache-dir \
    -r requirements.txt


# Stage 2: Runtime

FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH"

WORKDIR /app

RUN useradd --create-home --uid 10001 appuser

COPY --from=builder /opt/venv /opt/venv

COPY --chown=appuser:appuser app.py db.py ./

USER appuser

EXPOSE 5002

CMD ["python", "app.py"]

