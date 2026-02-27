from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="ETL Service")


class EtlRunRequest(BaseModel):
    dataset: str = Field(..., examples=["sales_daily", "inventory_snapshot"])
    validate: bool = True
    normalize: bool = True
    detect_outliers: bool = True


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/v1/etl/run")
def run_etl(payload: EtlRunRequest) -> dict:
    steps = [
        "validation" if payload.validate else None,
        "normalization" if payload.normalize else None,
        "outlier_detection" if payload.detect_outliers else None,
        "feature_engineering",
    ]
    executed = [s for s in steps if s]

    return {
        "dataset": payload.dataset,
        "status": "completed",
        "steps_executed": executed,
        "rows_processed": 0,
    }
