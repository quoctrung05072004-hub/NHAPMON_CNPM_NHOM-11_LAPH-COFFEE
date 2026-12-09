# LAPH CAFE — API Menu Sprint 1

Phần API Menu của Lê Viết Hưng được ghép từ ZIP Sprint 1 vào mã nhóm trên
`main` tại commit `7e257d8494524237ed2d7a2f24fee722203480c6`.
Phạm vi dựa trên tài liệu Sprint 1 đi kèm và đối chiếu với US02 trong
`PRODUCT_BACKLOG.md`. Tài liệu đi kèm ghi mã việc LAPH11-28. Nội dung ticket
trực tiếp trên Jira chưa được xác minh.

## Chạy trên Windows

Giải nén ZIP, mở thư mục chứa `hung_app.py` trong VS Code rồi chạy trong PowerShell.
Cần Python 3.11 trở lên.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest test/test_product_api.py -v
.\.venv\Scripts\python.exe hung_app.py
```

Khi Flask chạy, mở http://127.0.0.1:5001/api/products hoặc dùng PowerShell thứ hai.

```powershell
Invoke-RestMethod http://127.0.0.1:5001/api/products | ConvertTo-Json -Depth 5
```

API trả HTTP 200 với `count = 10` và mảng `products`. Mỗi món có
`product_id`, `name`, `category`, `price` (VND) và `available`. Món ID 3
có `available = false`. Nhấn Ctrl+C để dừng Flask.

Chạy cả bộ kiểm thử bằng `.\.venv\Scripts\python.exe -m pytest -v`.
Kết quả trong môi trường làm việc: 9/9 bài Menu và 12/12 bài toàn dự án đạt.

## Phạm vi tích hợp

API sử dụng 10 món mẫu với giá và trạng thái minh họa. Blueprint hỗ trợ
truyền nguồn dữ liệu qua `make_products_blueprint(product_provider=...)`.
Tích hợp SQL Server, tìm kiếm trên giao diện và chặn chọn món hết hàng khi tạo
đơn thuộc các phần việc riêng. Dữ liệu mẫu ID 1–3 khớp ID, giá và trạng thái
với nhánh tạo đơn của Trung. Tên món ID 3 trong ZIP là “Bánh ngọt”, còn nhánh
tạo đơn dùng “Bánh”.
