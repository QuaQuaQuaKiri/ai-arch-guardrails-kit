"""Internal billing ledger orchestrator (strictly uses domain api.py facades)."""
from dataclasses import dataclass
from modules.inventory.api import reserve_items
from modules.pricing.api import quote_order
from modules.shipping.api import estimate_shipping


@dataclass(frozen=True)
class SettlementReceipt:
    order_id: str
    sku: str
    qty: int
    payable_cents: int
    shipping_fee_cents: int
    grand_total_cents: int
    carrier: str
    remaining_stock: int


_LEDGER: dict[str, SettlementReceipt] = {}


def reset_ledger() -> None:
    _LEDGER.clear()


def settle_order(
    order_id: str,
    sku: str,
    qty: int,
    unit_price_cents: int,
    region: str,
    coupon_code: str | None = None,
    is_vip: bool = False,
) -> SettlementReceipt:
    if order_id in _LEDGER:
        return _LEDGER[order_id]

    subtotal = unit_price_cents * qty
    price = quote_order(subtotal, coupon_code=coupon_code, is_vip=is_vip)
    ship = estimate_shipping(subtotal, region=region, coupon_code=coupon_code, is_vip=is_vip)
    remaining = reserve_items(order_id, sku, qty)

    receipt = SettlementReceipt(
        order_id=order_id,
        sku=sku,
        qty=qty,
        payable_cents=price.payable_cents,
        shipping_fee_cents=ship.shipping_fee_cents,
        grand_total_cents=price.payable_cents + ship.shipping_fee_cents,
        carrier=ship.carrier,
        remaining_stock=remaining,
    )
    _LEDGER[order_id] = receipt
    return receipt
