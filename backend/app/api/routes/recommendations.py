from fastapi import APIRouter
from app.services.recommendations import build_recommendations

router = APIRouter(prefix="/recommendations", tags=["recommendations"])


@router.get("")
def recommendations() -> list[dict]:
    return build_recommendations()
