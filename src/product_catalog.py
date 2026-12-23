"""Nguồn dữ liệu mẫu và SQL Server cho menu LAPH CAFE."""
from contextlib import closing
from copy import deepcopy
from decimal import Decimal

DEMO_PRODUCTS = [
    {"product_id": 1, "name": "Cà Phê Muối", "price": 28000, "available": True, "category": "Phin Coffee"},
    {"product_id": 2, "name": "Phin Đen/Sữa", "price": 25000, "available": True, "category": "Phin Coffee"},
    {"product_id": 3, "name": "Cà Phê Dừa", "price": 39000, "available": True, "category": "Phin Coffee"},
    {"product_id": 4, "name": "Latte Quế S'more", "price": 55000, "available": True, "category": "Hot Beverages"},
    {"product_id": 5, "name": "Sô-cô-la Kem Muối", "price": 45000, "available": True, "category": "Hot Beverages"},
    {"product_id": 6, "name": "Trà Gừng Cam Quế Mật Ong", "price": 35000, "available": True, "category": "Hot Beverages"},
    {"product_id": 7, "name": "Espresso Đen/Sữa", "price": 20000, "available": True, "category": "Espresso"},
    {"product_id": 8, "name": "Cà Phê Đen/Sữa SG", "price": 28000, "available": True, "category": "Espresso"},
    {"product_id": 9, "name": "Americano", "price": 28000, "available": True, "category": "Espresso"},
    {"product_id": 10, "name": "Bạc Xỉu", "price": 35000, "available": True, "category": "Espresso"},
    {"product_id": 11, "name": "Latte/Cappuccino", "price": 39000, "available": True, "category": "Espresso"},
    {"product_id": 12, "name": "Cà Phê Kem Trứng", "price": 39000, "available": True, "category": "Espresso"},
    {"product_id": 13, "name": "Latte Kem Cheese", "price": 45000, "available": True, "category": "Espresso"},
    {"product_id": 14, "name": "Cà Phê Trứng Croissant", "price": 45000, "available": True, "category": "Espresso"},
    {"product_id": 15, "name": "Tắc Muối Thạch Chanh Aiyu", "price": 35000, "available": True, "category": "Juice"},
    {"product_id": 16, "name": "Ổi Hồng Muối Ô Mai", "price": 35000, "available": True, "category": "Juice"},
    {"product_id": 17, "name": "Cam", "price": 35000, "available": True, "category": "Juice"},
    {"product_id": 18, "name": "Dừa Vải", "price": 35000, "available": True, "category": "Juice"},
    {"product_id": 19, "name": "Chanh Xí Muội", "price": 30000, "available": True, "category": "Juice"},
    {"product_id": 20, "name": "Cold Brew Mãng Cầu", "price": 45000, "available": True, "category": "Cold Brew"},
    {"product_id": 21, "name": "Cold Brew Dứa", "price": 45000, "available": False, "category": "Cold Brew"},
    {"product_id": 22, "name": "Cold Brew Bưởi", "price": 39000, "available": True, "category": "Cold Brew"},
    {"product_id": 23, "name": "Cold Brew Cam Vàng", "price": 39000, "available": True, "category": "Cold Brew"},
    {"product_id": 24, "name": "Haru Matcha Latte", "price": 55000, "available": True, "category": "Matcha"},
    {"product_id": 25, "name": "Aki Matcha Latte", "price": 45000, "available": True, "category": "Matcha"},
    {"product_id": 26, "name": "Matcha Dừa", "price": 45000, "available": True, "category": "Matcha"},
    {"product_id": 27, "name": "Matcha Dâu Tây", "price": 45000, "available": True, "category": "Matcha"},
    {"product_id": 28, "name": "Matcha Xoài", "price": 45000, "available": True, "category": "Matcha"},
    {"product_id": 29, "name": "Trà Me Dứa Hạt Đác", "price": 45000, "available": True, "category": "Tea / Milk Tea"},
    {"product_id": 30, "name": "Trà Mãng Cầu Pha Lê", "price": 45000, "available": True, "category": "Tea / Milk Tea"},
    {"product_id": 31, "name": "Lục Trà Lài Vải Hoa Hồng", "price": 45000, "available": True, "category": "Tea / Milk Tea"},
    {"product_id": 32, "name": "Hồng Trà Đào Thạch Đào", "price": 45000, "available": True, "category": "Tea / Milk Tea"},
    {"product_id": 33, "name": "Trà Sữa Bơ Gạo Rang", "price": 39000, "available": True, "category": "Tea / Milk Tea"},
    {"product_id": 34, "name": "Lục Trà Sữa Hồng Đào", "price": 39000, "available": True, "category": "Tea / Milk Tea"},
    {"product_id": 35, "name": "Xoài", "price": 45000, "available": True, "category": "Smoothies"},
    {"product_id": 36, "name": "Dâu tây", "price": 45000, "available": True, "category": "Smoothies"},
    {"product_id": 37, "name": "Bơ Già Dừa Non", "price": 45000, "available": True, "category": "Creative Mix"},
    {"product_id": 38, "name": "Cacao Cốt Dừa", "price": 39000, "available": False, "category": "Creative Mix"},
]


def get_sample_products():
    """Trả bản sao để code giao diện không vô tình sửa dữ liệu mẫu."""
    return deepcopy(DEMO_PRODUCTS)


def make_sql_products_provider(connect):
    """Dùng hàm mở kết nối của ứng dụng chung. Mỗi lần đọc dùng một kết nối."""

    def load_from_sql():
        with closing(connect()) as connection:
            cursor = connection.cursor()
            cursor.execute("""
                SELECT p.product_id, p.product_name, p.list_price,
                       p.is_available, c.category_name
                FROM dbo.products AS p
                JOIN dbo.categories AS c ON c.category_id = p.category_id
                ORDER BY p.product_id
            """)
            rows = cursor.fetchall()

        products = []
        for product_id, name, price, available, category in rows:
            # SQL Server dùng DECIMAL(18,0) và BIT. Không làm tròn giá sai.
            if isinstance(price, Decimal):
                if not price.is_finite() or price != price.to_integral_value():
                    raise ValueError("Giá phải là số nguyên đồng")
                price = int(price)
            if type(available) is int and available in (0, 1):
                available = bool(available)
            products.append({
                "product_id": product_id,
                "name": name,
                "price": price,
                "available": available,
                "category": category,
            })
        return products

    return load_from_sql


def normalize_products(rows):
    """Kiểm tra và chuẩn hóa năm trường dùng chung cho menu mẫu và SQL."""
    if not isinstance(rows, list):
        raise ValueError("Danh mục món phải là danh sách")
    output = []
    for index, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            raise ValueError(f"Món thứ {index} không hợp lệ")
        raw_id = row.get("product_id", row.get("id"))
        raw_name = row.get("name", row.get("product_name"))
        raw_price = row.get("price", row.get("list_price"))
        raw_available = row.get("available", row.get("is_available"))
        category = row.get("category")
        if type(raw_id) is not int or raw_id <= 0:
            raise ValueError(f"Mã món thứ {index} không hợp lệ")
        if not isinstance(raw_name, str) or not raw_name.strip():
            raise ValueError(f"Tên món thứ {index} không hợp lệ")
        if isinstance(raw_price, bool) or not isinstance(raw_price, int) or raw_price < 0:
            raise ValueError(f"Giá món thứ {index} không hợp lệ")
        if not isinstance(raw_available, bool):
            raise ValueError(f"Trạng thái món thứ {index} không hợp lệ")
        if category is not None and not isinstance(category, str):
            raise ValueError(f"Danh mục món thứ {index} không hợp lệ")
        output.append({
            "product_id": raw_id,
            "name": raw_name.strip(),
            "price": raw_price,
            "available": raw_available,
            "category": (category or "").strip() or "Khác",
        })
    if len({p["product_id"] for p in output}) != len(output):
        raise ValueError("Trùng mã sản phẩm")
    return output
