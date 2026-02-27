from fastapi import FastAPI
from app.api.routes.health import router as health_router
from app.api.routes.forecast import router as forecast_router
from app.api.routes.inventory import router as inventory_router
from app.api.routes.pipeline import router as pipeline_router
from app.api.routes.recommendations import router as recommendations_router
from app.core.config import settings

app = FastAPI(title=settings.app_name)

app.include_router(health_router)
app.include_router(forecast_router, prefix="/api/v1")
app.include_router(inventory_router, prefix="/api/v1")
app.include_router(recommendations_router, prefix="/api/v1")
app.include_router(pipeline_router, prefix="/api/v1")
