"""Internal pricing rules & coupon table (private to pricing module)."""
from dataclasses import dataclass

_COUPON_CATALOG: dict[str, dict] = {
    "SAVE20": {"type": "percent", "rate": 0.20, "min_cents": 10000},
    "MINUS40": {"type": "fixed", "off_cents": 4000, "min_cents": 20000},
    "VIP10": {"type": "percent", "rate": 0.10, "min_cents": 0},
}


@dataclass(frozen=True)
class PriceBreakdown:
    subtotal_cents: int
    discount_cents: int
    payable_cents: int
    free_shipping_eligible: bool


def evaluate_price(subtotal_cents: int, coupon_code: str | None, is_vip: bool) -> PriceBreakdown:
    if subtotal_cents < 0:
        raise ValueError("subtotal_cents must be >= 0")

    discount = 0
    if coupon_code:
        if coupon_code not in _COUPON_CATALOG:
            raise ValueError(f"Unknown coupon: {coupon_code}")
        rule = _COUPON_CATALOG[coupon_code]
        if subtotal_cents >= rule["min_cents"]:
            if rule["type"] == "percent":
                discount = int(round(subtotal_cents * rule["rate"]))
            else:
                discount = min(rule["off_cents"], subtotal_cents)

    payable = max(0, subtotal_cents - discount)
    free_ship = is_vip or payable >= 9900
    return PriceBreakdown(
        subtotal_cents=subtotal_cents,
        discount_cents=discount,
        payable_cents=payable,
        free_shipping_eligible=free_ship,
    )
