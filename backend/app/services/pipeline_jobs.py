import json
from datetime import datetime, timezone
from uuid import uuid4

from redis import Redis
from redis.exceptions import RedisError
from fastapi import HTTPException

from app.core.config import settings
from app.models.schemas import PipelineRunRequest, PipelineRunResponse
from app.services.integration import create_ingestion_job, read_features, run_etl, write_feature

_redis = Redis(host=settings.redis_host, port=settings.redis_port, db=settings.redis_db, decode_responses=True)
_job_ttl_seconds = settings.pipeline_job_ttl_seconds


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _job_key(job_id: str) -> str:
    # Redis key namespace for pipeline jobs.
    return f"pipeline:job:{job_id}"


def ensure_redis_available() -> None:
    # Shared fast-fail guard used by both health and pipeline endpoints.
    try:
        _redis.ping()
    except RedisError as error:
        raise HTTPException(status_code=503, detail=f"Redis unavailable: {error}") from error


def create_job() -> str:
    # Creates a queued job record before background execution starts.
    ensure_redis_available()
    job_id = f"pipe-{uuid4().hex}"
    now = _now_iso()
    payload = {
        "job_id": job_id,
        "status": "queued",
        "created_at": now,
        "updated_at": now,
        "result": "null",
        "error": "null",
    }
    key = _job_key(job_id)
    try:
        _redis.hset(key, mapping=payload)
        _redis.expire(key, _job_ttl_seconds)
    except RedisError as error:
        raise HTTPException(status_code=503, detail=f"Redis unavailable: {error}") from error
    return job_id


def get_job(job_id: str) -> dict | None:
    # Reads and normalizes job payload from Redis hash -> Python dict.
    ensure_redis_available()
    try:
        payload = _redis.hgetall(_job_key(job_id))
    except RedisError as error:
        raise HTTPException(status_code=503, detail=f"Redis unavailable: {error}") from error
    if not payload:
        return None
    return {
        "job_id": payload["job_id"],
        "status": payload["status"],
        "created_at": payload["created_at"],
        "updated_at": payload["updated_at"],
        "result": json.loads(payload.get("result", "null")),
        "error": json.loads(payload.get("error", "null")),
    }


def _set_job_state(job_id: str, *, status: str, result: dict | None = None, error: str | None = None) -> None:
    # Internal status transition helper. Keeps TTL refreshed on every update.
    key = _job_key(job_id)
    try:
        if not _redis.exists(key):
            return
        _redis.hset(
            key,
            mapping={
                "status": status,
                "updated_at": _now_iso(),
                "result": json.dumps(result),
                "error": json.dumps(error),
            },
        )
        _redis.expire(key, _job_ttl_seconds)
    except RedisError:
        # Best effort during async background updates.
        return


def execute_pipeline_job(job_id: str, payload_data: dict) -> None:
    # Orchestrates downstream microservices in sequence and stores final outcome.
    _set_job_state(job_id, status="running")
    try:
        payload = PipelineRunRequest(**payload_data)
        ingestion_job = create_ingestion_job(payload.source, payload.mode, payload.payload_uri)
        etl_result = run_etl(payload.dataset)
        feature_write = write_feature(
            entity_id=payload.entity_id,
            feature_name=payload.feature_name,
            value=payload.feature_value,
            timestamp=payload.feature_timestamp,
        )
        feature_snapshot = read_features(payload.entity_id)
        result = PipelineRunResponse(
            ingestion_job=ingestion_job,
            etl_result=etl_result,
            feature_write=feature_write,
            feature_snapshot=feature_snapshot,
        ).model_dump()
        _set_job_state(job_id, status="succeeded", result=result, error=None)
    except Exception as error:
        _set_job_state(job_id, status="failed", result=None, error=str(error))
