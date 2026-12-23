/* LAPH CAFE - Sprint 1 | Seed 38 mon that (9 danh muc) & Kiem tra don B05
   Task: LAPH11-25 | Phu trach: Xa Anh Tho (kaido-911)
   Chay SAU LaphCafeDB_Schema.sql. Khong xoa don cu, chay lai an toan.
*/
USE LaphCafeDB;
GO
SET NOCOUNT ON;

BEGIN TRY
  BEGIN TRANSACTION;

  -- 1. Vai tro
  IF NOT EXISTS(SELECT 1 FROM dbo.roles WHERE role_name = N'Thu ngân')
    INSERT dbo.roles(role_name) VALUES (N'Thu ngân');
  IF NOT EXISTS(SELECT 1 FROM dbo.roles WHERE role_name = N'Pha chế')
    INSERT dbo.roles(role_name) VALUES (N'Pha chế');

  -- 2. 9 danh muc that
  IF NOT EXISTS(SELECT 1 FROM dbo.categories WHERE category_name = N'Phin Coffee')
    INSERT dbo.categories(category_name) VALUES (N'Phin Coffee');
  IF NOT EXISTS(SELECT 1 FROM dbo.categories WHERE category_name = N'Hot Beverages')
    INSERT dbo.categories(category_name) VALUES (N'Hot Beverages');
  IF NOT EXISTS(SELECT 1 FROM dbo.categories WHERE category_name = N'Espresso')
    INSERT dbo.categories(category_name) VALUES (N'Espresso');
  IF NOT EXISTS(SELECT 1 FROM dbo.categories WHERE category_name = N'Juice')
    INSERT dbo.categories(category_name) VALUES (N'Juice');
  IF NOT EXISTS(SELECT 1 FROM dbo.categories WHERE category_name = N'Cold Brew')
    INSERT dbo.categories(category_name) VALUES (N'Cold Brew');
  IF NOT EXISTS(SELECT 1 FROM dbo.categories WHERE category_name = N'Matcha')
    INSERT dbo.categories(category_name) VALUES (N'Matcha');
  IF NOT EXISTS(SELECT 1 FROM dbo.categories WHERE category_name = N'Tea / Milk Tea')
    INSERT dbo.categories(category_name) VALUES (N'Tea / Milk Tea');
  IF NOT EXISTS(SELECT 1 FROM dbo.categories WHERE category_name = N'Smoothies')
    INSERT dbo.categories(category_name) VALUES (N'Smoothies');
  IF NOT EXISTS(SELECT 1 FROM dbo.categories WHERE category_name = N'Creative Mix')
    INSERT dbo.categories(category_name) VALUES (N'Creative Mix');

  -- 3. The ban B01..B10
  DECLARE @i INT = 1, @card NVARCHAR(30);
  WHILE @i <= 10
  BEGIN
    SET @card = N'B' + RIGHT(N'00' + CAST(@i AS NVARCHAR(2)), 2);
    IF NOT EXISTS(SELECT 1 FROM dbo.table_cards WHERE card_number = @card)
      INSERT dbo.table_cards(card_number) VALUES (@card);
    SET @i += 1;
  END;

  -- 4. Nap dung 38 mon that voi product_id 1..38 (khong xoa don cu)
  SET IDENTITY_INSERT dbo.products ON;

  DECLARE @Menu TABLE (
    product_id INT PRIMARY KEY,
    category_name NVARCHAR(100),
    product_name NVARCHAR(150),
    list_price DECIMAL(18,0),
    is_available BIT
  );

  INSERT INTO @Menu(product_id, category_name, product_name, list_price, is_available) VALUES
    (1,  N'Phin Coffee',    N'Cà Phê Muối',               28000, 1),
    (2,  N'Phin Coffee',    N'Phin Đen/Sữa',              25000, 1),
    (3,  N'Phin Coffee',    N'Cà Phê Dừa',                39000, 1),
    (4,  N'Hot Beverages',  N'Latte Quế S''more',         55000, 1),
    (5,  N'Hot Beverages',  N'Sô-cô-la Kem Muối',         45000, 1),
    (6,  N'Hot Beverages',  N'Trà Gừng Cam Quế Mật Ong',  35000, 1),
    (7,  N'Espresso',       N'Espresso Đen/Sữa',          20000, 1),
    (8,  N'Espresso',       N'Cà Phê Đen/Sữa SG',         28000, 1),
    (9,  N'Espresso',       N'Americano',                 28000, 1),
    (10, N'Espresso',       N'Bạc Xỉu',                   35000, 1),
    (11, N'Espresso',       N'Latte/Cappuccino',          39000, 1),
    (12, N'Espresso',       N'Cà Phê Kem Trứng',          39000, 1),
    (13, N'Espresso',       N'Latte Kem Cheese',          45000, 1),
    (14, N'Espresso',       N'Cà Phê Trứng Croissant',    45000, 1),
    (15, N'Juice',          N'Tắc Muối Thạch Chanh Aiyu', 35000, 1),
    (16, N'Juice',          N'Ổi Hồng Muối Ô Mai',        35000, 1),
    (17, N'Juice',          N'Cam',                       35000, 1),
    (18, N'Juice',          N'Dừa Vải',                   35000, 1),
    (19, N'Juice',          N'Chanh Xí Muội',             30000, 1),
    (20, N'Cold Brew',      N'Cold Brew Mãng Cầu',        45000, 1),
    (21, N'Cold Brew',      N'Cold Brew Dứa',             45000, 0),
    (22, N'Cold Brew',      N'Cold Brew Bưởi',            39000, 1),
    (23, N'Cold Brew',      N'Cold Brew Cam Vàng',        39000, 1),
    (24, N'Matcha',         N'Haru Matcha Latte',         55000, 1),
    (25, N'Matcha',         N'Aki Matcha Latte',          45000, 1),
    (26, N'Matcha',         N'Matcha Dừa',                45000, 1),
    (27, N'Matcha',         N'Matcha Dâu Tây',            45000, 1),
    (28, N'Matcha',         N'Matcha Xoài',               45000, 1),
    (29, N'Tea / Milk Tea', N'Trà Me Dứa Hạt Đác',        45000, 1),
    (30, N'Tea / Milk Tea', N'Trà Mãng Cầu Pha Lê',       45000, 1),
    (31, N'Tea / Milk Tea', N'Lục Trà Lài Vải Hoa Hồng',  45000, 1),
    (32, N'Tea / Milk Tea', N'Hồng Trà Đào Thạch Đào',    45000, 1),
    (33, N'Tea / Milk Tea', N'Trà Sữa Bơ Gạo Rang',       39000, 1),
    (34, N'Tea / Milk Tea', N'Lục Trà Sữa Hồng Đào',      39000, 1),
    (35, N'Smoothies',      N'Xoài',                      45000, 1),
    (36, N'Smoothies',      N'Dâu tây',                   45000, 1),
    (37, N'Creative Mix',   N'Bơ Già Dừa Non',            45000, 1),
    (38, N'Creative Mix',   N'Cacao Cốt Dừa',             39000, 0);

  UPDATE p
  SET p.category_id = c.category_id,
      p.product_name = m.product_name,
      p.list_price = m.list_price,
      p.is_available = m.is_available
  FROM dbo.products p
  JOIN @Menu m ON m.product_id = p.product_id
  JOIN dbo.categories c ON c.category_name = m.category_name;

  INSERT INTO dbo.products(product_id, category_id, product_name, list_price, is_available)
  SELECT m.product_id, c.category_id, m.product_name, m.list_price, m.is_available
  FROM @Menu m
  JOIN dbo.categories c ON c.category_name = m.category_name
  WHERE NOT EXISTS (SELECT 1 FROM dbo.products p WHERE p.product_id = m.product_id);

  SET IDENTITY_INSERT dbo.products OFF;

  -- Don dep danh muc demo cu khong con mon nao su dung
  DELETE FROM dbo.categories
  WHERE category_id NOT IN (SELECT DISTINCT category_id FROM dbo.products);

  COMMIT TRANSACTION;
  PRINT N'Da cap nhat xong 38 mon that va 9 danh muc LAPH CAFE.';
END TRY
BEGIN CATCH
  IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
  THROW;
END CATCH;
GO

-- 5. Kiem tra don chuan the B05: 2 Ca Phe Muoi (28.000) + 1 Hong Tra Dao Thach Dao (45.000) = 101.000 VND
-- Neu the B05 dang mo phien thi dung lai phien do (tranh loi 51001 khi chay lai script)
DECLARE @card_id INT = (SELECT card_id FROM dbo.table_cards WHERE card_number = N'B05');
DECLARE @session_id INT, @order_id INT;

IF @card_id IS NULL
  THROW 51000, N'Khong tim thay the B05.', 1;

BEGIN TRY
  BEGIN TRANSACTION;
  SELECT @session_id = session_id FROM dbo.card_sessions WHERE card_id = @card_id AND ended_at IS NULL;
  IF @session_id IS NULL
  BEGIN
    INSERT dbo.card_sessions(card_id, current_location) VALUES (@card_id, N'Bàn 3 - Tầng 1');
    SET @session_id = CONVERT(INT, SCOPE_IDENTITY());
    INSERT dbo.location_history(session_id, location_text) VALUES (@session_id, N'Bàn 3 - Tầng 1');
  END;

  INSERT dbo.orders(session_id, total_amount, status) VALUES (@session_id, 101000, N'CHO_PHA');
  SET @order_id = CONVERT(INT, SCOPE_IDENTITY());

  INSERT dbo.order_items(order_id, product_id, quantity, unit_price, note, status)
  VALUES (@order_id, 1,  2, 28000, N'Ít đường', N'CHO_PHA'),
         (@order_id, 32, 1, 45000, N'Không đá', N'CHO_PHA');

  INSERT dbo.payments(order_id, method, amount) VALUES (@order_id, N'CASH', 101000);
  INSERT dbo.order_status_history(order_id, from_status, to_status) VALUES (@order_id, NULL, N'CHO_PHA');

  IF (SELECT COUNT(*) FROM dbo.order_items WHERE order_id = @order_id) <> 2
    THROW 51002, N'Don demo khong du 2 mon.', 1;
  IF (SELECT SUM(quantity * unit_price) FROM dbo.order_items WHERE order_id = @order_id) <> 101000
    THROW 51003, N'Tong tien khong khop 101000.', 1;

  COMMIT TRANSACTION;
  SELECT @order_id AS demo_order_id, N'PASS - 2 mon, ghi chu rieng, tong 101000 VND' AS test_result;
END TRY
BEGIN CATCH
  IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
  THROW;
END CATCH;
GO

-- 6. Xem ket qua tong hop de chup minh chung
SELECT COUNT(*) AS total_products FROM dbo.products;
SELECT COUNT(*) AS total_categories FROM dbo.categories;
SELECT product_id, product_name, list_price, is_available FROM dbo.products WHERE is_available = 0 ORDER BY product_id;
GO
