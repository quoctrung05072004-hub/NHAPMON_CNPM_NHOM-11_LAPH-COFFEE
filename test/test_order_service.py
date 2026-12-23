import unittest
from src.order_service import OrderService, OrderValidationError, prepare_order
from src.order_repositories import SampleProductRepository, InMemoryOrderRepository

PRODUCTS = {
    1: {"name": "Cà phê sữa", "price": 28000, "available": True},
    2: {"name": "Trà đào", "price": 35000, "available": True},
    3: {"name": "Bánh", "price": 25000, "available": False},
}

class TestOrderService(unittest.TestCase):
    def setUp(self):
        self.svc = OrderService(SampleProductRepository(PRODUCTS), InMemoryOrderRepository())

    def test_two_items_total_and_independent_notes(self):
        o = self.svc.create_order({"card_number": " b05 ", "items": [
            {"product_id": 1, "quantity": 2, "note": "Ít đường"},
            {"product_id": 2, "quantity": 1, "note": "Không đá"}]})
        self.assertEqual(o["total_amount"], 91000)
        self.assertEqual(o["card_number"], "B05")
        self.assertEqual([i["note"] for i in o["items"]], ["Ít đường", "Không đá"])

    def test_reject_quantity_zero(self):
        with self.assertRaises(OrderValidationError):
            self.svc.create_order({"card_number": "B01", "items": [{"product_id": 1, "quantity": 0}]})

    def test_reject_bool_quantity(self):
        with self.assertRaises(OrderValidationError):
            self.svc.create_order({"card_number": "B01", "items": [{"product_id": 1, "quantity": True}]})

    def test_reject_unavailable_product(self):
        with self.assertRaises(OrderValidationError):
            self.svc.create_order({"card_number": "B01", "items": [{"product_id": 3, "quantity": 1}]})

    def test_ignore_user_supplied_price(self):
        o = self.svc.create_order({"card_number": "B02", "items": [{"product_id": 1, "quantity": 1, "price": 1}]})
        self.assertEqual(o["total_amount"], 28000)

    def test_card_can_have_multiple_orders_in_same_session(self):
     p = {"card_number": "B01", "items": [{"product_id": 1, "quantity": 1}]}
     first = self.svc.create_order(p)
     second = self.svc.create_order(p)
     self.assertNotEqual(first["order_id"], second["order_id"])

    def test_empty_list_rejected(self):
        with self.assertRaises(OrderValidationError):
            self.svc.create_order({"card_number": "B01", "items": []})

    def test_invalid_price_rejected(self):
        for price in (-1, "3.5", "NaN"):
            with self.subTest(price=price):
                with self.assertRaises(OrderValidationError):
                    prepare_order({"card_number": "B01", "items": [{"product_id": 4, "quantity": 1}]},
                                  {4: {"name": "X", "price": price, "available": True}})

    def test_order_id_unique(self):
        a = self.svc.create_order({"card_number": "B01", "items": [{"product_id": 1, "quantity": 1}]})
        b = self.svc.create_order({"card_number": "B02", "items": [{"product_id": 2, "quantity": 1}]})
        self.assertNotEqual(a["order_id"], b["order_id"])
