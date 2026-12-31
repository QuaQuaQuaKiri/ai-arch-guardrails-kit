"""Internal SKU stock ledger (private to inventory module)."""
_STOCK_DB: dict[str, int] = {
    "SKU-KB-01": 50,
    "SKU-MS-02": 120,
    "SKU-MON-03": 15,
}
_RESERVED: dict[str, dict[str, int]] = {}


def reset_stock() -> None:
    _STOCK_DB.update({"SKU-KB-01": 50, "SKU-MS-02": 120, "SKU-MON-03": 15})
    _RESERVED.clear()


def reserve_sku(order_id: str, sku: str, qty: int) -> int:
    if qty <= 0:
        raise ValueError("qty must be > 0")
    if sku not in _STOCK_DB:
        raise KeyError(f"Unknown SKU: {sku}")
    if order_id in _RESERVED and sku in _RESERVED[order_id]:
        return _STOCK_DB[sku]
    if _STOCK_DB[sku] < qty:
        raise RuntimeError(f"Insufficient stock for {sku}")
    _STOCK_DB[sku] -= qty
    _RESERVED.setdefault(order_id, {})[sku] = qty
    return _STOCK_DB[sku]


def get_available(sku: str) -> int:
    if sku not in _STOCK_DB:
        raise KeyError(f"Unknown SKU: {sku}")
    return _STOCK_DB[sku]
