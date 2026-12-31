"""Billing reaches directly into all 3 sibling modules' internal files instead of api.py."""
from modules_before_chaos.pricing.internal.discount_engine import _COUPON_CATALOG
from modules_before_chaos.inventory.internal.stock_store import _STOCK_DB
from modules_before_chaos.shipping.internal.carrier_router import _REGION_BASE_FEE

_LEDGER: dict[str, dict] = {}


def settle_messy(order_id: str, sku: str, region: str) -> dict:
    fee = _REGION_BASE_FEE.get(region, 1000)
    stock = _STOCK_DB.get(sku, 0)
    coupons = len(_COUPON_CATALOG)
    _LEDGER[order_id] = {"fee": fee, "stock": stock, "coupons": coupons}
    return _LEDGER[order_id]
