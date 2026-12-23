"""Blueprint GET /api/products của LAPH CAFE."""
from flask import Blueprint, jsonify

from src.product_catalog import get_sample_products, normalize_products


def make_products_blueprint(product_provider=None):
    """Dùng menu mẫu khi ứng dụng không truyền nguồn dữ liệu."""
    provider = get_sample_products if product_provider is None else product_provider
    bp = Blueprint("products", __name__, url_prefix="/api")

    @bp.get("/products")
    def get_products():
        try:
            products = normalize_products(provider())
        except (ValueError, TypeError):
            return jsonify({"error": "Dữ liệu menu không hợp lệ"}), 500
        except Exception:
            return jsonify({"error": "Không đọc được menu từ cơ sở dữ liệu"}), 503
        return jsonify({"products": products, "count": len(products)}), 200

    return bp
