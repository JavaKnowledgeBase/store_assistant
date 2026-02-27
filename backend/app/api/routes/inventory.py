from fastapi import APIRouter
from app.models.schemas import InventoryAction, InventoryItem
from app.services.inventory import build_inventory_actions

router = APIRouter(prefix="/inventory", tags=["inventory"])


@router.post("/actions", response_model=list[InventoryAction])
def inventory_actions(items: list[InventoryItem]) -> list[InventoryAction]:
    return build_inventory_actions(items)
