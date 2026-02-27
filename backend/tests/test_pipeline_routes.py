from fastapi import HTTPException
from fastapi.testclient import TestClient

from app.api.routes import pipeline as pipeline_route
from app.main import app


def test_pipeline_run_accepted(monkeypatch) -> None:
    calls: list[tuple[str, dict]] = []

    def _create_job() -> str:
        return "pipe-test-001"

    def _execute_pipeline_job(job_id: str, payload_data: dict) -> None:
        calls.append((job_id, payload_data))

    monkeypatch.setattr(pipeline_route, "create_job", _create_job)
    monkeypatch.setattr(pipeline_route, "execute_pipeline_job", _execute_pipeline_job)

    client = TestClient(app)
    response = client.post(
        "/api/v1/pipeline/run",
        json={
            "source": "pos",
            "mode": "batch",
            "dataset": "sales_daily",
            "entity_id": "store-001",
            "feature_name": "rolling_7d_sales",
            "feature_value": 10.5,
            "feature_timestamp": "2026-02-27T08:00:00Z",
        },
    )

    assert response.status_code == 202
    assert response.json() == {"job_id": "pipe-test-001", "status": "queued"}
    assert len(calls) == 1
    assert calls[0][0] == "pipe-test-001"


def test_pipeline_run_returns_503_when_create_job_fails(monkeypatch) -> None:
    def _create_job() -> str:
        raise HTTPException(status_code=503, detail="Redis unavailable: mock")

    monkeypatch.setattr(pipeline_route, "create_job", _create_job)

    client = TestClient(app)
    response = client.post(
        "/api/v1/pipeline/run",
        json={
            "source": "pos",
            "mode": "batch",
            "dataset": "sales_daily",
            "entity_id": "store-001",
            "feature_name": "rolling_7d_sales",
            "feature_value": 10.5,
            "feature_timestamp": "2026-02-27T08:00:00Z",
        },
    )

    assert response.status_code == 503


def test_pipeline_job_status_found(monkeypatch) -> None:
    def _get_job(job_id: str) -> dict:
        return {
            "job_id": job_id,
            "status": "succeeded",
            "created_at": "2026-02-27T10:00:00+00:00",
            "updated_at": "2026-02-27T10:00:02+00:00",
            "result": {"ingestion_job": {}},
            "error": None,
        }

    monkeypatch.setattr(pipeline_route, "get_job", _get_job)

    client = TestClient(app)
    response = client.get("/api/v1/pipeline/jobs/pipe-test-001")

    assert response.status_code == 200
    assert response.json()["job_id"] == "pipe-test-001"
    assert response.json()["status"] == "succeeded"


def test_pipeline_job_status_not_found(monkeypatch) -> None:
    monkeypatch.setattr(pipeline_route, "get_job", lambda _: None)

    client = TestClient(app)
    response = client.get("/api/v1/pipeline/jobs/pipe-missing")

    assert response.status_code == 404
