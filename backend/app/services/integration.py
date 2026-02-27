import httpx
from fastapi import HTTPException

from app.core.config import settings


def _raise_upstream_error(service_name: str, error: Exception) -> None:
    # Convert downstream transport/runtime failures into a consistent API error.
    raise HTTPException(status_code=502, detail=f"{service_name} unavailable: {error}") from error


def create_ingestion_job(source: str, mode: str, payload_uri: str | None) -> dict:
    # Triggers ingestion service to register a new data intake job.
    payload = {"source": source, "mode": mode, "payload_uri": payload_uri}
    url = f"{settings.ingestion_service_url}/v1/ingestion/jobs"
    try:
        response = httpx.post(url, json=payload, timeout=10.0)
        response.raise_for_status()
    except Exception as error:
        _raise_upstream_error("ingestion-service", error)
    return response.json()


def run_etl(dataset: str) -> dict:
    # Requests ETL service to execute standardized cleaning/feature preparation steps.
    payload = {"dataset": dataset, "validate": True, "normalize": True, "detect_outliers": True}
    url = f"{settings.etl_service_url}/v1/etl/run"
    try:
        response = httpx.post(url, json=payload, timeout=20.0)
        response.raise_for_status()
    except Exception as error:
        _raise_upstream_error("etl-service", error)
    return response.json()


def write_feature(entity_id: str, feature_name: str, value: float, timestamp: str) -> dict:
    # Writes a derived feature to feature-store service for model-serving readiness.
    payload = {
        "entity_id": entity_id,
        "feature_name": feature_name,
        "value": value,
        "timestamp": timestamp,
    }
    url = f"{settings.feature_store_service_url}/v1/features"
    try:
        response = httpx.post(url, json=payload, timeout=10.0)
        response.raise_for_status()
    except Exception as error:
        _raise_upstream_error("feature-store-service", error)
    return response.json()


def read_features(entity_id: str) -> dict:
    # Reads latest feature snapshot for the selected entity (store/SKU/etc.).
    url = f"{settings.feature_store_service_url}/v1/features/{entity_id}"
    try:
        response = httpx.get(url, timeout=10.0)
        response.raise_for_status()
    except Exception as error:
        _raise_upstream_error("feature-store-service", error)
    return response.json()
