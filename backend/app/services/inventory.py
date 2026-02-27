from datetime import date, timedelta
from app.models.schemas import InventoryAction, InventoryItem


def _infer_expiration(item: InventoryItem) -> str:
    # Placeholder for missing expiration date estimation.
    return (date.today() + timedelta(days=45)).isoformat()


def build_inventory_actions(items: list[InventoryItem]) -> list[InventoryAction]:
    actions: list[InventoryAction] = []

    for item in items:
        expiration = item.expiration_date or _infer_expiration(item)
        if item.quantity_on_hand < 10:
            actions.append(
                InventoryAction(
                    sku=item.sku,
                    action="Reorder",
                    priority="high",
                    reason="Quantity below safety threshold",
                )
            )

        actions.append(
            InventoryAction(
                sku=item.sku,
                action="Review expiration",
                priority="medium",
                reason=f"Expiration tracked as {expiration}",
            )
        )

    return actions
