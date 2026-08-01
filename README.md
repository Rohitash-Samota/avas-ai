# AVAS AI

Python service boundary for governed AVAS ranking and future reviewed model providers. It does not generate invented model output: the initial capability is a deterministic, versioned candidate ranker with full component traces and hard-rule exclusion.

## Requirements

- Python 3.12 or newer

## Local development

```bash
uv sync --extra test --locked
cp .env.example .env
uv run uvicorn avas_ai.main:app --host 127.0.0.1 --port 8090 --reload
```

Swagger UI is available at <http://localhost:8090/docs> outside production. Liveness is `/health/live`; readiness is `/health/ready` and remains `503` until `AVAS_AI_SERVICE_KEY` is configured.

## Service authentication

Backend-to-AI calls send the configured secret in `X-Service-Key`. Rotate this secret through the deployment secret manager. Never expose it to the browser.

## Candidate ranking contract

`POST /api/v1/rank` accepts a tenant, project, immutable context version, one to fifty candidates, and optional weights. Candidates with hard violations are ineligible regardless of their soft score. The response includes the algorithm version, request ID and weighted component trace.

## Verify

```bash
uv run pytest
uv run ruff check .
docker build -t avas-ai .
```

Before adding a learned model provider, require versioned artifacts, offline evaluation evidence, monitored release, tenant-safe inputs and an explicit rollback path.
