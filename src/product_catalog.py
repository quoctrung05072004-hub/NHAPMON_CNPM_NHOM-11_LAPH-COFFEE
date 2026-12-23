"""Danh mục món demo Sprint 1 cho API menu của LAPH CAFE.

Các giá và trạng thái là dữ liệu mẫu; chưa lấy từ SQL Server.
ID 1-3 được chọn thống nhất với dữ liệu mẫu trong API tạo đơn của Trung;
phần lớn sản phẩm còn lại tham chiếu menu mẫu của Vũ.
"""
from copy import deepcopy

DEMO_PRODUCTS = [
    {"product_id": 1, "name": "Cà phê sữa", "price": 28000, "available": True, "category": "Cà phê"},
    {"product_id": 2, "name": "Trà đào", "price": 35000, "available": True, "category": "Trà"},
    {"product_id": 3, "name": "Bánh ngọt", "price": 25000, "available": False, "category": "Bánh"},
    {"product_id": 4, "name": "Cà phê đen", "price": 22000, "available": True, "category": "Cà phê"},
    {"product_id": 5, "name": "Bạc xỉu", "price": 30000, "available": True, "category": "Cà phê"},
    {"product_id": 6, "name": "Trà vải", "price": 35000, "available": True, "category": "Trà"},
    {"product_id": 7, "name": "Matcha đá xay", "price": 45000, "available": True, "category": "Đá xay"},
    {"product_id": 8, "name": "Sữa tươi trân châu đường đen", "price": 38000, "available": True, "category": "Sữa"},
    {"product_id": 9, "name": "Trà sen vàng", "price": 40000, "available": False, "category": "Trà"},
    {"product_id": 10, "name": "Bánh croissant", "price": 32000, "available": True, "category": "Bánh"},
]


def get_sample_products():
    """Trả bản sao để code giao diện không vô tình sửa dữ liệu mẫu."""
    return deepcopy(DEMO_PRODUCTS)


def normalize_products(rows):
    """Bảo đảm trường tối thiểu theo hợp đồng GET /api/products.

    Hữu ích khi chuyển từ dữ liệu mẫu sang dữ liệu trả về từ SQL Server.
    """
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
        if isinstance(raw_id, bool) or not isinstance(raw_id, int) or raw_id <= 0:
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
