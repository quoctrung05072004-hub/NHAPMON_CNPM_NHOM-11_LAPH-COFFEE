"""Flask blueprint: Trung phụ trách POST /api/orders; Hưng đăng ký trong Flask app."""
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
        return jsonify(saved), 201
    return bp
