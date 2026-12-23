"""Kiểm thử Sprint 1 – LAPH11-28."""
from decimal import Decimal
from unittest.mock import Mock

import pytest
from flask import Flask

from hung_app import create_app
from src.product_api import make_products_blueprint
from src.product_catalog import (
    get_sample_products,
    make_sql_products_provider,
    normalize_products,
)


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
    assert data["count"] == len(items) == 38
    assert [p["product_id"] for p in items] == list(range(1, 39))
    assert {p["category"] for p in items} == {
        "Phin Coffee", "Hot Beverages", "Espresso", "Juice", "Cold Brew",
        "Matcha", "Tea / Milk Tea", "Smoothies", "Creative Mix",
    }
    for item in items:
        assert set(item) == {"product_id", "name", "price", "available", "category"}
        assert type(item["product_id"]) is int and item["product_id"] > 0
        assert type(item["price"]) is int and item["price"] >= 0
        assert type(item["available"]) is bool
        assert isinstance(item["name"], str) and item["name"].strip()
        assert isinstance(item["category"], str) and item["category"].strip()


def test_get_products_out_of_stock(client):
    items = client.get("/api/products").get_json()["products"]
    assert {p["product_id"]: p["name"] for p in items if p["available"] is False} == {
        21: "Cold Brew Dứa",
        38: "Cacao Cốt Dừa",
    }


def test_menu_prices_for_b05(client):
    items = client.get("/api/products").get_json()["products"]
    menu = {p["product_id"]: p for p in items}
    assert (menu[1]["name"], menu[1]["price"]) == ("Cà Phê Muối", 28000)
    assert (menu[32]["name"], menu[32]["price"]) == ("Hồng Trà Đào Thạch Đào", 45000)
    assert 2 * menu[1]["price"] + menu[32]["price"] == 101000


def test_sample_products_are_independent():
    items = get_sample_products()
    items[0]["name"] = "Đã sửa"
    assert get_sample_products()[0]["name"] == "Cà Phê Muối"


@pytest.mark.parametrize("changes", [
    {"product_id": True}, {"product_id": 0}, {"product_id": "1"}, {"name": " "},
    {"price": -1}, {"price": False}, {"available": 1}, {"category": []},
], ids=["bool-id", "zero-id", "string-id", "blank-name", "negative-price",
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


def test_sql_provider_adapter_with_fake_connection():
    connect = Mock()
    connection = connect.return_value
    cursor = connection.cursor.return_value
    cursor.fetchall.return_value = [
        (1, "Cà Phê Muối", Decimal("28000"), 1, "Phin Coffee"),
        (21, "Cold Brew Dứa", Decimal("45000"), 0, "Cold Brew"),
    ]
    products = make_sql_products_provider(connect)()
    assert products == [get_sample_products()[0], get_sample_products()[20]]
    assert type(products[0]["price"]) is int
    assert products[0]["available"] is True
    assert products[1]["available"] is False
    sql = " ".join(cursor.execute.call_args.args[0].lower().split())
    assert "from dbo.products" in sql and "join dbo.categories" in sql
    assert "c.category_id = p.category_id" in sql
    assert "order by p.product_id" in sql
    connection.close.assert_called_once_with()


@pytest.mark.parametrize("failure", ["connect", "execute", "fetchall"])
def test_get_products_db_error_returns_503_json(failure):
    connect = Mock()
    connection = connect.return_value
    cursor = connection.cursor.return_value
    failing_call = connect if failure == "connect" else getattr(cursor, failure)
    failing_call.side_effect = RuntimeError("Internal SQL details")
    app = Flask(__name__)
    app.register_blueprint(make_products_blueprint(make_sql_products_provider(connect)))
    response = app.test_client().get("/api/products")
    assert response.status_code == 503
    assert response.is_json
    assert response.get_json() == {"error": "Không đọc được menu từ cơ sở dữ liệu"}
    if failure != "connect":
        connection.close.assert_called_once_with()


def test_sql_invalid_price_is_not_rounded():
    connect = Mock()
    connect.return_value.cursor.return_value.fetchall.return_value = [
        (1, "Cà Phê Muối", Decimal("28000.5"), True, "Phin Coffee")
    ]
    app = Flask(__name__)
    app.register_blueprint(make_products_blueprint(make_sql_products_provider(connect)))
    response = app.test_client().get("/api/products")
    assert response.status_code == 500
    assert response.get_json() == {"error": "Dữ liệu menu không hợp lệ"}
    connect.return_value.close.assert_called_once_with()
