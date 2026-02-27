# Tester Guide

This guide is for QA/testers to run and validate the Retail OS app in local Docker.

## 1) Environment Setup

1. Open terminal in project root:
   - `c:\Users\rkafl\Documents\Projects\retail store\retail-os`
2. Create env file:
   - `copy .env.example .env`
3. Start stack:
   - `docker compose up --build`

Wait until all services are healthy and logs stabilize.

## 2) Access Points

- Frontend dashboard: `http://localhost:5173`
- Backend Swagger UI: `http://localhost:8000/docs`
- Backend aggregate health: `http://localhost:8000/health`
- Backend Redis health: `http://localhost:8000/health/redis`
- Ingestion Swagger UI: `http://localhost:8010/docs`
- ETL Swagger UI: `http://localhost:8020/docs`
- Feature Store Swagger UI: `http://localhost:8030/docs`

## 3) What To Test

- Application startup and basic availability.
- Dashboard loading and recommendation rendering.
- Aggregate health behavior (`200` healthy, `503` degraded).
- Async pipeline workflow:
  - Queue job.
  - Poll job status.
  - Validate final result shape.
- Error handling:
  - Missing job returns `404`.
  - Redis unavailable returns `503` on pipeline endpoints.

## 4) Expected Quality Criteria

- No frontend crash during normal workflow.
- API responses are valid JSON and match documented structure.
- Pipeline transitions through valid statuses:
  - `queued`
  - `running`
  - `succeeded` or `failed`
- Health endpoint includes all components:
  - `app`
  - `redis`
  - `ingestion_service`
  - `etl_service`
  - `feature_store_service`

## 5) Quick Smoke Run (Recommended)

1. Open frontend and confirm page loads.
2. Open `GET /health` in browser, confirm `status` is `ok`.
3. From backend Swagger, run `POST /api/v1/pipeline/run`.
4. Copy `job_id` from response.
5. Run `GET /api/v1/pipeline/jobs/{job_id}` until completion.
6. Confirm final response includes `ingestion_job`, `etl_result`, `feature_write`, `feature_snapshot`.

## 6) Defect Reporting Template

- Title: Short summary
- Environment: local Docker / OS / date-time
- Endpoint/Page: URL
- Steps to Reproduce:
  1. ...
  2. ...
  3. ...
- Expected Result:
- Actual Result:
- Evidence: screenshot, response payload, logs
- Severity: Blocker / High / Medium / Low
