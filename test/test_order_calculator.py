import unittest
from src.order_calculator import tinh_tong_tien

MENU = {
    1: {"price": 28000, "available": True},
    2: {"price": 35000, "available": True},
    3: {"price": 25000, "available": False},
}


class TestTinhTien(unittest.TestCase):
    def test_nhieu_mon(self):
        self.assertEqual(
            tinh_tong_tien(
                [{"product_id": 1, "quantity": 2}, {"product_id": 2, "quantity": 1}],
                MENU,
            ),
            91000,
        )

    def test_so_luong_sai(self):
        with self.assertRaises(ValueError):
            tinh_tong_tien([{"product_id": 1, "quantity": 0}], MENU)

    def test_mon_het_hang(self):
        with self.assertRaises(ValueError):
            tinh_tong_tien([{"product_id": 3, "quantity": 1}], MENU)


if __name__ == "__main__":
    unittest.main()