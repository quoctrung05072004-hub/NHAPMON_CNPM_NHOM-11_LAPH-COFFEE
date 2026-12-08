/* LAPH CAFE Sprint 1: seed va kiem tra don 2 mon, ghi chu rieng.
   Chay SAU LaphCafeDB_Schema.sql. Du lieu danh dau DEMO, co the chay lai.
   Tien va ten mon la DU LIEU MAU, chua phai gia ban thuc te.
*/
USE LaphCafeDB;
GO
SET NOCOUNT ON;
BEGIN TRY
  BEGIN TRANSACTION;
  IF NOT EXISTS(SELECT 1 FROM dbo.roles WHERE role_name = N'Thu ngân')
    INSERT dbo.roles(role_name) VALUES (N'Thu ngân');
  IF NOT EXISTS(SELECT 1 FROM dbo.roles WHERE role_name = N'Pha chế')
    INSERT dbo.roles(role_name) VALUES (N'Pha chế');
  IF NOT EXISTS(SELECT 1 FROM dbo.categories WHERE category_name = N'Cà phê')
    INSERT dbo.categories(category_name) VALUES (N'Cà phê');
  IF NOT EXISTS(SELECT 1 FROM dbo.categories WHERE category_name = N'Trà')
    INSERT dbo.categories(category_name) VALUES (N'Trà');
  IF NOT EXISTS(SELECT 1 FROM dbo.products WHERE product_name = N'Cà phê sữa [DEMO]')
    INSERT dbo.products(category_id, product_name, list_price, is_available)
    SELECT category_id, N'Cà phê sữa [DEMO]', 28000, 1 FROM dbo.categories WHERE category_name=N'Cà phê';
  IF NOT EXISTS(SELECT 1 FROM dbo.products WHERE product_name = N'Trà đào [DEMO]')
    INSERT dbo.products(category_id, product_name, list_price, is_available)
    SELECT category_id, N'Trà đào [DEMO]', 35000, 1 FROM dbo.categories WHERE category_name=N'Trà';
  IF NOT EXISTS(SELECT 1 FROM dbo.table_cards WHERE card_number=N'B05')
    INSERT dbo.table_cards(card_number) VALUES (N'B05');
  COMMIT TRANSACTION;
END TRY
BEGIN CATCH
  IF @@TRANCOUNT>0 ROLLBACK TRANSACTION;
  THROW;
END CATCH;
GO
-- Demo don hang: 2 ca phe sua (it duong) + 1 tra dao (khong da) = 91.000 VND.
-- Neu da co don demo cung so the thi dong phien truoc de script co the chay lai.
DECLARE @card_id INT=(SELECT card_id FROM dbo.table_cards WHERE card_number=N'B05');
DECLARE @session_id INT, @order_id INT, @p1 INT, @p2 INT;
SELECT @p1=product_id FROM dbo.products WHERE product_name=N'Cà phê sữa [DEMO]';
SELECT @p2=product_id FROM dbo.products WHERE product_name=N'Trà đào [DEMO]';
IF @card_id IS NULL OR @p1 IS NULL OR @p2 IS NULL
  THROW 51000, N'Du lieu DEMO chua du. Hay kiem tra seed.', 1;
BEGIN TRY
  BEGIN TRANSACTION;
  IF EXISTS(SELECT 1 FROM dbo.card_sessions WHERE card_id=@card_id AND ended_at IS NULL)
    THROW 51001, N'The B05 dang co phien su dung. Hay dong phien truoc khi chay lai demo.', 1;
  INSERT dbo.card_sessions(card_id,current_location) VALUES (@card_id,NULL);
  SET @session_id=CONVERT(INT,SCOPE_IDENTITY());
  INSERT dbo.orders(session_id,total_amount,status) VALUES (@session_id,91000,N'CHO_PHA');
  SET @order_id=CONVERT(INT,SCOPE_IDENTITY());
  INSERT dbo.order_items(order_id,product_id,quantity,unit_price,note,status)
  VALUES (@order_id,@p1,2,28000,N'Ít đường',N'CHO_PHA'),
         (@order_id,@p2,1,35000,N'Không đá',N'CHO_PHA');
  INSERT dbo.payments(order_id,method,amount) VALUES (@order_id,N'CASH',91000);
  INSERT dbo.order_status_history(order_id,from_status,to_status) VALUES (@order_id,NULL,N'CHO_PHA');
  IF (SELECT COUNT(*) FROM dbo.order_items WHERE order_id=@order_id)<>2
    THROW 51002, N'Don demo khong du 2 mon.', 1;
  IF (SELECT SUM(quantity*unit_price) FROM dbo.order_items WHERE order_id=@order_id)<>91000
    THROW 51003, N'Tong tien khong khop.', 1;
  COMMIT TRANSACTION;
  SELECT @order_id AS demo_order_id, N'PASS - da luu 2 mon, ghi chu rieng, tong 91000 VND' AS test_result;
END TRY
BEGIN CATCH
  IF @@TRANCOUNT>0 ROLLBACK TRANSACTION;
  THROW;
END CATCH;
GO
-- Ket qua chi tiet de chup anh minh chung tren SSMS (don moi nhat gan the B05)
SELECT TOP (1) o.order_id,o.created_at,c.card_number,o.total_amount,o.status
FROM dbo.orders o
JOIN dbo.card_sessions cs ON cs.session_id=o.session_id
JOIN dbo.table_cards c ON c.card_id=cs.card_id
WHERE c.card_number=N'B05' ORDER BY o.order_id DESC;
SELECT oi.order_id,p.product_name,oi.quantity,oi.unit_price,
       (oi.quantity*oi.unit_price) AS subtotal,oi.note,oi.status
FROM dbo.order_items oi
JOIN dbo.products p ON p.product_id=oi.product_id
WHERE oi.order_id=(SELECT MAX(o.order_id) FROM dbo.orders o
                   JOIN dbo.card_sessions cs ON cs.session_id=o.session_id
                   JOIN dbo.table_cards c ON c.card_id=cs.card_id
                   WHERE c.card_number=N'B05')
ORDER BY oi.order_item_id;
-- Kiem tra rang buoc the dang su dung va so luong
SELECT c.card_number, COUNT(*) AS active_sessions
FROM dbo.card_sessions cs JOIN dbo.table_cards c ON c.card_id=cs.card_id
WHERE cs.ended_at IS NULL GROUP BY c.card_number;
GO
