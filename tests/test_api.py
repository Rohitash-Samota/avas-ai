from fastapi.testclient import TestClient
from pydantic import SecretStr

from avas_ai.config import Settings
from avas_ai.main import create_app


def client(service_key: str | None = "test-service-key") -> TestClient:
    secret = SecretStr(service_key) if service_key else None
    settings = Settings(environment="test", service_key=secret, allowed_hosts="testserver")
    return TestClient(create_app(settings))


def test_liveness_and_readiness_are_explicit() -> None:
    with client() as api:
        assert api.get("/health/live").json()["status"] == "UP"
        readiness = api.get("/health/ready")
        assert readiness.status_code == 200
        assert readiness.json()["algorithmVersion"] == "candidate-ranking-1.0.0"

    with client(None) as unconfigured:
        assert unconfigured.get("/health/live").status_code == 200
        assert unconfigured.get("/health/ready").status_code == 503


def test_ranking_requires_service_authentication() -> None:
    with client() as api:
        response = api.post("/api/v1/rank", json={})
        assert response.status_code == 401


def test_ranking_is_versioned_traceable_and_hard_rule_safe() -> None:
    payload = {
        "tenantId": "tenant-1",
        "projectId": "project-1",
        "contextVersion": "context-v4",
        "candidates": [
            {
                "candidateId": "balanced",
                "ruleCompliance": 0.95,
                "budgetFit": 0.80,
                "functionality": 0.85,
                "sustainability": 0.70,
                "hardViolations": 0,
            },
            {
                "candidateId": "invalid-layout",
                "ruleCompliance": 1.0,
                "budgetFit": 1.0,
                "functionality": 1.0,
                "sustainability": 1.0,
                "hardViolations": 1,
            },
        ],
    }
    with client() as api:
        response = api.post(
            "/api/v1/rank",
            headers={"X-Service-Key": "test-service-key", "X-Request-ID": "request-42"},
            json=payload,
        )

    assert response.status_code == 200
    assert response.headers["X-Request-ID"] == "request-42"
    body = response.json()
    assert body["requestId"] == "request-42"
    assert body["contextVersion"] == "context-v4"
    assert body["candidates"][0]["candidateId"] == "balanced"
    assert body["candidates"][0]["eligible"] is True
    assert body["candidates"][1]["eligible"] is False
    assert body["candidates"][1]["score"] == 0.0
