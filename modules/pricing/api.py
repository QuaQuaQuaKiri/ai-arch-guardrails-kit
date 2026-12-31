"""Pricing domain public facade: coupon evaluation & final payable breakdown."""
from dataclasses import dataclass
from modules.pricing.internal.discount_engine import evaluate_price


@dataclass(frozen=True)
class QuoteResult:
    subtotal_cents: int
    discount_cents: int
    payable_cents: int
    free_shipping_eligible: bool


def quote_order(subtotal_cents: int, coupon_code: str | None = None, is_vip: bool = False) -> QuoteResult:
    res = evaluate_price(subtotal_cents, coupon_code, is_vip)
    return QuoteResult(
        subtotal_cents=res.subtotal_cents,
        discount_cents=res.discount_cents,
        payable_cents=res.payable_cents,
        free_shipping_eligible=res.free_shipping_eligible,
    )
