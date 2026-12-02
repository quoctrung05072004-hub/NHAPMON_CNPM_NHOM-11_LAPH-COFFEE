"""Repository mẫu cho unit test, KHÔNG lưu SQL Server."""
from copy import deepcopy
from src.order_service import OrderValidationError

class SampleProductRepository:
    def __init__(self, products):
        self.products = deepcopy(products)

    def find_by_ids(self, identifiers):
        return {key: deepcopy(self.products[key]) for key in identifiers if key in self.products}

class InMemoryOrderRepository:
    def __init__(self):
        self.orders = []

    def save(self, prepared):
        if any(x["card_number"] == prepared["card_number"] and x["status"] != "HOAN_TAT"
               for x in self.orders):
            raise OrderValidationError("Số thẻ đang được sử dụng")
        order = deepcopy(prepared)
        order["order_id"] = len(self.orders) + 1
        self.orders.append(order)
        return deepcopy(order)
