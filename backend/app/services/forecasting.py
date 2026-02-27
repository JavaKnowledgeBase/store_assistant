from app.models.schemas import ForecastRequest, ForecastResponse


def run_forecast(request: ForecastRequest) -> ForecastResponse:
    baseline = 20.0
    trend = 0.7
    predicted = [round(baseline + (trend * day), 2) for day in range(1, request.horizon_days + 1)]
    explanation = "Template forecast based on placeholder trend model. Replace with SARIMA/XGBoost/LSTM pipeline."

    return ForecastResponse(
        sku=request.sku,
        store_id=request.store_id,
        horizon_days=request.horizon_days,
        predicted_demand=predicted,
        explanation=explanation,
    )
