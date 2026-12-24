"""Kiểm thử HTTP Sprint 2 với menu mẫu và kho đơn riêng cho từng ca."""
from unittest.mock import Mock

import pytest
from flask import Flask

from src.order_api import make_order_blueprint
from src.order_repositories import InMemoryOrderRepository, SampleProductRepository
from src.order_service import OrderService
from src.product_api import make_products_blueprint
from src.product_catalog import get_sample_products


@pytest.fixture
def orders():
    return InMemoryOrderRepository()


@pytest.fixture
def client(orders):
    products = SampleProductRepository({p["product_id"]: p for p in get_sample_products()})
    app = Flask(__name__)
    app.config["TESTING"] = True
    app.register_blueprint(make_products_blueprint(get_sample_products))
    app.register_blueprint(make_order_blueprint(OrderService(products, orders)))
    return app.test_client()


def order_data(card="B05"):
    return {
        "card_number": card,
        "payment_method": "CASH",
        "items": [
            {"product_id": 1, "quantity": 2, "note": "Ít đường"},
            {"product_id": 32, "quantity": 1, "note": "Không đá"},
        ],
    }


def create_order(client, card="B05"):
    response = client.post("/api/orders", json=order_data(card))
    assert response.status_code == 201
    assert response.is_json
    return response.get_json()


@pytest.fixture
def waiting_order(client):
    return create_order(client)


def queue(client):
    response = client.get("/api/orders")
    assert response.status_code == 200
    assert response.is_json
    rows = response.get_json()["orders"]
    assert isinstance(rows, list)
    return rows


def assert_error(response, code):
    assert response.status_code == code
    assert response.is_json
    message = response.get_json()["error"]
    assert isinstance(message, str) and message.strip()


def change_status(client, order_id, previous, target):
    response = client.patch(f"/api/orders/{order_id}/status", json={"status": target})
    assert response.status_code == 200
    assert response.get_json() == {
        "order_id": order_id, "from_status": previous, "status": target.strip().upper(),
    }


def test_create_and_list_b05_at_menu_prices(client):
    assert queue(client) == []
    menu = client.get("/api/products")
    assert menu.status_code == 200
    prices = {p["product_id"]: p["price"] for p in menu.get_json()["products"]}
    saved = create_order(client, " b05 ")
    assert saved["order_id"] > 0
    assert saved["card_number"] == "B05"
    assert saved["current_location"] is None
    assert saved["status"] == "CHO_PHA"
    assert saved["total_amount"] == 101000
    lines = [
        (i["product_id"], i["name"], i["quantity"], i["unit_price"],
         i["subtotal"], i["note"], i["status"])
        for i in saved["items"]
    ]
    assert lines == [
        (1, "Cà Phê Muối", 2, prices[1], 56000, "Ít đường", "CHO_PHA"),
        (32, "Hồng Trà Đào Thạch Đào", 1, prices[32], 45000, "Không đá", "CHO_PHA"),
    ]
    assert queue(client) == [saved]


def test_repeated_product_keeps_separate_notes_and_ignores_client_price(client):
    data = order_data()
    data["items"] = [
        {"product_id": 1, "quantity": 1, "note": "ít đường", "unit_price": 1},
        {"product_id": 1, "quantity": 1, "note": "không đá"},
        {"product_id": 1, "quantity": 1},
    ]
    assert client.post("/api/orders", json=data).status_code == 201
    [saved] = queue(client)
    assert saved["total_amount"] == 84000
    assert [i["note"] for i in saved["items"]] == ["ít đường", "không đá", ""]


@pytest.mark.parametrize("method", ["CASH", "TRANSFER", "CARD"])
def test_payment_method(client, method):
    response = client.post("/api/orders", json={**order_data(), "payment_method": method})
    assert response.status_code == 201
    assert response.get_json()["payment_method"] == method
    assert response.get_json()["total_amount"] == 101000


@pytest.mark.parametrize("changes", [
    {"card_number": " "}, {"card_number": "A" * 31}, {"items": []},
    {"payment_method": "OTHER"}, {"items": [{"product_id": 1}]},
])
def test_reject_invalid_order(client, changes):
    assert_error(client.post("/api/orders", json={**order_data(), **changes}), 400)
    assert queue(client) == []


@pytest.mark.parametrize("field", ["product_id", "quantity"])
@pytest.mark.parametrize("value", [0, -1, True, 1.5, "1"])
def test_reject_non_positive_or_non_integer_item_fields(client, field, value):
    data = order_data()
    data["items"][1][field] = value
    assert_error(client.post("/api/orders", json=data), 400)
    assert queue(client) == []


@pytest.mark.parametrize("product_id", [21, 38, 999])
def test_reject_entire_order_for_unavailable_or_unknown_product(client, product_id):
    data = order_data()
    data["items"][1]["product_id"] = product_id
    assert_error(client.post("/api/orders", json=data), 400)
    assert queue(client) == []


def test_queue_shows_latest_100_orders_first(client):
    ids = [create_order(client)["order_id"] for _ in range(101)]
    assert len(set(ids)) == 101
    assert [o["order_id"] for o in queue(client)] == list(reversed(ids[-100:]))


def test_barista_updates_all_items_and_only_removes_ready_order(client, orders):
    other = create_order(client, "B07")
    saved = create_order(client)
    order_id = saved["order_id"]
    change_status(client, order_id, "CHO_PHA", " dang_pha ")
    active, untouched = queue(client)
    assert untouched == other
    assert active["order_id"] == order_id
    assert active["status"] == "DANG_PHA"
    assert active["items"] == [{**i, "status": "DANG_PHA"} for i in saved["items"]]
    change_status(client, order_id, "DANG_PHA", "DA_PHA")
    assert queue(client) == [other]
    assert orders.orders[-1]["items"] == [{**i, "status": "DA_PHA"} for i in saved["items"]]


@pytest.mark.parametrize("payload", [{}, {"status": " "}, {"status": "SAI"}, {"status": 1}])
def test_reject_invalid_status_without_mutating_order(client, waiting_order, payload):
    url = f"/api/orders/{waiting_order['order_id']}/status"
    assert_error(client.patch(url, json=payload), 400)
    assert queue(client) == [waiting_order]


def test_missing_order_returns_404(client):
    assert_error(client.patch("/api/orders/999/status", json={"status": "DANG_PHA"}), 404)


def test_cancelled_status_removes_order_from_queue(client, waiting_order):
    change_status(client, waiting_order["order_id"], "CHO_PHA", "DA_HUY")
    assert queue(client) == []


def test_us10_location_follows_card_across_orders(client):
    first = create_order(client)
    other = create_order(client, "B07")
    url = "/api/sessions/b05/location"
    for location in ("A" * 255, "Bàn 3 - Tầng 1"):
        response = client.patch(url, json={"location": f"  {location}  "})
        assert response.status_code == 200
        assert response.get_json() == {"card_number": "B05", "current_location": location}
        assert queue(client) == [other, {**first, "current_location": location}]
    second = create_order(client)
    assert second["order_id"] != first["order_id"]
    assert second["current_location"] == "Bàn 3 - Tầng 1"


@pytest.mark.parametrize("location", ["   ", None, 12, "A" * 256])
def test_us10_invalid_location_preserves_previous_value(client, location):
    saved = create_order(client)
    url = "/api/sessions/B05/location"
    assert client.patch(url, json={"location": "Bàn 3"}).status_code == 200
    assert_error(client.patch(url, json={"location": location}), 400)
    assert queue(client) == [{**saved, "current_location": "Bàn 3"}]


def test_us11_deliver_then_close_only_this_card_and_reuse_it(client, orders):
    order_id = create_order(client)["order_id"]
    other = create_order(client, "B07")
    for card, table in [("B05", "Bàn 3"), ("B07", "Bàn 7")]:
        response = client.patch(f"/api/sessions/{card}/location", json={"location": table})
        assert response.status_code == 200
    change_status(client, order_id, "CHO_PHA", "DANG_PHA")
    change_status(client, order_id, "DANG_PHA", "DA_PHA")
    change_status(client, order_id, "DA_PHA", "DA_GIAO")
    assert [item["status"] for item in orders.orders[0]["items"]] == ["DA_GIAO", "DA_GIAO"]
    response = client.post("/api/sessions/b05/close")
    assert response.status_code == 200
    assert response.get_json() == {"card_number": "B05", "closed": True}
    assert queue(client) == [{**other, "current_location": "Bàn 7"}]
    assert create_order(client)["current_location"] is None


class PrematureDelivery(AssertionError):
    """Chỉ đánh dấu XFAIL khi API thực sự cho giao đơn chưa pha."""


@pytest.mark.xfail(strict=True, raises=PrematureDelivery, reason="US11: còn cho giao đơn chưa pha")
def test_us11_reject_delivery_before_preparation(client, waiting_order):
    url = f"/api/orders/{waiting_order['order_id']}/status"
    response = client.patch(url, json={"status": "DA_GIAO"})
    if response.status_code == 200 and response.get_json()["status"] == "DA_GIAO":
        raise PrematureDelivery("HTTP 200, CHO_PHA → DA_GIAO")
    assert response.status_code in (400, 409, 422)
    assert queue(client) == [waiting_order]


@pytest.mark.parametrize("card", ["%20", "A" * 31])
def test_invalid_card_for_location_and_close(client, card):
    url = f"/api/sessions/{card}"
    assert_error(client.patch(f"{url}/location", json={"location": "Bàn 3"}), 400)
    assert_error(client.post(f"{url}/close"), 400)


@pytest.mark.parametrize("method, path", [
    ("POST", "/api/orders"),
    ("PATCH", "/api/orders/1/status"),
    ("PATCH", "/api/sessions/B05/location"),
])
def test_wrong_media_type_and_malformed_json(client, method, path):
    saved = create_order(client)
    assert_error(client.open(path, method=method, data="{}", content_type="text/plain"), 415)
    assert_error(client.open(path, method=method, data="{", content_type="application/json"), 400)
    assert queue(client) == [saved]


@pytest.mark.parametrize("path", ["/api/orders/1/status", "/api/sessions/B05/location"])
@pytest.mark.xfail(strict=True, raises=AttributeError, reason="TC14: PATCH gọi .get() trên mảng")
def test_patch_rejects_json_array(client, waiting_order, path):
    assert_error(client.patch(path, json=["x"]), 400)
    assert queue(client) == [waiting_order]


@pytest.mark.parametrize("operation, method, path, body", [
    ("update_location", "PATCH", "/api/sessions/B05/location", {"location": "Bàn 3"}),
    ("close_session", "POST", "/api/sessions/B05/close", None),
])
def test_missing_session_response(client, orders, monkeypatch, operation, method, path, body):
    # Kho demo không quản lý phiên mở. Giả lập kết quả không tìm thấy từ kho SQL.
    missing = Mock(return_value=None)
    monkeypatch.setattr(orders, operation, missing)
    assert_error(client.open(path, method=method, json=body), 404)
    missing.assert_called_once()


@pytest.mark.parametrize("operation, method, path, body", [
    ("save", "POST", "/api/orders", order_data()),
    ("list_orders", "GET", "/api/orders", None),
    ("update_status", "PATCH", "/api/orders/1/status", {"status": "DANG_PHA"}),
    ("update_location", "PATCH", "/api/sessions/B05/location", {"location": "Bàn 3"}),
    ("close_session", "POST", "/api/sessions/B05/close", None),
])
def test_repository_failure_returns_safe_json(
    client, orders, monkeypatch, operation, method, path, body
):
    failure = Mock(side_effect=RuntimeError("internal detail"))
    monkeypatch.setattr(orders, operation, failure)
    response = client.open(path, method=method, json=body)
    failure.assert_called_once()
    assert_error(response, 503)
    assert "internal detail" not in response.get_data(as_text=True)
