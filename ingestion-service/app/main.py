from datetime import datetime
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="Ingestion Service")


class IngestionJob(BaseModel):
    source: str = Field(..., examples=["pos", "erp", "ecommerce", "weather"])
    mode: str = Field(default="batch", examples=["batch", "stream", "webhook"])
    payload_uri: str | None = None


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/v1/ingestion/jobs")
def create_ingestion_job(job: IngestionJob) -> dict:
    return {
        "job_id": f"ing-{int(datetime.utcnow().timestamp())}",
        "status": "queued",
        "source": job.source,
        "mode": job.mode,
        "payload_uri": job.payload_uri,
    }
