import csv


def doc_menu_tu_csv(duong_dan="menu_mau.csv"):
    menu = {}
    with open(duong_dan, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            ma = int(row["product_id"])
            menu[ma] = {
                "name": row["name"].strip(),
                "price": int(row["price"]),
                "available": row["available"].strip().lower() == "true",
                "category": row.get("category", "Khác").strip(),
            }
    return menu


def tinh_tong_tien(items, menu):
    if not isinstance(items, list) or not items:
        raise ValueError("Đơn hàng phải có ít nhất một món")
    tong = 0
    for item in items:
        if not isinstance(item, dict):
            raise ValueError("Dòng món không hợp lệ")
        ma = item.get("product_id")
        so_luong = item.get("quantity")
        if type(ma) is not int or ma <= 0:
            raise ValueError("Mã món phải là số nguyên dương")
        if type(so_luong) is not int or so_luong <= 0:
            raise ValueError("Số lượng không hợp lệ")
        if ma not in menu or not menu[ma].get("available", False):
            raise ValueError("Món không có hoặc hết hàng")
        tong += int(menu[ma]["price"]) * so_luong
    return tong


def tinh_tien_thoi(tong_tien, tien_khach_dua):
    if type(tong_tien) is not int or tong_tien < 0:
        raise ValueError("Tổng tiền không hợp lệ")
    if type(tien_khach_dua) is not int or tien_khach_dua < tong_tien:
        raise ValueError("Tiền khách đưa chưa đủ")
    return tien_khach_dua - tong_tien