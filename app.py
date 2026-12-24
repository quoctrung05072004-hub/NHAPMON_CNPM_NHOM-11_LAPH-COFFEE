"""LAPH CAFE unified server: APIs + Cashier UI + Barista UI."""
import os
from pathlib import Path
from flask import Flask, jsonify, redirect, render_template_string, send_from_directory
from src.order_api import make_order_blueprint
from src.order_service import OrderService
from src.order_repositories import SampleProductRepository, InMemoryOrderRepository
from src.product_api import make_products_blueprint
from src.product_catalog import get_sample_products, make_sql_products_provider

BASE_DIR = Path(__file__).resolve().parent
CASHIER_DIR = BASE_DIR / "src" / "ui" / "cashier"
BARISTA_DIR = BASE_DIR / "giao dien"
SERVICE_DIR = BASE_DIR / "src" / "ui" / "service"
REPORTS_DIR = BASE_DIR / "src" / "ui" / "reports"
ADMIN_DIR = BASE_DIR / "src" / "ui" / "admin"
LOGIN_DIR = BASE_DIR / "src" / "ui" / "login"

app = Flask(__name__)

db_server = os.getenv("LAPH_DB_SERVER", "").strip()
require_sql = os.getenv("LAPH_REQUIRE_SQL", "0").strip() == "1"

if require_sql and not db_server:
    raise RuntimeError("LAPH_REQUIRE_SQL=1 nhung chua cau hinh LAPH_DB_SERVER")

connect = None
if db_server:
    from src.sql_repositories import make_sql_connection_factory, SqlProductRepository, SqlOrderRepository
    from src.extra_api import make_extra_blueprint
    connect = make_sql_connection_factory()
    products = SqlProductRepository(connect)
    orders = SqlOrderRepository(connect)
    product_provider = make_sql_products_provider(connect)
    app.config["LAPH_STORAGE_MODE"] = "sqlserver"
else:
    demo_list = get_sample_products()
    products = SampleProductRepository({
        item["product_id"]: {
            "name": item["name"],
            "price": item["price"],
            "available": item["available"],
        }
        for item in demo_list
    })
    orders = InMemoryOrderRepository()
    product_provider = lambda: [dict(item) for item in demo_list]
    app.config["LAPH_STORAGE_MODE"] = "demo"

service = OrderService(products, orders)
app.register_blueprint(make_order_blueprint(service))
app.register_blueprint(make_products_blueprint(product_provider))
if connect is not None:
    app.register_blueprint(make_extra_blueprint(connect))
else:
    @app.get("/api/service/orders")
    def demo_service_orders():
        active = []
        for o in orders.orders:
            if o.get("status") in ("CHO_PHA", "DANG_PHA", "DA_PHA"):
                row = dict(o)
                row["current_location"] = orders.locations.get(row.get("card_number"), "")
                row["session_closed"] = False
                active.append(row)
        active.sort(key=lambda r: (0 if r.get("status")=="DA_PHA" else 1 if r.get("status")=="DANG_PHA" else 2, r.get("order_id", 0)))
        return jsonify({"orders": active}), 200

    @app.get("/api/reports/summary")
    def demo_reports_summary():
        all_o = [dict(o, current_location=orders.locations.get(o.get("card_number"), "")) for o in reversed(orders.orders)]
        valid = [o for o in all_o if o.get("status") != "DA_HUY"]
        cancelled = [o for o in all_o if o.get("status") == "DA_HUY"]
        rev = sum(int(o.get("total_amount", 0)) for o in valid)
        bm = {"CASH": {"count": 0, "amount": 0}, "TRANSFER": {"count": 0, "amount": 0}, "CARD": {"count": 0, "amount": 0}}
        top = {}
        for o in valid:
            m = str(o.get("payment_method", "CASH")).upper()
            bm.setdefault(m, {"count": 0, "amount": 0})
            bm[m]["count"] += 1
            bm[m]["amount"] += int(o.get("total_amount", 0))
            for it in o.get("items", []):
                nm = it.get("name", "?")
                q = int(it.get("quantity", 0))
                pr = int(it.get("unit_price", 0)) * q
                cur = top.setdefault(nm, {"name": nm, "quantity": 0, "revenue": 0})
                cur["quantity"] += q
                cur["revenue"] += pr
        top_list = sorted(top.values(), key=lambda i: (-i["quantity"], -i["revenue"]))[:10]
        return jsonify({
            "date": "DEMO",
            "order_count": len(valid),
            "cancelled_count": len(cancelled),
            "total_revenue": rev,
            "avg_order_value": (rev // len(valid)) if valid else 0,
            "by_method": bm,
            "top_products": top_list,
            "transactions": all_o,
        }), 200

    @app.patch("/api/products/<int:product_id>")
    def demo_update_product(product_id):
        from flask import request
        d = request.get_json(silent=True) or {}
        for it in demo_list:
            if it["product_id"] == product_id:
                if "price" in d and type(d["price"]) is int and d["price"] >= 0:
                    it["price"] = d["price"]
                if "available" in d and isinstance(d["available"], bool):
                    it["available"] = d["available"]
                products.products[product_id] = {
                    "name": it["name"],
                    "price": it["price"],
                    "available": it["available"],
                }
                return jsonify(it), 200
        return jsonify({"error": "Product not found"}), 404

    @app.post("/api/products")
    def demo_create_product():
        from flask import request
        d = request.get_json(silent=True) or {}
        name = str(d.get("name") or "").strip()
        cat = str(d.get("category") or "").strip()
        price = d.get("price")
        if not name or not cat or type(price) is not int or price <= 0:
            return jsonify({"error": "Du lieu mon khong hop le"}), 400
        new_id = max((it["product_id"] for it in demo_list), default=0) + 1
        item = {"product_id": new_id, "name": name, "category": cat, "price": price, "available": bool(d.get("available", True))}
        demo_list.append(item)
        products.products[new_id] = {
            "name": item["name"],
            "price": item["price"],
            "available": item["available"],
        }
        return jsonify(item), 201

    @app.post("/api/orders/<int:order_id>/cancel")
    def demo_cancel_order(order_id):
        try:
            o = orders.update_status(order_id, "DA_HUY")
            return jsonify({"order_id": order_id, "status": "DA_HUY", "order": o}), 200
        except Exception as exc:
            return jsonify({"error": str(exc)}), 400


@app.get("/")
def home():
    mode = app.config["LAPH_STORAGE_MODE"]
    return render_template_string(
        """<!doctype html>
<html lang="vi">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>LAPH CAFE — Hệ thống quản lý gọi món</title>
  <style>
    *{box-sizing:border-box}body{font-family:system-ui,-apple-system,sans-serif;background:#f7f3ee;color:#2c1e16;margin:0;padding:24px 16px;text-align:center}
    .card{max-width:520px;margin:0 auto;background:#fff;border-radius:16px;padding:36px 28px;box-shadow:0 8px 28px rgba(0,0,0,.08)}
    h1{margin:0 0 8px;font-size:28px;letter-spacing:.5px}
    .badge{display:inline-block;padding:4px 12px;border-radius:999px;font-size:13px;font-weight:600;background:#e9f5ee;color:#1b6b3a;margin-bottom:24px}
    .btn{display:block;padding:14px 20px;margin:12px 0;border-radius:10px;text-decoration:none;font-weight:600;font-size:16px}
    .primary{background:#5c3a21;color:#fff}
    .secondary{background:#efe6db;color:#3d2817}
    .links{margin-top:20px;font-size:13px;color:#6e5a4c}
    .links a{color:#5c3a21;margin:0 8px}
  </style>
</head>
<body>
  <div class="card">
    <h1>LAPH CAFE</h1>
    <div class="badge">Chế độ dữ liệu: {{ mode }}</div>
    <a class="btn primary" href="/cashier/">Mở màn hình Thu ngân</a>
    <a class="btn secondary" href="/barista/">Mở màn hình Pha chế</a>
    <a class="btn secondary" href="/service/">Mở màn hình Phục vụ (giao nước &amp; vị trí)</a>
    <a class="btn secondary" href="/reports/">Báo cáo Doanh thu &amp; Đối soát ca</a>
    <a class="btn secondary" href="/admin/">Quản lý Menu &amp; Thêm món</a>
    <a class="btn secondary" href="/login/">Đăng nhập demo (US01)</a>
    <div class="links">
      <a href="/api/products">API Menu</a> ·
      <a href="/api/orders">API Đơn hàng</a> ·
      <a href="/api/health">Health</a>
    </div>
  </div>
</body>
</html>""",
        mode=mode,
    )


@app.get("/api/health")
def health():
    return jsonify({"service": "LAPH CAFE API", "storage": app.config["LAPH_STORAGE_MODE"]})


@app.get("/cashier")
def cashier_redirect():
    return redirect("/cashier/")


@app.get("/cashier/")
def cashier_index():
    return send_from_directory(CASHIER_DIR, "index.html")


@app.get("/cashier/<path:filename>")
def cashier_assets(filename):
    return send_from_directory(CASHIER_DIR, filename)


@app.get("/barista")
def barista_redirect():
    return redirect("/barista/")


@app.get("/barista/")
def barista_index():
    return send_from_directory(BARISTA_DIR, "index.html")


@app.get("/barista/<path:filename>")
def barista_assets(filename):
    return send_from_directory(BARISTA_DIR, filename)


@app.get("/service")
def service_redirect(): return redirect("/service/")
@app.get("/service/")
def service_index(): return send_from_directory(SERVICE_DIR, "index.html")
@app.get("/reports")
def reports_redirect(): return redirect("/reports/")
@app.get("/reports/")
def reports_index(): return send_from_directory(REPORTS_DIR, "index.html")
@app.get("/admin")
def admin_redirect(): return redirect("/admin/")
@app.get("/admin/")
def admin_index(): return send_from_directory(ADMIN_DIR, "index.html")

@app.get("/login")
def login_redirect(): return redirect("/login/")
@app.get("/login/")
def login_index(): return send_from_directory(LOGIN_DIR, "index.html")
@app.get("/login/<path:filename>")
def login_assets(filename): return send_from_directory(LOGIN_DIR, filename)


if __name__ == "__main__":
    print(f"[LAPH CAFE] Running in storage mode: {app.config['LAPH_STORAGE_MODE']}")
    print("[LAPH CAFE] Open http://127.0.0.1:5000/")
    app.run(debug=os.getenv("FLASK_DEBUG", "0") == "1", host=os.getenv("HOST", "127.0.0.1"), port=int(os.getenv("PORT", "5000")))
