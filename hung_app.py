"""Ứng dụng Flask chạy độc lập để Hưng thử API menu.

Không dùng tên app.py để tránh ghi đè file app.py tạo đơn của Trung.
Khi tích hợp, thêm app.register_blueprint(make_products_blueprint())
vào app.py chung của nhóm.
"""
from flask import Flask, jsonify
from src.product_api import make_products_blueprint


def create_app():
    app = Flask(__name__)
    app.register_blueprint(make_products_blueprint())

    @app.get("/")
    def home():
        return jsonify({"service": "LAPH CAFE", "module": "product-menu", "mode": "sample"})

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5001, debug=False)
