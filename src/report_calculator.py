from datetime import datetime


def xac_dinh_ca(hour):
    if type(hour) is not int or hour < 0 or hour > 23:
        raise ValueError("Giờ phải là số nguyên từ 0 đến 23")
    if 6 <= hour < 12:
        return "Ca sáng"
    if 12 <= hour < 18:
        return "Ca chiều"
    if 18 <= hour < 24:
        return "Ca tối"
    return "Ngoài ca"


def tinh_loi_nhuan_uoc_tinh(doanh_thu, ty_le_gia_von):
    if isinstance(doanh_thu, bool) or not isinstance(doanh_thu, (int, float)) or doanh_thu < 0:
        raise ValueError("Doanh thu phải >= 0")
    if isinstance(ty_le_gia_von, bool) or not isinstance(ty_le_gia_von, (int, float)):
        raise ValueError("Tỷ lệ giá vốn phải là số")
    if ty_le_gia_von < 0 or ty_le_gia_von > 100:
        raise ValueError("Tỷ lệ giá vốn phải nằm trong khoảng 0 đến 100")
    return round(doanh_thu - (doanh_thu * ty_le_gia_von / 100), 2)


def _lay_gio_tu_don(order):
    if "hour" in order and type(order["hour"]) is int:
        return order["hour"]
    created_at = order.get("created_at", "")
    if isinstance(created_at, str) and created_at:
        try:
            dt = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
            return dt.hour
        except ValueError:
            pass
    return None


def tong_hop_doanh_thu(orders):
    hop_le = [o for o in orders if isinstance(o, dict) and o.get("status") != "DA_HUY"]
    so_don = len(hop_le)
    tong_doanh_thu = sum(int(o.get("total_amount", 0)) for o in hop_le)
    trung_binh_don = round(tong_doanh_thu / so_don, 2) if so_don > 0 else 0

    thanh_toan = {"CASH": 0, "TRANSFER": 0, "CARD": 0}
    mon_ban_chay = {}
    theo_ca = {
        "Ca sáng": {"so_don": 0, "doanh_thu": 0},
        "Ca chiều": {"so_don": 0, "doanh_thu": 0},
        "Ca tối": {"so_don": 0, "doanh_thu": 0},
        "Ngoài ca": {"so_don": 0, "doanh_thu": 0},
    }

    for order in hop_le:
        amount = int(order.get("total_amount", 0))
        method = order.get("payment_method", "CASH")
        if method in thanh_toan:
            thanh_toan[method] += amount

        hour = _lay_gio_tu_don(order)
        if hour is not None:
            ca = xac_dinh_ca(hour)
            theo_ca[ca]["so_don"] += 1
            theo_ca[ca]["doanh_thu"] += amount

        for item in order.get("items", []):
            name = item.get("name", f"ID {item.get('product_id')}")
            qty = int(item.get("quantity", 0))
            mon_ban_chay[name] = mon_ban_chay.get(name, 0) + qty

    ty_trong_thanh_toan = {
        k: round((v / tong_doanh_thu) * 100, 2) if tong_doanh_thu > 0 else 0
        for k, v in thanh_toan.items()
    }

    top_mon = sorted(
        [{"name": name, "quantity": qty} for name, qty in mon_ban_chay.items()],
        key=lambda x: x["quantity"],
        reverse=True,
    )

    return {
        "so_don": so_don,
        "tong_doanh_thu": tong_doanh_thu,
        "gia_tri_trung_binh_don": trung_binh_don,
        "doanh_thu_thanh_toan": thanh_toan,
        "ty_trong_thanh_toan": ty_trong_thanh_toan,
        "top_mon_ban_chay": top_mon,
        "doi_soat_ca": theo_ca,
    }