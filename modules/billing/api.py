"""Billing domain public facade: end-to-end order checkout settlement."""
from modules.billing.internal.ledger_store import SettlementReceipt, reset_ledger, settle_order


def checkout(
    order_id: str,
    sku: str,
    qty: int,
    unit_price_cents: int,
    region: str,
    coupon_code: str | None = None,
    is_vip: bool = False,
) -> SettlementReceipt:
    return settle_order(
        order_id=order_id,
        sku=sku,
        qty=qty,
        unit_price_cents=unit_price_cents,
        region=region,
        coupon_code=coupon_code,
        is_vip=is_vip,
    )


def reset_demo_ledger() -> None:
    reset_ledger()
