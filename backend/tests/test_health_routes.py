from fastapi import HTTPException
from fastapi.testclient import TestClient

from app.api.routes import health as health_route
from app.main import app


class _FakeResponse:
    def __init__(self, status_code: int):
        self.status_code = status_code


class _AllOkClient:
    def __init__(self, timeout: float):
        self.timeout = timeout

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def get(self, url: str) -> _FakeResponse:
        return _FakeResponse(200)


def test_health_aggregate_ok(monkeypatch) -> None:
    monkeypatch.setattr(health_route, "ensure_redis_available", lambda: None)
    monkeypatch.setattr(health_route.httpx, "Client", _AllOkClient)

    client = TestClient(app)
    response = client.get("/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert "timestamp" in body
    assert body["components"]["app"]["status"] == "ok"
    assert body["components"]["redis"]["status"] == "ok"
    assert body["components"]["ingestion_service"]["status"] == "ok"
    assert body["components"]["etl_service"]["status"] == "ok"
    assert body["components"]["feature_store_service"]["status"] == "ok"


def test_health_aggregate_degraded_when_redis_down(monkeypatch) -> None:
    def _redis_down() -> None:
        raise HTTPException(status_code=503, detail="Redis unavailable: mock")

    monkeypatch.setattr(health_route, "ensure_redis_available", _redis_down)
    monkeypatch.setattr(health_route.httpx, "Client", _AllOkClient)

    client = TestClient(app)
    response = client.get("/health")

    assert response.status_code == 503
    body = response.json()
    assert body["status"] == "degraded"
    assert body["components"]["redis"]["status"] == "down"


def test_redis_health_returns_503_when_unavailable(monkeypatch) -> None:
    def _redis_down() -> None:
        raise HTTPException(status_code=503, detail="Redis unavailable: mock")

    monkeypatch.setattr(health_route, "ensure_redis_available", _redis_down)

    client = TestClient(app)
    response = client.get("/health/redis")

    assert response.status_code == 503
