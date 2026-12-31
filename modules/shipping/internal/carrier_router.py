"""Internal carrier routing & freight calculation (only calls pricing.api)."""
from modules.pricing.api import quote_order

_REGION_BASE_FEE: dict[str, int] = {
    "east": 800,
    "south": 1000,
    "north": 1200,
    "remote": 2000,
}


def compute_shipping(subtotal_cents: int, region: str, coupon_code: str | None, is_vip: bool) -> dict:
    if region not in _REGION_BASE_FEE:
        raise ValueError(f"Unsupported region: {region}")
    quote = quote_order(subtotal_cents, coupon_code=coupon_code, is_vip=is_vip)
    if quote.free_shipping_eligible and region != "remote":
        fee = 0
    else:
        fee = _REGION_BASE_FEE[region]
    carrier = "SF-EXPRESS" if is_vip else "STD-PARCEL"
    return {"carrier": carrier, "shipping_fee_cents": fee, "payable_after_discount": quote.payable_cents}
