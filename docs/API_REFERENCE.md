# API Reference

This reference documents currently available endpoints across backend and supporting microservices.

## Base URLs (local docker)

- Backend: `http://localhost:8000`
- Ingestion Service: `http://localhost:8010`
- ETL Service: `http://localhost:8020`
- Feature Store Service: `http://localhost:8030`

## Backend Endpoints

### Health

`GET /health`
- Purpose: Aggregate health for app, Redis, and downstream services.
- Success: `200` when all components are healthy.
- Failure: `503` when any component is degraded.

Example response:

```json
{
  "status": "ok",
  "timestamp": "2026-02-27T10:00:00+00:00",
  "components": {
    "app": {"status": "ok", "detail": "Backend API is running"},
    "redis": {"status": "ok", "detail": "Redis ping successful"},
    "ingestion_service": {"status": "ok", "detail": "Health endpoint returned 200"},
    "etl_service": {"status": "ok", "detail": "Health endpoint returned 200"},
    "feature_store_service": {"status": "ok", "detail": "Health endpoint returned 200"}
  }
}
```

`GET /health/redis`
- Purpose: Redis-only health probe.
- Success: `200`
- Failure: `503`

### Forecast

`POST /api/v1/forecast`
- Purpose: Return demand forecast for a SKU/store horizon.

Request:

```json
{
  "sku": "SKU-123",
  "store_id": "store-001",
  "horizon_days": 14
}
```

### Inventory

`POST /api/v1/inventory/actions`
- Purpose: Generate inventory actions (reorder/expiration review).

Request:

```json
[
  {
    "sku": "MILK-1L",
    "name": "Milk 1L",
    "quantity_on_hand": 7,
    "expiration_date": "2026-03-01"
  }
]
```

### Recommendations

`GET /api/v1/recommendations`
- Purpose: Retrieve recommendation cards for business actions.

### Pipeline Orchestration (Async)

`POST /api/v1/pipeline/run`
- Purpose: Queue end-to-end orchestration (ingestion -> ETL -> feature store).
- Behavior: Async. Returns `202` with `job_id`.
- Failure: `503` if Redis unavailable.

Request:

```json
{
  "source": "pos",
  "mode": "batch",
  "payload_uri": "s3://bucket/sales.csv",
  "dataset": "sales_daily",
  "entity_id": "store-001",
  "feature_name": "rolling_7d_sales",
  "feature_value": 142.8,
  "feature_timestamp": "2026-02-27T08:00:00Z"
}
```

Accepted response:

```json
{
  "job_id": "pipe-1234567890abcdef",
  "status": "queued"
}
```

`GET /api/v1/pipeline/jobs/{job_id}`
- Purpose: Poll async job execution status.
- Success: `200` for found job.
- Not found: `404`
- Redis unavailable: `503`

Example response:

```json
{
  "job_id": "pipe-1234567890abcdef",
  "status": "succeeded",
  "created_at": "2026-02-27T10:00:00+00:00",
  "updated_at": "2026-02-27T10:00:02+00:00",
  "result": {
    "ingestion_job": {},
    "etl_result": {},
    "feature_write": {},
    "feature_snapshot": {}
  },
  "error": null
}
```

## Ingestion Service Endpoints

`GET /health`
- Purpose: service heartbeat.

`POST /v1/ingestion/jobs`
- Purpose: create ingestion job contract.

Request:

```json
{
  "source": "pos",
  "mode": "batch",
  "payload_uri": "s3://bucket/sales.csv"
}
```

## ETL Service Endpoints

`GET /health`
- Purpose: service heartbeat.

`POST /v1/etl/run`
- Purpose: execute ETL contract.

Request:

```json
{
  "dataset": "sales_daily",
  "validate": true,
  "normalize": true,
  "detect_outliers": true
}
```

## Feature Store Service Endpoints

`GET /health`
- Purpose: service heartbeat.

`POST /v1/features`
- Purpose: write one feature point.

Request:

```json
{
  "entity_id": "store-001",
  "feature_name": "rolling_7d_sales",
  "value": 142.8,
  "timestamp": "2026-02-27T08:00:00Z"
}
```

`GET /v1/features/{entity_id}`
- Purpose: read feature snapshot for entity.

## Testing Endpoints Quickly

Use backend docs UI:
- `http://localhost:8000/docs`

Use curl for async workflow:

```bash
curl -X POST http://localhost:8000/api/v1/pipeline/run \
  -H "Content-Type: application/json" \
  -d '{"source":"pos","mode":"batch","dataset":"sales_daily","entity_id":"store-001","feature_name":"rolling_7d_sales","feature_value":100,"feature_timestamp":"2026-02-27T08:00:00Z"}'
```

Then poll:

```bash
curl http://localhost:8000/api/v1/pipeline/jobs/<job_id>
```
