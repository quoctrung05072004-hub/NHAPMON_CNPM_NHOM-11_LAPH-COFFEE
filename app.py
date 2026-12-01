
from flask import Flask
from src.order_api import make_order_blueprint
from src.order_service import OrderService
from src.order_repositories import (
    SampleProductRepository,
    InMemoryOrderRepository
)

app = Flask(__name__)

products = {
    1: {"name": "Cà phê sữa", "price": 28000, "available": True},
    2: {"name": "Trà đào", "price": 35000, "available": True},
    3: {"name": "Bánh", "price": 25000, "available": False}
}

service = OrderService(
    SampleProductRepository(products),
    InMemoryOrderRepository()
)

app.register_blueprint(make_order_blueprint(service))

@app.get("/")
def home():
    return "LAPH CAFE API dang hoat dong!"

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
