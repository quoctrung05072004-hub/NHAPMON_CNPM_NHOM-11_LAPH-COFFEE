"""Extended APIs for LAPH CAFE: Service (US09-11), Reports/Shift (US14-15), Menu Admin (US12)."""
from datetime import datetime
from flask import Blueprint, jsonify, request


def make_extra_blueprint(connect_factory):
    bp = Blueprint("extra", __name__, url_prefix="/api")

    @bp.get("/service/orders")
    def service_orders():
        try:
            conn = connect_factory()
            try:
                cur = conn.cursor()
                cur.execute(
                    "SELECT TOP (100) o.order_id, c.card_number, o.created_at, "
                    "o.total_amount, o.status, s.current_location, s.ended_at "
                    "FROM dbo.orders o "
                    "JOIN dbo.card_sessions s ON s.session_id = o.session_id "
                    "JOIN dbo.table_cards c ON c.card_id = s.card_id "
                    "WHERE o.status IN (N'CHO_PHA', N'DANG_PHA', N'DA_PHA') "
                    "ORDER BY CASE o.status WHEN N'DA_PHA' THEN 1 WHEN N'DANG_PHA' THEN 2 ELSE 3 END, "
                    "o.created_at ASC, o.order_id ASC"
                )
                orders = []
                for r in cur.fetchall():
                    created = r[2].isoformat(sep=" ", timespec="seconds") if hasattr(r[2], "isoformat") else str(r[2])
                    orders.append({
                        "order_id": int(r[0]),
                        "card_number": str(r[1]),
                        "created_at": created,
                        "total_amount": int(r[3]),
                        "status": str(r[4]),
                        "current_location": str(r[5]) if r[5] is not None else "",
                        "session_closed": r[6] is not None,
                        "items": [],
                    })
                if orders:
                    ids = [o["order_id"] for o in orders]
                    cur.execute(
                        "SELECT oi.order_id, oi.product_id, p.product_name, oi.quantity, oi.note, oi.status "
                        "FROM dbo.order_items oi "
                        "JOIN dbo.products p ON p.product_id = oi.product_id "
                        f"WHERE oi.order_id IN ({','.join('?' for _ in ids)}) "
                        "ORDER BY oi.order_id, oi.order_item_id",
                        *ids,
                    )
                    by_id = {o["order_id"]: o for o in orders}
                    for r in cur.fetchall():
                        by_id[int(r[0])]["items"].append({
                            "product_id": int(r[1]),
                            "name": str(r[2]),
                            "quantity": int(r[3]),
                            "note": str(r[4]),
                            "status": str(r[5]),
                        })
                return jsonify({"orders": orders}), 200
            finally:
                conn.close()
        except Exception as exc:
            return jsonify({"error": f"Database error: {exc}"}), 503

    @bp.get("/reports/summary")
    def reports_summary():
        date_str = (request.args.get("date") or "").strip()
        if date_str:
            try:
                datetime.strptime(date_str, "%Y-%m-%d")
            except ValueError:
                return jsonify({"error": "Ngay khong hop le (YYYY-MM-DD)"}), 400
        try:
            conn = connect_factory()
            try:
                cur = conn.cursor()
                where_date = "AND CAST(o.created_at AS DATE) = ?" if date_str else ""
                params = (date_str,) if date_str else ()

                # Tong don va doanh thu (khong tinh don DA_HUY)
                cur.execute(
                    f"SELECT COUNT(*), COALESCE(SUM(o.total_amount), 0) "
                    f"FROM dbo.orders o WHERE o.status <> N'DA_HUY' {where_date}",
                    *params,
                )
                order_count, total_revenue = cur.fetchone()
                order_count = int(order_count or 0)
                total_revenue = int(total_revenue or 0)

                # Don huy
                cur.execute(
                    f"SELECT COUNT(*) FROM dbo.orders o WHERE o.status = N'DA_HUY' {where_date}",
                    *params,
                )
                cancelled_count = int(cur.fetchone()[0] or 0)

                # Tach theo phuong thuc thanh toan
                cur.execute(
                    f"SELECT p.method, COUNT(*), COALESCE(SUM(p.amount), 0) "
                    f"FROM dbo.payments p "
                    f"JOIN dbo.orders o ON o.order_id = p.order_id "
                    f"WHERE o.status <> N'DA_HUY' {where_date} "
                    f"GROUP BY p.method",
                    *params,
                )
                by_method = {"CASH": {"count": 0, "amount": 0}, "TRANSFER": {"count": 0, "amount": 0}, "CARD": {"count": 0, "amount": 0}}
                for r in cur.fetchall():
                    m = str(r[0]).upper()
                    by_method[m] = {"count": int(r[1]), "amount": int(r[2])}

                # Top mon ban chay
                cur.execute(
                    f"SELECT TOP (10) p.product_name, SUM(oi.quantity) AS qty, SUM(oi.quantity * oi.unit_price) AS rev "
                    f"FROM dbo.order_items oi "
                    f"JOIN dbo.orders o ON o.order_id = oi.order_id "
                    f"JOIN dbo.products p ON p.product_id = oi.product_id "
                    f"WHERE o.status <> N'DA_HUY' {where_date} "
                    f"GROUP BY p.product_name "
                    f"ORDER BY qty DESC, rev DESC",
                    *params,
                )
                top_products = [
                    {"name": str(r[0]), "quantity": int(r[1]), "revenue": int(r[2])}
                    for r in cur.fetchall()
                ]

                # Danh sach giao dich gan nhat (doi soat ca)
                cur.execute(
                    f"SELECT TOP (50) o.order_id, c.card_number, o.created_at, o.total_amount, o.status, "
                    f"COALESCE(p.method, N'CASH') "
                    f"FROM dbo.orders o "
                    f"JOIN dbo.card_sessions s ON s.session_id = o.session_id "
                    f"JOIN dbo.table_cards c ON c.card_id = s.card_id "
                    f"LEFT JOIN dbo.payments p ON p.order_id = o.order_id "
                    f"WHERE 1=1 {where_date} "
                    f"ORDER BY o.created_at DESC, o.order_id DESC",
                    *params,
                )
                transactions = []
                for r in cur.fetchall():
                    dt = r[2].isoformat(sep=" ", timespec="seconds") if hasattr(r[2], "isoformat") else str(r[2])
                    transactions.append({
                        "order_id": int(r[0]),
                        "card_number": str(r[1]),
                        "created_at": dt,
                        "total_amount": int(r[3]),
                        "status": str(r[4]),
                        "payment_method": str(r[5]),
                    })

                return jsonify({
                    "date": date_str or "ALL",
                    "order_count": order_count,
                    "cancelled_count": cancelled_count,
                    "total_revenue": total_revenue,
                    "avg_order_value": (total_revenue // order_count) if order_count > 0 else 0,
                    "by_method": by_method,
                    "top_products": top_products,
                    "transactions": transactions,
                }), 200
            finally:
                conn.close()
        except Exception as exc:
            return jsonify({"error": f"Database error: {exc}"}), 503

    @bp.patch("/products/<int:product_id>")
    def update_product(product_id):
        if not request.is_json:
            return jsonify({"error": "JSON required"}), 415
        payload = request.get_json(silent=True) or {}
        updates = []
        values = []
        if "available" in payload:
            if not isinstance(payload["available"], bool):
                return jsonify({"error": "available must be boolean"}), 400
            updates.append("is_available = ?")
            values.append(1 if payload["available"] else 0)
        if "price" in payload:
            price = payload["price"]
            if type(price) is not int or price < 0:
                return jsonify({"error": "price must be non-negative integer"}), 400
            updates.append("list_price = ?")
            values.append(price)
        if not updates:
            return jsonify({"error": "No fields to update"}), 400
        try:
            conn = connect_factory()
            try:
                cur = conn.cursor()
                values.append(product_id)
                cur.execute(
                    f"UPDATE dbo.products SET {', '.join(updates)} WHERE product_id = ?",
                    *values,
                )
                if cur.rowcount == 0:
                    conn.rollback()
                    return jsonify({"error": "Product not found"}), 404
                conn.commit()
                row = cur.execute(
                    "SELECT product_id, product_name, list_price, is_available FROM dbo.products WHERE product_id = ?",
                    product_id,
                ).fetchone()
                return jsonify({
                    "product_id": int(row[0]),
                    "name": str(row[1]),
                    "price": int(row[2]),
                    "available": bool(row[3]),
                }), 200
            finally:
                conn.close()
        except Exception as exc:
            return jsonify({"error": f"Database error: {exc}"}), 503

    @bp.post("/orders/<int:order_id>/cancel")
    def cancel_order(order_id):
        try:
            conn = connect_factory()
            try:
                cur = conn.cursor()
                row = cur.execute(
                    "SELECT status FROM dbo.orders WITH (UPDLOCK, HOLDLOCK) WHERE order_id = ?",
                    order_id,
                ).fetchone()
                if not row:
                    conn.rollback()
                    return jsonify({"error": "Khong tim thay don hang"}), 404
                old_status = str(row[0])
                if old_status not in ("CHO_PHA", "DANG_PHA"):
                    conn.rollback()
                    return jsonify({"error": f"Khong the huy don dang o trang thai {old_status}"}), 400
                cur.execute("UPDATE dbo.orders SET status = N'DA_HUY' WHERE order_id = ?", order_id)
                cur.execute("UPDATE dbo.order_items SET status = N'DA_HUY' WHERE order_id = ?", order_id)
                cur.execute(
                    "INSERT dbo.order_status_history (order_id, from_status, to_status) VALUES (?, ?, N'DA_HUY')",
                    order_id, old_status,
                )
                conn.commit()
                return jsonify({"order_id": order_id, "from_status": old_status, "status": "DA_HUY"}), 200
            finally:
                conn.close()
        except Exception as exc:
            return jsonify({"error": str(exc)}), 503

    @bp.post("/products")
    def create_product():
        if not request.is_json:
            return jsonify({"error": "JSON required"}), 415
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Invalid JSON object"}), 400
        name = str(payload.get("name") or "").strip()
        category = str(payload.get("category") or "").strip()
        price = payload.get("price")
        available = payload.get("available", True)
        if not name or len(name) > 100:
            return jsonify({"error": "Ten mon khong hop le"}), 400
        if not category:
            return jsonify({"error": "Danh muc khong hop le"}), 400
        if type(price) is not int or price <= 0:
            return jsonify({"error": "Gia phai la so nguyen > 0"}), 400
        if not isinstance(available, bool):
            return jsonify({"error": "available must be boolean"}), 400
        try:
            conn = connect_factory()
            try:
                cur = conn.cursor()
                row = cur.execute(
                    "SELECT category_id FROM dbo.categories WHERE category_name = ?",
                    category,
                ).fetchone()
                if row:
                    cat_id = int(row[0])
                else:
                    cat_id = int(cur.execute(
                        "INSERT dbo.categories (category_name) OUTPUT INSERTED.category_id VALUES (?)",
                        category,
                    ).fetchone()[0])
                new_id = int(cur.execute(
                    "INSERT dbo.products (category_id, product_name, list_price, is_available) "
                    "OUTPUT INSERTED.product_id VALUES (?, ?, ?, ?)",
                    cat_id, name, price, 1 if available else 0,
                ).fetchone()[0])
                conn.commit()
                return jsonify({
                    "product_id": new_id,
                    "name": name,
                    "category": category,
                    "price": price,
                    "available": available,
                }), 201
            finally:
                conn.close()
        except Exception as exc:
            return jsonify({"error": f"Database error: {exc}"}), 503

    return bp
