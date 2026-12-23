"""Flask order API: POST creates order, GET provides barista queue."""
from flask import Blueprint, jsonify, request
from src.order_service import OrderValidationError


def make_order_blueprint(order_service):
    bp = Blueprint("orders", __name__, url_prefix="/api")

    @bp.post("/orders")
    def create_order():
        if not request.is_json:
            return jsonify({"error": "Yêu cầu dữ liệu JSON"}), 415
        try:
            saved = order_service.create_order(request.get_json(silent=True))
        except OrderValidationError as exc:
            return jsonify({"error": str(exc)}), 400
        except Exception:
            return jsonify({"error": "Lỗi cơ sở dữ liệu khi tạo đơn hàng"}), 503
        return jsonify(saved), 201

    @bp.get("/orders")
    def list_orders():
        repo = order_service.order_repository
        if not hasattr(repo, "list_orders"):
            return jsonify({"error": "Chưa cấu hình kho dữ liệu đơn hàng"}), 503
        try:
            return jsonify({"orders": repo.list_orders(limit=100)}), 200
        except Exception:
            return jsonify({"error": "Lỗi cơ sở dữ liệu khi đọc danh sách đơn"}), 503

    return bp
