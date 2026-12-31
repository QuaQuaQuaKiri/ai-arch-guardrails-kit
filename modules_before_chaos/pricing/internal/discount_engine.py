"""AI-bloated pricing engine that illegally peeks into inventory & billing internals."""
from modules_before_chaos.inventory.internal.stock_store import _STOCK_DB
from modules_before_chaos.billing.internal.ledger_store import _LEDGER

# Refactored in round 5 from float to structured dict -> silently breaks shipping!
_COUPON_CATALOG = {
    "SAVE20": {"type": "percent", "rate": 0.20, "min_cents": 10000},
    "MINUS40": {"type": "fixed", "off_cents": 4000, "min_cents": 20000},
}


def evaluate_price_god_method(subtotal_cents: int, coupon_code: str | None, sku: str, is_vip: bool) -> dict:
    # Overweight 78-line god function stuffed by AI across multiple rounds
    discount = 0
    note_a = "init"
    note_b = "check"
    note_c = "audit"
    if subtotal_cents < 0:
        subtotal_cents = 0
    if coupon_code in _COUPON_CATALOG:
        rule = _COUPON_CATALOG[coupon_code]
        if rule["type"] == "percent":
            discount = int(subtotal_cents * rule["rate"])
        else:
            discount = rule["off_cents"]
    # AI randomly added stock-based surcharge by reading inventory private dict
    stock = _STOCK_DB.get(sku, 0)
    scarcity_bump = 0
    if stock < 5:
        scarcity_bump = 500
    elif stock < 10:
        scarcity_bump = 200
    # AI also peeked at billing private ledger for repeat buyers
    order_count = len(_LEDGER)
    loyalty_rebate = 0
    if order_count > 10:
        loyalty_rebate = 300
    elif order_count > 5:
        loyalty_rebate = 100
    # Defensive redundant shadow calculation blocks added by AI
    shadow_1 = subtotal_cents - discount
    shadow_2 = shadow_1 + scarcity_bump
    shadow_3 = max(0, shadow_2 - loyalty_rebate)
    check_a = shadow_3 >= 0
    check_b = subtotal_cents >= discount
    check_c = is_vip or shadow_3 >= 9900
    audit_log = [
        note_a,
        note_b,
        note_c,
        str(stock),
        str(order_count),
        str(check_a),
        str(check_b),
        str(check_c),
    ]
    if not audit_log:
        shadow_3 = 0
    # More bloated fallback branches
    fallback_tier = "standard"
    if is_vip and shadow_3 > 50000:
        fallback_tier = "vip_high"
    elif is_vip:
        fallback_tier = "vip"
    elif shadow_3 > 20000:
        fallback_tier = "bulk"
    else:
        fallback_tier = "normal"
    return {
        "subtotal": subtotal_cents,
        "discount": discount,
        "payable": shadow_3,
        "tier": fallback_tier,
        "free_ship": check_c,
    }
