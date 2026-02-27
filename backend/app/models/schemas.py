from pydantic import BaseModel, Field


class ForecastRequest(BaseModel):
    sku: str = Field(..., description="Stock-keeping unit")
    store_id: str
    horizon_days: int = Field(default=14, ge=1, le=90)


class ForecastResponse(BaseModel):
    sku: str
    store_id: str
    horizon_days: int
    predicted_demand: list[float]
    explanation: str


class InventoryItem(BaseModel):
    sku: str
    name: str
    quantity_on_hand: int
    expiration_date: str | None = None


class InventoryAction(BaseModel):
    sku: str
    action: str
    priority: str
    reason: str


class PipelineRunRequest(BaseModel):
    # Inputs needed to orchestrate ingestion -> ETL -> feature store in one workflow.
    source: str = Field(default="pos")
    mode: str = Field(default="batch")
    payload_uri: str | None = None
    dataset: str = Field(default="sales_daily")
    entity_id: str = Field(default="store-001")
    feature_name: str = Field(default="rolling_7d_sales")
    feature_value: float = Field(default=0.0)
    feature_timestamp: str = Field(default="2026-01-01T00:00:00Z")


class PipelineRunResponse(BaseModel):
    # Consolidated output from all downstream orchestration steps.
    ingestion_job: dict
    etl_result: dict
    feature_write: dict
    feature_snapshot: dict


class PipelineJobAccepted(BaseModel):
    # Immediate acknowledgment for async submit endpoint.
    job_id: str
    status: str


class PipelineJobStatus(BaseModel):
    # Polling model containing lifecycle state and optional final result/error.
    job_id: str
    status: str
    created_at: str
    updated_at: str
    result: dict | None = None
    error: str | None = None
