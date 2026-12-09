"""SQL contract tests with simulated pyodbc; NOT live SQL Server tests."""
import unittest
from datetime import datetime
from src.sql_repositories import SqlOrderRepository, SqlProductRepository

class Cursor:
    def __init__(self, fail=False):
        self.calls = []
        self.rows = []
        self.fail = fail
    def execute(self, sql, *args):
        self.calls.append((sql, args))
        if self.fail and 'INSERT dbo.order_items' in sql:
            raise RuntimeError('SQL failure')
        if 'SELECT card_id FROM' in sql: self.rows = [(3,)]
        elif 'SELECT session_id FROM' in sql: self.rows = [(9,)]
        elif 'INSERT dbo.orders' in sql: self.rows = [(42,)]
        elif 'SELECT product_id,product_name,list_price' in sql:
            self.rows = [(1,'Cà phê sữa',28000,True)]
        elif 'SELECT TOP (' in sql:
            self.rows = [(42,'B05',datetime(2026,12,9,9,12),91000,'CHO_PHA')]
        elif 'SELECT oi.order_id,oi.product_id' in sql:
            self.rows = [(42,1,'Cà phê sữa',2,28000,'Ít đường','CHO_PHA'),
                         (42,2,'Trà đào',1,35000,'Không đá','CHO_PHA')]
        else: self.rows = []
        return self
    def fetchone(self): return self.rows[0] if self.rows else None
    def fetchall(self): return self.rows[:]

class Conn:
    def __init__(self, fail=False):
        self.c = Cursor(fail)
        self.commits = self.rollbacks = 0
        self.closed = False
    def cursor(self): return self.c
    def commit(self): self.commits += 1
    def rollback(self): self.rollbacks += 1
    def close(self): self.closed = True

ORDER = {'card_number':'B05','total_amount':91000,'status':'CHO_PHA','items':[
    {'product_id':1,'quantity':2,'unit_price':28000,'note':'Ít đường','status':'CHO_PHA'},
    {'product_id':2,'quantity':1,'unit_price':35000,'note':'Không đá','status':'CHO_PHA'}]}

class SQLTests(unittest.TestCase):
    def test_save_and_independent_notes(self):
        c = Conn()
        saved = SqlOrderRepository(lambda: c).save(ORDER)
        self.assertEqual(saved['order_id'],42)
        self.assertEqual(c.commits,1)
        self.assertEqual(c.rollbacks,0)
        detail = [args for sql,args in c.c.calls if 'INSERT dbo.order_items' in sql]
        self.assertEqual([a[-2] for a in detail], ['Ít đường','Không đá'])
        self.assertFalse(any('INSERT dbo.card_sessions' in sql for sql,_ in c.c.calls))
        self.assertTrue(c.closed)
    def test_sql_error_rolls_back(self):
        c=Conn(fail=True)
        with self.assertRaises(RuntimeError): SqlOrderRepository(lambda:c).save(ORDER)
        self.assertEqual((c.commits,c.rollbacks),(0,1))
    def test_list_orders_for_barista(self):
        c=Conn()
        orders=SqlOrderRepository(lambda:c).list_orders()
        self.assertEqual(orders[0]['card_number'],'B05')
        self.assertEqual(orders[0]['items'][1]['note'],'Không đá')
        self.assertEqual(len(orders[0]['items']),2)
    def test_product_price_from_db(self):
        c=Conn()
        self.assertEqual(SqlProductRepository(lambda:c).find_by_ids([1])[1]['price'],28000)
    def test_no_connection_on_empty_ids(self):
        self.assertEqual(SqlProductRepository(lambda:self.fail('Should not connect')).find_by_ids([]),{})
    def test_order_query_limit(self):
        c=Conn()
        SqlOrderRepository(lambda:c).list_orders(limit=500)
        self.assertIn('TOP (100)',c.c.calls[0][0])

if __name__ == '__main__':
    unittest.main()
