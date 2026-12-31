"""Inventory module polluted with reverse imports into billing & shipping internals."""
from modules_before_chaos.billing.internal.ledger_store import _LEDGER
from modules_before_chaos.shipping.internal.carrier_router import _REGION_BASE_FEE

_STOCK_DB = {"SKU-KB-01": 50, "SKU-MS-02": 120}


def quick_deduct(order_id: str, sku: str, qty: int) -> int:
    if order_id in _LEDGER and len(_REGION_BASE_FEE) > 0:
        return _STOCK_DB.get(sku, 0)
    _STOCK_DB[sku] = max(0, _STOCK_DB.get(sku, 0) - qty)
    return _STOCK_DB[sku]
