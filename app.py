"""LAPH CAFE order API: use SQL when LAPH_DB_SERVER is provided."""
import os
from flask import Flask, jsonify
from src.order_api import make_order_blueprint
from src.order_service import OrderService
from src.order_repositories import SampleProductRepository, InMemoryOrderRepository

app = Flask(__name__)

if os.getenv("LAPH_DB_SERVER", "").strip():
    from src.sql_repositories import make_sql_connection_factory, SqlProductRepository, SqlOrderRepository
    connect = make_sql_connection_factory()
    products = SqlProductRepository(connect)
    orders = SqlOrderRepository(connect)
    app.config["LAPH_STORAGE_MODE"] = "sqlserver"
else:
    products = SampleProductRepository({
        1: {"name": "Cà phê sữa", "price": 28000, "available": True},
        2: {"name": "Trà đào", "price": 35000, "available": True},
        3: {"name": "Bánh", "price": 25000, "available": False},
    })
    orders = InMemoryOrderRepository()
    app.config["LAPH_STORAGE_MODE"] = "demo"

service = OrderService(products, orders)
app.register_blueprint(make_order_blueprint(service))

@app.get("/")
def home():
    return jsonify({"service": "LAPH CAFE API", "storage": app.config["LAPH_STORAGE_MODE"]})

if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "0") == "1", host="127.0.0.1", port=5000)
