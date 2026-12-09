"""In-memory repositories used only for local demo and unit tests."""
from copy import deepcopy
from datetime import datetime

class SampleProductRepository:
    def __init__(self, products):
        self.products = deepcopy(products)

    def find_by_ids(self, identifiers):
        return {key: deepcopy(self.products[key]) for key in identifiers if key in self.products}

class InMemoryOrderRepository:
    def __init__(self):
        self.orders = []

    def save(self, prepared):
        order = deepcopy(prepared)
        order["order_id"] = len(self.orders) + 1
        order["created_at"] = datetime.now().isoformat(timespec="seconds")
        self.orders.append(order)
        return deepcopy(order)

    def list_orders(self, limit=100):
        rows = [deepcopy(x) for x in self.orders if x["status"] in ("CHO_PHA", "DANG_PHA")]
        return sorted(rows, key=lambda x: (x["created_at"], x["order_id"]), reverse=True)[:limit]
