# LAPH CAFE – LAPH11-23 – SQL Server & GET /api/orders

## Đã triển khai
- POST /api/orders tiếp tục dùng nghiệp vụ kiểm tra và tính tiền của `src/order_service.py`.
- SQL Server: dùng `dbo.products`, `dbo.table_cards`, `dbo.card_sessions`, `dbo.orders`, `dbo.order_items`, `dbo.order_status_history` từ PR #20 của Thơ.
- Các dòng món và ghi chú riêng được lưu trong một transaction. Lỗi SQL thì rollback.
- GET /api/orders trả JSON `{"orders":[...]}`, đơn có `CHO_PHA` hoặc `DANG_PHA`, dùng trực tiếp cho `giao dien/app.js` của Cường.
- Nếu khách gọi thêm bằng thẻ đang hoạt động: thêm đơn vào phiên hiện có, không tạo trùng phiên thẻ.

## Cách chạy trên máy Windows có SQL Server Express
1. Chạy 2 script SQL trong PR #20 của Thơ bằng SSMS, xác nhận kết quả PASS.
2. Cài driver **ODBC Driver 18 for SQL Server** trên Windows (hoặc đặt tên driver đang dùng).
3. Trong PowerShell tại thư mục project:

```powershell
py -m pip install -r requirements.txt
$env:LAPH_DB_SERVER = 'MAIQUOCTEO\SQLEXPRESS'
$env:LAPH_DB_NAME = 'LaphCafeDB'
$env:LAPH_ODBC_DRIVER = 'ODBC Driver 18 for SQL Server'
python app.py
```

Tên server là ví dụ từ máy có SSMS; nếu chạy máy khác thì dùng Server Name tương ứng. Kết nối dùng Windows Authentication.

4. Trong PowerShell khác:

```powershell
Invoke-RestMethod http://127.0.0.1:5000/
Invoke-RestMethod http://127.0.0.1:5000/api/orders
$body = @{ card_number='B05'; items=@(@{product_id=1;quantity=2;note='Ít đường'},@{product_id=2;quantity=1;note='Không đá'}) } | ConvertTo-Json -Depth 6
Invoke-RestMethod -Uri http://127.0.0.1:5000/api/orders -Method Post -ContentType 'application/json; charset=utf-8' -Body ([System.Text.Encoding]::UTF8.GetBytes($body))
Invoke-RestMethod http://127.0.0.1:5000/api/orders
```

**Lưu ý:** ID 1,2 chỉ đúng nếu SQL Server có đúng sản phẩm; có thể xem `SELECT product_id,product_name,list_price FROM dbo.products;`. Giá phải lấy từ SQL Server, không lấy từ UI.

## Ranh giới công việc
- Chưa triển khai `GET /api/products` (nhiệm vụ của Hưng).
- Chưa ghi bảng `payments` vì payload hiện chưa truyền hình thức thanh toán.
- Không được xem chế độ **demo** là đã kết nối SQL thật. GET / sẽ trả `"storage":"sqlserver"` khi có LAPH_DB_SERVER, còn `demo` khi chưa cấu hình.
- Chưa có kiểm thử thực tế SQL Server từ môi trường tạo code; cần chạy bằng máy anh Trung, chụp kết quả trước khi chuyển Jira sang Done.
- Nhánh này tạo từ `feature/trung-order-api-sprint1`, PR nên đặt base vào chính nhánh đó. Không merge vào main trước khi review.
