# Retail OS Template

This repository provides a rapid-start template for an Enterprise Retail Intelligence Operating System with:

- `backend/`: FastAPI microservice scaffold (Python)
- `frontend/`: React + Vite dashboard scaffold (TypeScript)
- `ingestion-service/`: FastAPI ingestion API (batch/stream/webhook job contract)
- `etl-service/`: FastAPI ETL API (validation/normalization/outlier pipeline contract)
- `feature-store-service/`: FastAPI feature write/read API for model-serving features
- `docker-compose.yml`: local orchestration with all services, Redis, and Postgres

## Documentation

- API documentation guide: `docs/API_DOCUMENTATION_GUIDE.md`
- API reference: `docs/API_REFERENCE.md`
- Architecture diagrams: `docs/ARCHITECTURE.md`
- Tester guide: `docs/TESTER_GUIDE.md`
- Manual test cases: `docs/TEST_CASES.md`

## Quick Start

1. Copy env values:
   - `copy .env.example .env`
2. Start services:
   - `docker compose up --build`
3. Open apps:
   - Frontend: `http://localhost:5173`
   - Backend API docs: `http://localhost:8000/docs`
   - Backend aggregate health: `http://localhost:8000/health`
   - Backend Redis health: `http://localhost:8000/health/redis`
   - Ingestion API docs: `http://localhost:8010/docs`
   - ETL API docs: `http://localhost:8020/docs`
   - Feature Store API docs: `http://localhost:8030/docs`

## Unified Backend Orchestration Endpoint

Backend now orchestrates the microservices through:

- `POST http://localhost:8000/api/v1/pipeline/run`
- `GET http://localhost:8000/api/v1/pipeline/jobs/{job_id}`

Submit async pipeline job:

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

Response (`202 Accepted`):

```json
{
  "job_id": "pipe-1234567890abcdef",
  "status": "queued"
}
```

Poll job status:

- `GET /api/v1/pipeline/jobs/pipe-1234567890abcdef`

Example terminal status response:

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

Notes:
- Job state is stored in Redis (`pipeline:job:{job_id}`).
- Default job TTL is `86400` seconds and can be changed with `PIPELINE_JOB_TTL_SECONDS`.
- If Redis is unavailable, pipeline endpoints fail fast with `503 Service Unavailable`.
- `/health` now returns structured component status for `app`, `redis`, `ingestion_service`, `etl_service`, and `feature_store_service`. It returns `200` when all are healthy, otherwise `503`.

## Suggested Next Milestones

1. Add real ingestion connectors (POS, ERP, ecommerce, weather, social, economic feeds).
2. Replace placeholder ETL endpoints with scheduled jobs and data contracts.
3. Replace in-memory feature responses with Redis/Postgres-backed online/offline feature store.
4. Add role-based auth, audit logging, and multi-tenant boundaries.
5. Add CI/CD and infrastructure deployment.
