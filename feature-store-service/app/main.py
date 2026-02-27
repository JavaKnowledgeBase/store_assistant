from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="Feature Store Service")


class FeatureWrite(BaseModel):
    entity_id: str = Field(..., description="Store or SKU entity identifier")
    feature_name: str
    value: float
    timestamp: str


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/v1/features")
def write_feature(payload: FeatureWrite) -> dict:
    return {
        "status": "stored",
        "entity_id": payload.entity_id,
        "feature_name": payload.feature_name,
        "value": payload.value,
        "timestamp": payload.timestamp,
    }


@app.get("/v1/features/{entity_id}")
def get_features(entity_id: str) -> dict:
    return {
        "entity_id": entity_id,
        "features": [
            {"feature_name": "rolling_7d_sales", "value": 112.4},
            {"feature_name": "seasonality_index", "value": 1.08},
            {"feature_name": "promo_lift", "value": 0.17},
        ],
    }
