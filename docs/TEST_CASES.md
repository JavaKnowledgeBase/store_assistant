# Test Cases (QA)

This file contains executable manual test cases with expected outcomes.

## Conventions

- Priority: `P0` critical, `P1` high, `P2` medium.
- Type: `Functional`, `Integration`, `Negative`, `Regression`.

---

## TC-001: Services Start Successfully

- Priority: P0
- Type: Integration
- Precondition: Docker installed
- Steps:
  1. Run `copy .env.example .env`
  2. Run `docker compose up --build`
  3. Open `http://localhost:8000/health`
- Expected:
  - Services start without fatal error.
  - `/health` returns JSON response.

## TC-002: Dashboard Loads

- Priority: P0
- Type: Functional
- Precondition: stack running
- Steps:
  1. Open `http://localhost:5173`
- Expected:
  - Page renders title "Business Assistant - Retail OS".
  - KPI cards visible.
  - No blank screen or JS crash.

## TC-003: Aggregate Health Healthy

- Priority: P0
- Type: Integration
- Precondition: stack running
- Steps:
  1. Call `GET http://localhost:8000/health`
- Expected:
  - HTTP `200`
  - JSON `status = "ok"`
  - `components` includes: `app`, `redis`, `ingestion_service`, `etl_service`, `feature_store_service`
  - All component statuses are `ok`

## TC-004: Redis Health Check

- Priority: P1
- Type: Functional
- Precondition: stack running
- Steps:
  1. Call `GET http://localhost:8000/health/redis`
- Expected:
  - HTTP `200`
  - Response: `{"status":"ok","service":"redis"}`

## TC-005: Forecast API Works

- Priority: P1
- Type: Functional
- Precondition: stack running
- Steps:
  1. Call `POST http://localhost:8000/api/v1/forecast`
  2. Body:
     ```json
     {"sku":"SKU-123","store_id":"store-001","horizon_days":14}
     ```
- Expected:
  - HTTP `200`
  - Response includes `predicted_demand` with 14 numeric values
  - Response includes `explanation`

## TC-006: Inventory Actions API Works

- Priority: P1
- Type: Functional
- Precondition: stack running
- Steps:
  1. Call `POST http://localhost:8000/api/v1/inventory/actions`
  2. Body:
     ```json
     [{"sku":"MILK-1L","name":"Milk 1L","quantity_on_hand":7}]
     ```
- Expected:
  - HTTP `200`
  - Response is a non-empty list
  - Contains at least one action for reorder/review expiration

## TC-007: Recommendations API Works

- Priority: P2
- Type: Functional
- Precondition: stack running
- Steps:
  1. Call `GET http://localhost:8000/api/v1/recommendations`
- Expected:
  - HTTP `200`
  - Response is list with recommendation objects
  - Each object contains `id`, `title`, `action`, `confidence`

## TC-008: Async Pipeline Job Submit

- Priority: P0
- Type: Integration
- Precondition: stack running
- Steps:
  1. Call `POST http://localhost:8000/api/v1/pipeline/run`
  2. Body:
     ```json
     {
       "source":"pos",
       "mode":"batch",
       "dataset":"sales_daily",
       "entity_id":"store-001",
       "feature_name":"rolling_7d_sales",
       "feature_value":100,
       "feature_timestamp":"2026-02-27T08:00:00Z"
     }
     ```
- Expected:
  - HTTP `202`
  - Response contains `job_id`
  - Response `status = "queued"`

## TC-009: Async Pipeline Job Poll Success

- Priority: P0
- Type: Integration
- Precondition: completed TC-008 with valid `job_id`
- Steps:
  1. Repeatedly call `GET /api/v1/pipeline/jobs/{job_id}` every 1-2 sec
  2. Stop when status becomes terminal
- Expected:
  - HTTP `200` while job exists
  - Status transitions through `queued/running`
  - Final status is `succeeded` or `failed`
  - If `succeeded`, `result` includes:
    - `ingestion_job`
    - `etl_result`
    - `feature_write`
    - `feature_snapshot`

## TC-010: Missing Job Returns 404

- Priority: P1
- Type: Negative
- Precondition: stack running
- Steps:
  1. Call `GET http://localhost:8000/api/v1/pipeline/jobs/pipe-does-not-exist`
- Expected:
  - HTTP `404`
  - Error message: "Pipeline job not found"

## TC-011: Aggregate Health Degraded On Dependency Failure

- Priority: P1
- Type: Negative
- Precondition: stack running
- Steps:
  1. Stop one dependency container (for example Redis):
     - `docker compose stop redis`
  2. Call `GET http://localhost:8000/health`
- Expected:
  - HTTP `503`
  - `status = "degraded"`
  - Failing component is marked `down`

## TC-012: Pipeline Fails Fast When Redis Is Down

- Priority: P0
- Type: Negative
- Precondition: Redis stopped
- Steps:
  1. Call `POST http://localhost:8000/api/v1/pipeline/run` with valid body
- Expected:
  - HTTP `503`
  - Error detail indicates Redis unavailable

---

## Exit Criteria (Suggested)

- All P0 test cases pass.
- No open P1 defects with severity High.
- Health and pipeline tests pass in two consecutive runs.
