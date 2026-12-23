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
        self.locations = {}

    def save(self, prepared):
        order = deepcopy(prepared)
        order["order_id"] = len(self.orders) + 1
        order["created_at"] = datetime.now().isoformat(timespec="seconds")
        order["current_location"] = self.locations.get(order["card_number"])
        self.orders.append(order)
        return deepcopy(order)

    def list_orders(self, limit=100):
        rows = []
        for x in self.orders:
            if x["status"] in ("CHO_PHA", "DANG_PHA"):
                row = deepcopy(x)
                row["current_location"] = self.locations.get(row["card_number"])
                rows.append(row)
        return sorted(rows, key=lambda x: (x["created_at"], x["order_id"]), reverse=True)[:limit]

    def update_status(self, order_id, new_status):
        for order in self.orders:
            if order["order_id"] == order_id:
                old = order["status"]
                order["status"] = new_status
                for item in order["items"]:
                    item["status"] = new_status
                return {"order_id": order_id, "from_status": old, "status": new_status}
        return None

    def update_location(self, card_number, location_text):
        self.locations[card_number] = location_text
        return {"card_number": card_number, "current_location": location_text}

    def close_session(self, card_number):
        self.locations.pop(card_number, None)
        return {"card_number": card_number, "closed": True}
