"""SQL Server repositories for LAPH11-25 schema. Windows Authentication via pyodbc."""
import os


def make_sql_connection_factory():
    server = os.getenv("LAPH_DB_SERVER", "").strip()
    if not server:
        raise RuntimeError("Chua cau hinh LAPH_DB_SERVER")
    database = os.getenv("LAPH_DB_NAME", "LaphCafeDB")
    driver = os.getenv("LAPH_ODBC_DRIVER", "ODBC Driver 18 for SQL Server")

    def connect():
        import pyodbc
        connection_string = (
            f"DRIVER={{{driver}}};SERVER={server};DATABASE={database};"
            "Encrypt=yes;TrustServerCertificate=yes;Trusted_Connection=yes;"
        )
        return pyodbc.connect(connection_string, timeout=5, autocommit=False)

    return connect


class SqlProductRepository:
    def __init__(self, connect):
        self.connect = connect

    def find_by_ids(self, identifiers):
        ids = sorted({x for x in identifiers if type(x) is int})
        if not ids:
            return {}
        connection = self.connect()
        try:
            cursor = connection.cursor()
            cursor.execute(
                "SELECT product_id,product_name,list_price,is_available "
                f"FROM dbo.products WHERE product_id IN ({','.join('?' for _ in ids)})",
                *ids,
            )
            return {
                int(r[0]): {"name": str(r[1]), "price": int(r[2]), "available": bool(r[3])}
                for r in cursor.fetchall()
            }
        finally:
            connection.close()


class SqlOrderRepository:
    def __init__(self, connect):
        self.connect = connect

    def save(self, prepared):
        connection = self.connect()
        try:
            cursor = connection.cursor()
            cursor.execute(
                "SELECT card_id FROM dbo.table_cards WITH (UPDLOCK,HOLDLOCK) WHERE card_number=?",
                prepared["card_number"],
            )
            row = cursor.fetchone()
            if row:
                card_id = int(row[0])
            else:
                cursor.execute(
                    "INSERT dbo.table_cards(card_number) OUTPUT INSERTED.card_id VALUES (?)",
                    prepared["card_number"],
                )
                card_id = int(cursor.fetchone()[0])
            cursor.execute(
                "SELECT session_id, current_location FROM dbo.card_sessions WITH (UPDLOCK,HOLDLOCK) "
                "WHERE card_id=? AND ended_at IS NULL",
                card_id,
            )
            row = cursor.fetchone()
            if row:
                session_id = int(row[0])
                current_location = str(row[1]) if row[1] is not None else None
            else:
                cursor.execute(
                    "INSERT dbo.card_sessions(card_id,current_location) OUTPUT INSERTED.session_id VALUES (?,NULL)",
                    card_id,
                )
                session_id = int(cursor.fetchone()[0])
                current_location = None
            cursor.execute(
                "INSERT dbo.orders(session_id,total_amount,status) OUTPUT INSERTED.order_id VALUES (?,?,?)",
                session_id,
                prepared["total_amount"],
                prepared["status"],
            )
            order_id = int(cursor.fetchone()[0])
            for item in prepared["items"]:
                cursor.execute(
                    "INSERT dbo.order_items (order_id,product_id,quantity,unit_price,note,status) "
                    "VALUES (?,?,?,?,?,?)",
                    order_id,
                    item["product_id"],
                    item["quantity"],
                    item["unit_price"],
                    item["note"],
                    item["status"],
                )
            cursor.execute(
                "INSERT dbo.order_status_history (order_id,from_status,to_status) VALUES (?,NULL,?)",
                order_id,
                prepared["status"],
            )
            if prepared["total_amount"] > 0:
                cursor.execute(
                    "INSERT dbo.payments (order_id,method,amount) VALUES (?,?,?)",
                    order_id,
                    prepared.get("payment_method", "CASH"),
                    prepared["total_amount"],
                )
            connection.commit()
            return {"order_id": order_id, "current_location": current_location, **prepared}
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def list_orders(self, limit=100):
        limit = max(1, min(int(limit), 100))
        connection = self.connect()
        try:
            cursor = connection.cursor()
            cursor.execute(
                f"SELECT TOP ({limit}) o.order_id,c.card_number,o.created_at,"
                "o.total_amount,o.status,s.current_location FROM dbo.orders o "
                "JOIN dbo.card_sessions s ON s.session_id=o.session_id "
                "JOIN dbo.table_cards c ON c.card_id=s.card_id "
                "WHERE o.status IN (N'CHO_PHA',N'DANG_PHA') "
                "ORDER BY o.created_at DESC,o.order_id DESC"
            )
            orders = []
            for r in cursor.fetchall():
                created = r[2].isoformat() if hasattr(r[2], "isoformat") else str(r[2])
                orders.append({
                    "order_id": int(r[0]),
                    "card_number": str(r[1]),
                    "created_at": created,
                    "total_amount": int(r[3]),
                    "status": str(r[4]),
                    "current_location": str(r[5]) if r[5] is not None else None,
                    "items": [],
                })
            if not orders:
                return []
            ids = [o["order_id"] for o in orders]
            cursor.execute(
                "SELECT oi.order_id,oi.product_id,p.product_name,oi.quantity,"
                "oi.unit_price,oi.note,oi.status FROM dbo.order_items oi "
                "JOIN dbo.products p ON p.product_id=oi.product_id "
                f"WHERE oi.order_id IN ({','.join('?' for _ in ids)}) "
                "ORDER BY oi.order_id,oi.order_item_id",
                *ids,
            )
            by_id = {o["order_id"]: o for o in orders}
            for r in cursor.fetchall():
                by_id[int(r[0])]["items"].append({
                    "product_id": int(r[1]),
                    "name": str(r[2]),
                    "quantity": int(r[3]),
                    "unit_price": int(r[4]),
                    "note": str(r[5]),
                    "status": str(r[6]),
                })
            return orders
        finally:
            connection.close()

    def update_status(self, order_id, new_status):
        connection = self.connect()
        try:
            cursor = connection.cursor()
            cursor.execute(
                "SELECT status FROM dbo.orders WITH (UPDLOCK,HOLDLOCK) WHERE order_id=?",
                order_id,
            )
            row = cursor.fetchone()
            if not row:
                return None
            old_status = str(row[0])
            cursor.execute("UPDATE dbo.orders SET status=? WHERE order_id=?", new_status, order_id)
            cursor.execute("UPDATE dbo.order_items SET status=? WHERE order_id=?", new_status, order_id)
            cursor.execute(
                "INSERT dbo.order_status_history (order_id,from_status,to_status) VALUES (?,?,?)",
                order_id,
                old_status,
                new_status,
            )
            connection.commit()
            return {"order_id": order_id, "from_status": old_status, "status": new_status}
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def update_location(self, card_number, location_text):
        connection = self.connect()
        try:
            cursor = connection.cursor()
            cursor.execute(
                "SELECT s.session_id FROM dbo.card_sessions s WITH (UPDLOCK,HOLDLOCK) "
                "JOIN dbo.table_cards c ON c.card_id=s.card_id "
                "WHERE c.card_number=? AND s.ended_at IS NULL",
                card_number,
            )
            row = cursor.fetchone()
            if not row:
                return None
            session_id = int(row[0])
            cursor.execute(
                "UPDATE dbo.card_sessions SET current_location=? WHERE session_id=?",
                location_text,
                session_id,
            )
            cursor.execute(
                "INSERT dbo.location_history (session_id,location_text) VALUES (?,?)",
                session_id,
                location_text,
            )
            connection.commit()
            return {"card_number": card_number, "session_id": session_id, "current_location": location_text}
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def close_session(self, card_number):
        connection = self.connect()
        try:
            cursor = connection.cursor()
            cursor.execute(
                "SELECT s.session_id FROM dbo.card_sessions s WITH (UPDLOCK,HOLDLOCK) "
                "JOIN dbo.table_cards c ON c.card_id=s.card_id "
                "WHERE c.card_number=? AND s.ended_at IS NULL",
                card_number,
            )
            row = cursor.fetchone()
            if not row:
                return None
            session_id = int(row[0])
            cursor.execute(
                "UPDATE dbo.card_sessions SET ended_at=SYSDATETIME() WHERE session_id=?",
                session_id,
            )
            connection.commit()
            return {"card_number": card_number, "session_id": session_id, "closed": True}
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()
