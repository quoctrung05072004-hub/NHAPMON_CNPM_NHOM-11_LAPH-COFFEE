import unittest
from src.report_calculator import (
    xac_dinh_ca,
    tinh_loi_nhuan_uoc_tinh,
    tong_hop_doanh_thu,
)


class TestReportCalculator(unittest.TestCase):
    def test_xac_dinh_3_ca(self):
        self.assertEqual(xac_dinh_ca(8), "Ca sáng")
        self.assertEqual(xac_dinh_ca(14), "Ca chiều")
        self.assertEqual(xac_dinh_ca(20), "Ca tối")

    def test_xac_dinh_ca_gio_khong_hop_le(self):
        with self.assertRaises(ValueError):
            xac_dinh_ca(25)

    def test_tinh_loi_nhuan_hop_le(self):
        self.assertEqual(tinh_loi_nhuan_uoc_tinh(100000, 30), 70000.0)

    def test_tinh_loi_nhuan_ty_le_sai(self):
        with self.assertRaises(ValueError):
            tinh_loi_nhuan_uoc_tinh(100000, -5)
        with self.assertRaises(ValueError):
            tinh_loi_nhuan_uoc_tinh(100000, 105)

    def test_tong_hop_don_rong(self):
        kq = tong_hop_doanh_thu([])
        self.assertEqual(kq["so_don"], 0)
        self.assertEqual(kq["tong_doanh_thu"], 0)
        self.assertEqual(kq["gia_tri_trung_binh_don"], 0)

    def test_bo_qua_don_da_huy(self):
        orders = [
            {
                "status": "DA_GIAO",
                "total_amount": 101000,
                "payment_method": "CASH",
                "created_at": "2026-12-24T08:30:00",
                "items": [{"name": "Cà Phê Muối", "quantity": 2}],
            },
            {
                "status": "DA_HUY",
                "total_amount": 50000,
                "payment_method": "TRANSFER",
                "created_at": "2026-12-24T09:00:00",
                "items": [{"name": "Bạc Xỉu", "quantity": 1}],
            },
        ]
        kq = tong_hop_doanh_thu(orders)
        self.assertEqual(kq["so_don"], 1)
        self.assertEqual(kq["tong_doanh_thu"], 101000)

    def test_doi_soat_ca_va_ty_trong_thanh_toan(self):
        orders = [
            {
                "status": "DA_GIAO",
                "total_amount": 100000,
                "payment_method": "CASH",
                "created_at": "2026-12-24T08:15:00",
                "items": [{"name": "Cà Phê Muối", "quantity": 2}],
            },
            {
                "status": "DA_PHA",
                "total_amount": 60000,
                "payment_method": "TRANSFER",
                "created_at": "2026-12-24T14:00:00",
                "items": [{"name": "Hồng Trà Đào Thạch Đào", "quantity": 1}],
            },
            {
                "status": "CHO_PHA",
                "total_amount": 40000,
                "payment_method": "CARD",
                "created_at": "2026-12-24T20:10:00",
                "items": [{"name": "Cà Phê Muối", "quantity": 1}],
            },
        ]
        kq = tong_hop_doanh_thu(orders)
        self.assertEqual(kq["tong_doanh_thu"], 200000)
        self.assertEqual(kq["ty_trong_thanh_toan"]["CASH"], 50.0)
        self.assertEqual(kq["ty_trong_thanh_toan"]["TRANSFER"], 30.0)
        self.assertEqual(kq["ty_trong_thanh_toan"]["CARD"], 20.0)
        self.assertEqual(kq["doi_soat_ca"]["Ca sáng"]["doanh_thu"], 100000)
        self.assertEqual(kq["doi_soat_ca"]["Ca chiều"]["doanh_thu"], 60000)
        self.assertEqual(kq["doi_soat_ca"]["Ca tối"]["doanh_thu"], 40000)
        self.assertEqual(kq["top_mon_ban_chay"][0]["name"], "Cà Phê Muối")
        self.assertEqual(kq["top_mon_ban_chay"][0]["quantity"], 3)


if __name__ == "__main__":
    unittest.main()