"""Flask order API: orders, status transitions, card location, and session close."""
from flask import Blueprint, jsonify, request
from src.order_service import OrderValidationError, normalize_card_number, normalize_status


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

    @bp.patch("/orders/<int:order_id>/status")
    def update_order_status(order_id):
        if not request.is_json:
            return jsonify({"error": "Yêu cầu dữ liệu JSON"}), 415
        payload = request.get_json(silent=True) or {}
        try:
            new_status = normalize_status(payload.get("status"))
        except OrderValidationError as exc:
            return jsonify({"error": str(exc)}), 400
        repo = order_service.order_repository
        if not hasattr(repo, "update_status"):
            return jsonify({"error": "Chưa hỗ trợ cập nhật trạng thái đơn"}), 503
        try:
            result = repo.update_status(order_id, new_status)
        except Exception:
            return jsonify({"error": "Lỗi cơ sở dữ liệu khi cập nhật trạng thái"}), 503
        if not result:
            return jsonify({"error": "Không tìm thấy đơn hàng"}), 404
        return jsonify(result), 200

    @bp.patch("/sessions/<card_number>/location")
    def update_session_location(card_number):
        if not request.is_json:
            return jsonify({"error": "Yêu cầu dữ liệu JSON"}), 415
        payload = request.get_json(silent=True) or {}
        location = payload.get("location")
        if not isinstance(location, str) or not location.strip() or len(location.strip()) > 255:
            return jsonify({"error": "Vị trí bàn không hợp lệ"}), 400
        try:
            card = normalize_card_number(card_number)
        except OrderValidationError as exc:
            return jsonify({"error": str(exc)}), 400
        repo = order_service.order_repository
        if not hasattr(repo, "update_location"):
            return jsonify({"error": "Chưa hỗ trợ cập nhật vị trí thẻ"}), 503
        try:
            result = repo.update_location(card, location.strip())
        except Exception:
            return jsonify({"error": "Lỗi cơ sở dữ liệu khi cập nhật vị trí"}), 503
        if not result:
            return jsonify({"error": "Không tìm thấy phiên thẻ đang mở"}), 404
        return jsonify(result), 200

    @bp.post("/sessions/<card_number>/close")
    def close_card_session(card_number):
        try:
            card = normalize_card_number(card_number)
        except OrderValidationError as exc:
            return jsonify({"error": str(exc)}), 400
        repo = order_service.order_repository
        if not hasattr(repo, "close_session"):
            return jsonify({"error": "Chưa hỗ trợ đóng phiên thẻ"}), 503
        try:
            result = repo.close_session(card)
        except Exception:
            return jsonify({"error": "Lỗi cơ sở dữ liệu khi đóng phiên thẻ"}), 503
        if not result:
            return jsonify({"error": "Không tìm thấy phiên thẻ đang mở"}), 404
        return jsonify(result), 200

    return bp
