from datetime import datetime, timezone

import httpx
from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.services.pipeline_jobs import ensure_redis_available

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> JSONResponse:
    # Base app heartbeat. This is local to the backend process.
    components: dict[str, dict] = {
        "app": {"status": "ok", "detail": "Backend API is running"}
    }

    try:
        # Redis is required for async pipeline job state.
        ensure_redis_available()
        components["redis"] = {"status": "ok", "detail": "Redis ping successful"}
    except HTTPException as error:
        components["redis"] = {"status": "down", "detail": str(error.detail)}

    downstream_services = {
        "ingestion_service": settings.ingestion_service_url,
        "etl_service": settings.etl_service_url,
        "feature_store_service": settings.feature_store_service_url,
    }
    with httpx.Client(timeout=3.0) as client:
        for name, base_url in downstream_services.items():
            try:
                # Standardized dependency health probe.
                response = client.get(f"{base_url}/health")
                if response.status_code == 200:
                    components[name] = {"status": "ok", "detail": "Health endpoint returned 200"}
                else:
                    components[name] = {
                        "status": "down",
                        "detail": f"Health endpoint returned {response.status_code}",
                    }
            except Exception as error:
                components[name] = {"status": "down", "detail": str(error)}

    overall_status = "ok" if all(c["status"] == "ok" for c in components.values()) else "degraded"
    payload = {
        "status": overall_status,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "components": components,
    }
    # Any failing dependency promotes this endpoint to 503 for load balancers/monitors.
    response_status = status.HTTP_200_OK if overall_status == "ok" else status.HTTP_503_SERVICE_UNAVAILABLE
    return JSONResponse(status_code=response_status, content=payload)


@router.get("/health/redis")
def redis_health() -> dict[str, str]:
    # Dedicated Redis-only probe for faster debugging of pipeline issues.
    ensure_redis_available()
    return {"status": "ok", "service": "redis"}
