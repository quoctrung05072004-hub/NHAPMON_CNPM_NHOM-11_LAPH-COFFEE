"""Kiểm thử Sprint 1 – LAPH11-28."""
import pytest
from flask import Flask

from hung_app import create_app
from src.product_api import make_products_blueprint
from src.product_catalog import get_sample_products, normalize_products


def test_catalog_has_ten_products():
    assert len(get_sample_products()) == 10


def test_catalog_has_unique_ids_and_valid_price():
    products = normalize_products(get_sample_products())
    assert len({p["product_id"] for p in products}) == len(products)
    assert all(p["price"] >= 0 for p in products)


def test_out_of_stock_in_sample():
    products = get_sample_products()
    assert any(p["available"] is False for p in products)


def test_reject_negative_product_price():
    with pytest.raises(ValueError):
        normalize_products([{"product_id": 1, "name": "X", "price": -1, "available": True}])


def test_reject_duplicate_product_ids():
    with pytest.raises(ValueError):
        normalize_products([{"product_id": 1, "name": "X", "price": 1, "available": True},
                            {"product_id": 1, "name": "Y", "price": 2, "available": True}])


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


def test_get_products_http_200(client):
    response = client.get("/api/products")
    assert response.status_code == 200


def test_get_products_has_required_fields(client):
    response = client.get("/api/products")
    data = response.get_json()
    assert data["count"] == 10
    assert len(data["products"]) == 10
    required_fields = {"product_id", "name", "price", "available", "category"}
    assert all(required_fields <= product.keys() for product in data["products"])


def test_get_products_out_of_stock(client):
    items = client.get("/api/products").get_json()["products"]
    assert next(p for p in items if p["product_id"] == 3)["available"] is False


def test_get_products_provider_injection():
    app = Flask(__name__)
    app.register_blueprint(make_products_blueprint(lambda: [
        {"product_id": 41, "name": "Trà sen", "price": 41000, "available": True}
    ]))
    response = app.test_client().get("/api/products")
    assert response.status_code == 200
    assert response.get_json()["products"][0]["product_id"] == 41
