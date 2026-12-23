"""Nghiệp vụ tạo đơn LAPH CAFE; không phụ thuộc Flask hay SQL Server."""
from decimal import Decimal, InvalidOperation

ALLOWED_STATUSES = ("CHO_PHA", "DANG_PHA", "DA_PHA", "DA_GIAO", "DA_HUY")
ALLOWED_PAYMENT_METHODS = ("CASH", "TRANSFER", "CARD")


class OrderValidationError(ValueError):
    """Dữ liệu tạo đơn hoặc cập nhật trạng thái không hợp lệ."""


def _money(raw):
    if isinstance(raw, bool):
        raise OrderValidationError("Đơn giá không hợp lệ")
    try:
        value = Decimal(str(raw))
    except (InvalidOperation, TypeError, ValueError):
        raise OrderValidationError("Đơn giá không hợp lệ") from None
    if not value.is_finite() or value < 0 or value != value.to_integral_value():
        raise OrderValidationError("Đơn giá phải là số nguyên VND không âm")
    return int(value)


def normalize_card_number(card):
    if not isinstance(card, str) or not card.strip() or len(card.strip()) > 30:
        raise OrderValidationError("Số thẻ không hợp lệ")
    return card.strip().upper()


def normalize_status(status):
    if not isinstance(status, str):
        raise OrderValidationError("Trạng thái không hợp lệ")
    cleaned = status.strip().upper()
    if cleaned not in ALLOWED_STATUSES:
        raise OrderValidationError("Trạng thái phải thuộc CHO_PHA, DANG_PHA, DA_PHA, DA_GIAO, DA_HUY")
    return cleaned


def normalize_payment_method(method):
    if method is None or (isinstance(method, str) and not method.strip()):
        return "CASH"
    if not isinstance(method, str):
        raise OrderValidationError("Phương thức thanh toán không hợp lệ")
    cleaned = method.strip().upper()
    if cleaned not in ALLOWED_PAYMENT_METHODS:
        raise OrderValidationError("Phương thức thanh toán phải là CASH, TRANSFER hoặc CARD")
    return cleaned


def prepare_order(payload, products):
    """Tính đơn giá theo danh mục đáng tin cậy, không tin giá gửi từ trình duyệt."""
    if not isinstance(payload, dict):
        raise OrderValidationError("Dữ liệu đơn phải là đối tượng JSON")
    card_number = normalize_card_number(payload.get("card_number"))
    payment_method = normalize_payment_method(payload.get("payment_method"))
    items = payload.get("items")
    if not isinstance(items, list) or not items:
        raise OrderValidationError("Đơn hàng phải có ít nhất một món")
    if len(items) > 100:
        raise OrderValidationError("Đơn hàng có quá nhiều dòng món")
    if not isinstance(products, dict):
        raise OrderValidationError("Danh mục sản phẩm không hợp lệ")
    output, total = [], 0
    for position, row in enumerate(items, start=1):
        if not isinstance(row, dict):
            raise OrderValidationError(f"Dòng món {position} không hợp lệ")
        item_id = row.get("product_id")
        if type(item_id) is not int or item_id <= 0:
            raise OrderValidationError(f"Mã món tại dòng {position} phải là số nguyên dương")
        product = products.get(item_id)
        if not isinstance(product, dict):
            raise OrderValidationError(f"Không tìm thấy món ở dòng {position}")
        if not product.get("available", False):
            raise OrderValidationError(f"Món tại dòng {position} đã hết hàng")
        quantity = row.get("quantity")
        if type(quantity) is not int or quantity <= 0 or quantity > 1000:
            raise OrderValidationError(f"Số lượng dòng {position} phải là số nguyên dương")
        note = row.get("note", "")
        if not isinstance(note, str) or len(note) > 500:
            raise OrderValidationError(f"Ghi chú dòng {position} không hợp lệ")
        product_name = product.get("name")
        if not isinstance(product_name, str) or not product_name.strip():
            raise OrderValidationError(f"Tên món tại dòng {position} không hợp lệ")
        price = _money(product.get("price"))
        subtotal = price * quantity
        total += subtotal
        output.append({
            "product_id": item_id,
            "name": product_name.strip(),
            "quantity": quantity,
            "unit_price": price,
            "note": note.strip(),
            "subtotal": subtotal,
            "status": "CHO_PHA",
        })
    return {
        "card_number": card_number,
        "payment_method": payment_method,
        "items": output,
        "total_amount": total,
        "status": "CHO_PHA",
    }


class OrderService:
    def __init__(self, product_repository, order_repository):
        self.product_repository = product_repository
        self.order_repository = order_repository

    def create_order(self, payload):
        identifiers = (
            [x.get("product_id") for x in payload.get("items", []) if isinstance(x, dict)]
            if isinstance(payload, dict) and isinstance(payload.get("items"), list)
            else []
        )
        products = self.product_repository.find_by_ids(identifiers)
        prepared = prepare_order(payload, products)
        return self.order_repository.save(prepared)
