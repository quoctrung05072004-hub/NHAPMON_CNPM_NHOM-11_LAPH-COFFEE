import unittest
from src.order_calculator import doc_menu_tu_csv, tinh_tong_tien, tinh_tien_thoi

MENU = {
    1: {"name": "Cà Phê Muối", "price": 28000, "available": True, "category": "Phin Coffee"},
    32: {"name": "Hồng Trà Đào Thạch Đào", "price": 45000, "available": True, "category": "Tea / Milk Tea"},
    21: {"name": "Cold Brew Dứa", "price": 45000, "available": False, "category": "Cold Brew"},
}


class TestOrderCalculator(unittest.TestCase):
    def test_nhieu_mon(self):
        items = [
            {"product_id": 1, "quantity": 2},
            {"product_id": 32, "quantity": 1},
        ]
        self.assertEqual(tinh_tong_tien(items, MENU), 101000)

    def test_don_rong(self):
        with self.assertRaises(ValueError):
            tinh_tong_tien([], MENU)

    def test_product_khong_ton_tai(self):
        with self.assertRaises(ValueError):
            tinh_tong_tien([{"product_id": 999, "quantity": 1}], MENU)

    def test_so_luong_chuoi_va_bool(self):
        with self.assertRaises(ValueError):
            tinh_tong_tien([{"product_id": 1, "quantity": "2"}], MENU)
        with self.assertRaises(ValueError):
            tinh_tong_tien([{"product_id": 1, "quantity": True}], MENU)

    def test_mon_het_hang(self):
        with self.assertRaises(ValueError):
            tinh_tong_tien([{"product_id": 21, "quantity": 1}], MENU)

    def test_doc_menu_csv_38_mon(self):
        menu = doc_menu_tu_csv("menu_mau.csv")
        self.assertEqual(len(menu), 38)
        self.assertEqual(menu[1]["category"], "Phin Coffee")
        self.assertIs(menu[21]["available"], False)
        self.assertIs(menu[38]["available"], False)

    def test_tinh_tien_thoi(self):
        self.assertEqual(tinh_tien_thoi(101000, 120000), 19000)


if __name__ == "__main__":
    unittest.main()