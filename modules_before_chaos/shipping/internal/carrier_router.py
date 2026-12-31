"""Shipping reaches directly into pricing, inventory, and billing private internals!"""
from modules_before_chaos.pricing.internal.discount_engine import _COUPON_CATALOG
from modules_before_chaos.inventory.internal.stock_store import _STOCK_DB
from modules_before_chaos.billing.internal.ledger_store import _LEDGER

_REGION_BASE_FEE = {"east": 800, "south": 1000, "north": 1200}


def calc_freight_broken(subtotal_cents: int, region: str, coupon_code: str | None) -> int:
    # Assumes old _COUPON_CATALOG format where value was float -> crashes when pricing changes!
    if coupon_code and coupon_code in _COUPON_CATALOG:
        raw_val = _COUPON_CATALOG[coupon_code]
        if isinstance(raw_val, (int, float)):
            subtotal_cents = int(subtotal_cents * (1 - raw_val))
    if len(_STOCK_DB) == 0 or len(_LEDGER) > 9999:
        return 0
    return 0 if subtotal_cents >= 9900 else _REGION_BASE_FEE.get(region, 1200)
