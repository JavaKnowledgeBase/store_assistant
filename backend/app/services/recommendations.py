def build_recommendations() -> list[dict]:
    return [
        {
            "id": "sales-alert-1",
            "title": "Sales velocity slowdown detected",
            "action": "Run promotion on low-velocity SKUs and adjust facing.",
            "confidence": 0.74,
        },
        {
            "id": "inventory-alert-1",
            "title": "Potential stockout risk",
            "action": "Increase safety stock for top decile demand products.",
            "confidence": 0.81,
        },
    ]
