
-- ============================================================
-- LAPH CAFE - CUSTOMERS ADDON
-- Sprint 2 - US16: Khach hang va diem tich luy
-- Nhom 11
-- ============================================================

USE LaphCafeDB;
GO

-- 1. Tao bang customers neu chua ton tai
IF OBJECT_ID(N'dbo.customers', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.customers (
        customer_id INT IDENTITY(1,1) PRIMARY KEY,
        phone VARCHAR(20) NOT NULL UNIQUE,
        full_name NVARCHAR(100) NOT NULL,
        points INT NOT NULL DEFAULT 0,
        created_at DATETIME2 NOT NULL DEFAULT SYSDATETIME()
    );
END;
GO

-- 2. Them khach hang mau (khong trung so dien thoai)

IF NOT EXISTS (
    SELECT 1 FROM dbo.customers
    WHERE phone = '0901234567'
)
BEGIN
    INSERT INTO dbo.customers (phone, full_name, points)
   VALUES ('0901234567', N'Nguyễn Văn An', 15);
END;
GO

IF NOT EXISTS (
    SELECT 1 FROM dbo.customers
    WHERE phone = '0912345678'
)
BEGIN
    INSERT INTO dbo.customers (phone, full_name, points)
    VALUES ('0912345678', N'Trần Thị Bình', 20);
END;
GO

IF NOT EXISTS (
    SELECT 1 FROM dbo.customers
    WHERE phone = '0987654321'
)
BEGIN
    INSERT INTO dbo.customers (phone, full_name, points)
    VALUES ('0987654321', N'Lê Minh Châu', 10);
END;
GO

-- 3. QUY UOC TICH DIEM DEMO
-- Moi 10.000 VND thanh toan hop le = 1 diem.
-- Chi cong diem cho don hang khong co trang thai DA_HUY.
-- Cong thuc: FLOOR(total_amount / 10000).

-- 4. KIEM TRA DU LIEU KHACH HANG

SELECT
    customer_id,
    phone,
    full_name,
    points,
    created_at
FROM dbo.customers
ORDER BY customer_id;
GO

-- 5. KIEM TRA SO LUONG KHACH HANG

SELECT COUNT(*) AS total_customers
FROM dbo.customers;
GO
