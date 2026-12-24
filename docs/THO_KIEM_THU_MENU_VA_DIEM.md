# Kiểm thử SQL — Quản lý Menu (US12) & Điểm tích lũy Khách hàng (US16)

- **Người thực hiện:** Xa Anh Thơ (`kaido-911`)
- **CSDL:** Microsoft SQL Server (`.\SQLEXPRESS`), database `LaphCafeDB`
- **File liên quan:** `LaphCafeDB_Schema.sql` (giữ nguyên 11 bảng gốc), `LaphCafeDB_Seed_And_Verify.sql`, `LaphCafeDB_Customers_Addon.sql`

---

## 1. Kiểm thử US12 — Đổi giá / hết hàng không ảnh hưởng đơn cũ

Mục tiêu: khi cập nhật `list_price` hoặc `is_available` trong `dbo.products` cho `product_id = 1` (*Cà Phê Muối*), đơn hàng cũ đã lưu trong `dbo.order_items` vẫn giữ nguyên `unit_price` lúc bán.

```sql
USE LaphCafeDB;
GO

-- Chay thu trong giao dich roi ROLLBACK de khong lam sai gia du lieu goc
BEGIN TRANSACTION;

-- 1) Xem gia hien tai cua mon ID = 1 va don cu co chua mon ID = 1
SELECT product_id, product_name, list_price, is_available
FROM dbo.products
WHERE product_id = 1;

SELECT TOP (5) oi.order_id, oi.product_id, oi.quantity, oi.unit_price AS gia_luc_ban
FROM dbo.order_items oi
WHERE oi.product_id = 1
ORDER BY oi.order_id ASC;

-- 2) Thu doi gia len 99000 va tam danh dau het hang (is_available = 0)
UPDATE dbo.products
SET list_price = 99000, is_available = 0
WHERE product_id = 1;

-- 3) Kiem tra lai: bang products da doi, nhung order_items.unit_price cua don cu KHONG doi
SELECT product_id, product_name, list_price, is_available
FROM dbo.products
WHERE product_id = 1;

SELECT TOP (5) oi.order_id, oi.product_id, oi.quantity, oi.unit_price AS gia_luc_ban_van_giu_nguyen
FROM dbo.order_items oi
WHERE oi.product_id = 1
ORDER BY oi.order_id ASC;

-- Hoan tac de giu nguyen menu chuan 38 mon
ROLLBACK TRANSACTION;
GO
```

**Kết quả mong đợi:**
- `dbo.products.list_price` tạm thời thành `99000` và `is_available = 0`.
- `dbo.order_items.unit_price` của các đơn đã tạo trước đó vẫn giữ nguyên giá lúc bán ban đầu.
- Sau khi `ROLLBACK TRANSACTION`, `product_id = 1` quay về giá gốc và trạng thái còn hàng.

---

## 2. Kiểm thử US16 — Tra cứu khách hàng & Quy ước tích điểm

Quy ước tích điểm demo: **mỗi 10.000đ thanh toán hợp lệ = 1 điểm** (`FLOOR(total_amount / 10000)`), chỉ áp dụng cho đơn có `status <> N'DA_HUY'`.

### 2.1. Kiểm tra danh sách & tra cứu theo số điện thoại
```sql
USE LaphCafeDB;
GO

-- Xem toan bo khach hang mau
SELECT customer_id, phone, full_name, points, created_at
FROM dbo.customers
ORDER BY customer_id;

-- Tra cuu mot khach hang theo so dien thoai
SELECT customer_id, phone, full_name, points
FROM dbo.customers
WHERE phone = '0901234567';
```

### 2.2. Mô phỏng tính điểm từ đơn hàng (không cộng đơn `DA_HUY`)
```sql
USE LaphCafeDB;
GO

-- Kiem tra so diem tinh duoc tu tung don hang (don DA_HUY = 0 diem)
SELECT
    o.order_id,
    o.total_amount,
    o.status,
    CASE
        WHEN o.status = N'DA_HUY' THEN 0
        ELSE FLOOR(o.total_amount / 10000.0)
    END AS diem_duoc_cong
FROM dbo.orders o
ORDER BY o.order_id DESC;
```

### 2.3. Mô phỏng cộng điểm an toàn cho khách hàng (dùng `ROLLBACK` khi kiểm thử)
```sql
USE LaphCafeDB;
GO

BEGIN TRANSACTION;

DECLARE @phone VARCHAR(20) = '0901234567';
DECLARE @order_amount INT = 101000; -- Vi du don B05 hop le
DECLARE @order_status NVARCHAR(20) = N'DA_GIAO';

-- Xem diem truoc khi cong
SELECT phone, full_name, points AS diem_truoc
FROM dbo.customers
WHERE phone = @phone;

-- Chi cong diem khi don khong phai DA_HUY
IF @order_status <> N'DA_HUY'
BEGIN
    UPDATE dbo.customers
    SET points = points + CAST(FLOOR(@order_amount / 10000.0) AS INT)
    WHERE phone = @phone;
END

-- Xem diem sau khi cong (ky vong: 15 + 10 = 25 diem)
SELECT phone, full_name, points AS diem_sau
FROM dbo.customers
WHERE phone = @phone;

-- Hoan tac sau khi test
ROLLBACK TRANSACTION;
GO
```

**Kết quả mong đợi:**
- Khách hàng `0901234567` (*Nguyễn Văn An*) từ `15` điểm tăng lên `25` điểm khi đơn `101.000đ` hợp lệ (`101.000 / 10.000 = 10` điểm).
- Nếu đổi `@order_status = N'DA_HUY'` thì câu lệnh không cộng điểm (vẫn giữ `15` điểm).
