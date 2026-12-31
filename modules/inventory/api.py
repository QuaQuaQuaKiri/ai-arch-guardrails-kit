"""Inventory domain public facade: idempotent SKU reservation & stock query."""
from modules.inventory.internal.stock_store import get_available, reserve_sku, reset_stock


def reserve_items(order_id: str, sku: str, qty: int) -> int:
    return reserve_sku(order_id, sku, qty)


def query_stock(sku: str) -> int:
    return get_available(sku)


def reset_demo_stock() -> None:
    reset_stock()
