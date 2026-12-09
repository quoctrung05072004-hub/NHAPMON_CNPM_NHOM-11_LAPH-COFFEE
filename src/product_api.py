"""Flask Blueprint do Hưng phụ trách: GET /api/products (Sprint 1)."""
from flask import Blueprint, jsonify
from src.product_catalog import get_sample_products, normalize_products


def make_products_blueprint(product_provider=None):
    """Đăng ký blueprint, có thể truyền provider SQL sau khi nhóm tích hợp."""
    provider = product_provider or get_sample_products
    bp = Blueprint("products", __name__, url_prefix="/api")

    @bp.get("/products")
    def get_products():
        try:
            products = normalize_products(provider())
        except (ValueError, TypeError):
            return jsonify({"error": "Dữ liệu menu không hợp lệ"}), 500
        return jsonify({"products": products, "count": len(products)}), 200

    return bp
