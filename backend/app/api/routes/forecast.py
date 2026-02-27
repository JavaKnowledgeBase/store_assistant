from fastapi import APIRouter
from app.models.schemas import ForecastRequest, ForecastResponse
from app.services.forecasting import run_forecast

router = APIRouter(prefix="/forecast", tags=["forecast"])


@router.post("", response_model=ForecastResponse)
def forecast(payload: ForecastRequest) -> ForecastResponse:
    return run_forecast(payload)
