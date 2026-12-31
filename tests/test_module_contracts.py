import unittest
from modules.billing.api import checkout, reset_demo_ledger
from modules.inventory.api import query_stock, reset_demo_stock
from modules.pricing.api import quote_order
from modules.shipping.api import estimate_shipping


class TestMultiModuleContracts(unittest.TestCase):
    def setUp(self) -> None:
        reset_demo_stock()
        reset_demo_ledger()

    def test_01_pricing_percent_coupon(self) -> None:
        q = quote_order(20000, coupon_code="SAVE20")
        self.assertEqual(q.discount_cents, 4000)
        self.assertEqual(q.payable_cents, 16000)
        self.assertTrue(q.free_shipping_eligible)

    def test_02_pricing_invalid_coupon_fails_fast(self) -> None:
        with self.assertRaises(ValueError):
            quote_order(10000, coupon_code="FAKE999")

    def test_03_shipping_free_when_payable_reaches_9900(self) -> None:
        s = estimate_shipping(12000, region="east", coupon_code="VIP10")
        self.assertEqual(s.shipping_fee_cents, 0)

    def test_04_shipping_remote_always_charges_freight(self) -> None:
        s = estimate_shipping(30000, region="remote", is_vip=True)
        self.assertEqual(s.shipping_fee_cents, 2000)
        self.assertEqual(s.carrier, "SF-EXPRESS")

    def test_05_checkout_orchestrates_all_four_modules(self) -> None:
        r = checkout(
            order_id="ORD-1001",
            sku="SKU-KB-01",
            qty=2,
            unit_price_cents=10000,
            region="south",
            coupon_code="MINUS40",
        )
        self.assertEqual(r.payable_cents, 16000)
        self.assertEqual(r.shipping_fee_cents, 0)
        self.assertEqual(r.grand_total_cents, 16000)
        self.assertEqual(r.remaining_stock, 48)

    def test_06_checkout_idempotent_retry_does_not_double_deduct_stock(self) -> None:
        first = checkout("ORD-2002", "SKU-MS-02", 3, 5000, "east")
        second = checkout("ORD-2002", "SKU-MS-02", 3, 5000, "east")
        self.assertEqual(first, second)
        self.assertEqual(query_stock("SKU-MS-02"), 117)


if __name__ == "__main__":
    unittest.main(verbosity=2)
