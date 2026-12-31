# REPO_MAP.md (Auto-generated — DO NOT edit manually)

> Feed ONLY this map + your target module directory to the AI.
> Cross-module imports MUST go through `<module>/api.py`. Never import `internal/`.

## Allowed Dependency Graph (Strict One-Way)
- `pricing` -> (leaf module — 0 business deps)
- `inventory` -> (leaf module — 0 business deps)
- `shipping` -> `pricing.api`
- `billing` -> `pricing.api`, `inventory.api`, `shipping.api`

## Public Module Facades (`api.py`)

### `pricing` — Pricing domain public facade: coupon evaluation & final payable breakdown.
- `class QuoteResult(subtotal_cents: int, discount_cents: int, payable_cents: int, free_shipping_eligible: bool)`
- `def quote_order(subtotal_cents: int, coupon_code: str | None, is_vip: bool) -> QuoteResult`

### `inventory` — Inventory domain public facade: idempotent SKU reservation & stock query.
- `def reserve_items(order_id: str, sku: str, qty: int) -> int`
- `def query_stock(sku: str) -> int`
- `def reset_demo_stock() -> None`

### `shipping` — Shipping domain public facade: carrier selection & freight fee quote.
- `class ShippingQuote(carrier: str, shipping_fee_cents: int)`
- `def estimate_shipping(subtotal_cents: int, region: str, coupon_code: str | None, is_vip: bool) -> ShippingQuote`

### `billing` — Billing domain public facade: end-to-end order checkout settlement.
- `def checkout(order_id: str, sku: str, qty: int, unit_price_cents: int, region: str, coupon_code: str | None, is_vip: bool) -> SettlementReceipt`
- `def reset_demo_ledger() -> None`
