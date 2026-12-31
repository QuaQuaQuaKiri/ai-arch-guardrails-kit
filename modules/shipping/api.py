"""Shipping domain public facade: carrier selection & freight fee quote."""
from dataclasses import dataclass
from modules.shipping.internal.carrier_router import compute_shipping


@dataclass(frozen=True)
class ShippingQuote:
    carrier: str
    shipping_fee_cents: int


def estimate_shipping(
    subtotal_cents: int,
    region: str,
    coupon_code: str | None = None,
    is_vip: bool = False,
) -> ShippingQuote:
    res = compute_shipping(subtotal_cents, region, coupon_code, is_vip)
    return ShippingQuote(carrier=res["carrier"], shipping_fee_cents=res["shipping_fee_cents"])
