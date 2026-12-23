"""Kiểm thử Sprint 1 – LAPH11-28."""
import pytest
from flask import Flask

from hung_app import create_app
from src.product_api import make_products_blueprint
from src.product_catalog import get_sample_products, normalize_products


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


def test_get_products_contract(client):
    response = client.get("/api/products")
    assert response.status_code == 200
    assert response.is_json
    data = response.get_json()
    items = data["products"]
    assert isinstance(items, list)
    assert data["count"] == len(items) == 10
    assert len({p["product_id"] for p in items}) == len(items)
    for item in items:
        assert type(item["product_id"]) is int and item["product_id"] > 0
        assert type(item["price"]) is int and item["price"] >= 0
        assert type(item["available"]) is bool
        assert isinstance(item["name"], str) and item["name"].strip()
        assert isinstance(item["category"], str) and item["category"].strip()


def test_get_products_out_of_stock(client):
    items = client.get("/api/products").get_json()["products"]
    assert {p["product_id"] for p in items if p["available"] is False} == {3, 9}


def test_sample_products_are_independent():
    items = get_sample_products()
    items[0]["name"] = "Đã sửa"
    assert get_sample_products()[0]["name"] == "Cà phê sữa"


@pytest.mark.parametrize("changes", [
    {"product_id": True}, {"product_id": 0}, {"name": " "},
    {"price": -1}, {"price": False}, {"available": 1}, {"category": []},
], ids=["bool-id", "zero-id", "blank-name", "negative-price",
        "bool-price", "numeric-stock", "invalid-category"])
def test_reject_invalid_product(changes):
    product = get_sample_products()[0]
    with pytest.raises(ValueError):
        normalize_products([{**product, **changes}])


def test_reject_duplicate_product_ids():
    first, second = get_sample_products()[:2]
    with pytest.raises(ValueError, match="Trùng mã"):
        normalize_products([first, {**second, "product_id": first["product_id"]}])


def test_get_products_provider_injection():
    rows = [{"id": 41, "product_name": " Trà sen ", "list_price": 0, "is_available": True}]
    app = Flask(__name__)
    app.register_blueprint(make_products_blueprint(lambda: rows))
    client = app.test_client()
    response = client.get("/api/products")
    assert response.status_code == 200
    assert response.get_json() == {
        "count": 1,
        "products": [{"product_id": 41, "name": "Trà sen", "price": 0,
                      "available": True, "category": "Khác"}],
    }

    rows.clear()
    assert client.get("/api/products").get_json() == {"count": 0, "products": []}


@pytest.mark.parametrize("category, expected", [
    (None, "Khác"), ("  ", "Khác"), (" Trà ", "Trà"),
], ids=["null", "blank", "trim"])
def test_normalize_category(category, expected):
    product = get_sample_products()[0]
    assert normalize_products([{**product, "category": category}])[0]["category"] == expected


def test_empty_callable_provider_does_not_fall_back_to_demo():
    class Catalog(list):
        def __call__(self):
            return list(self)

    app = Flask(__name__)
    app.register_blueprint(make_products_blueprint(Catalog()))
    response = app.test_client().get("/api/products")
    assert response.status_code == 200
    assert response.get_json() == {"count": 0, "products": []}


def test_invalid_provider_data_returns_json_error():
    rows = get_sample_products()
    rows.append(rows[0])
    app = Flask(__name__)
    app.register_blueprint(make_products_blueprint(lambda: rows))
    response = app.test_client().get("/api/products")
    assert response.status_code == 500
    assert response.get_json() == {"error": "Dữ liệu menu không hợp lệ"}
