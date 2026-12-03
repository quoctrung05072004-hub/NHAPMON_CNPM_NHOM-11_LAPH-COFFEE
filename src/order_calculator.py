import csv


def doc_menu_tu_csv(duong_dan="menu_mau.csv"):
    menu = {}
    with open(duong_dan, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            ma = int(row["product_id"])
            menu[ma] = {
                "name": row["name"],
                "price": int(row["price"]),
                "available": row["available"].strip().lower() == "true",
            }
    return menu


def tinh_tong_tien(items, menu):
    tong = 0
    for item in items:
        ma = item["product_id"]
        so_luong = item["quantity"]
        if (
            not isinstance(so_luong, int)
            or isinstance(so_luong, bool)
            or so_luong <= 0
        ):
            raise ValueError("Số lượng không hợp lệ")
        if ma not in menu or not menu[ma]["available"]:
            raise ValueError("Món không có hoặc hết hàng")
        tong += menu[ma]["price"] * so_luong
    return tong