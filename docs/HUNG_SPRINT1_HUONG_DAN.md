# LAPH CAFE – API menu 38 món

Lê Viết Hưng · LAPH11-28 · [US02 – Xem menu và giá bán](PRODUCT_BACKLOG.md#us02--xem-menu-và-giá-bán)

`GET /api/products` trả về danh sách món và số lượng phần tử trong danh sách. Bản chạy riêng dùng **38 món thuộc 9 danh mục** từ bảng menu của nhóm, lưu trong bộ nhớ. Trong ứng dụng chung, Trung có thể dùng cùng nguồn SQL Server cho cả menu và đơn hàng.

## Chạy thử trên Windows

Mở PowerShell ở thư mục gốc của nhánh `feature/hung-sprint1-products`. Dùng Python 3.11 trở lên. [requirements-dev.txt](../requirements-dev.txt) đã bao gồm [requirements.txt](../requirements.txt) và pytest.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest test/test_product_api.py -v
.\.venv\Scripts\python.exe -m pytest -v
.\.venv\Scripts\python.exe hung_app.py
```

Mở PowerShell thứ hai. Địa chỉ gốc cho biết ứng dụng đang dùng dữ liệu mẫu (`mode = sample`).

```powershell
Invoke-RestMethod http://127.0.0.1:5001/
$menu = Invoke-RestMethod http://127.0.0.1:5001/api/products
$menu | ConvertTo-Json -Depth 5
$menu.products | Where-Object { $_.available -eq $false }
```

Nhấn Ctrl+C ở cửa sổ chạy Flask để dừng máy chủ.

## Kết quả cần đối chiếu

Khi yêu cầu thành công, API trả HTTP 200. Trường `count` bằng số phần tử trong `products`. Mỗi món có năm trường.

| Trường | Quy tắc |
|---|---|
| `product_id` | Số nguyên dương duy nhất |
| `name` | Tên món có nội dung |
| `price` | Giá nguyên không âm, tính bằng đồng |
| `available` | Boolean cho biết món còn bán hay đã hết |
| `category` | Tên danh mục. Giá trị thiếu, rỗng hoặc `null` được hiển thị là “Khác”. |

Bộ dữ liệu chuẩn có ID từ 1 đến 38. Chỉ **Cold Brew Dứa (21)** và **Cacao Cốt Dừa (38)** được đặt hết hàng để kiểm thử. Dữ liệu SQL được đọc lại sau mỗi yêu cầu. Nguồn rỗng trả `{"products":[],"count":0}`.

| Tình huống | HTTP | JSON |
|---|---:|---|
| Dữ liệu sai định dạng, trùng mã hoặc giá âm | 500 | `{"error":"Dữ liệu menu không hợp lệ"}` |
| Lỗi kết nối hoặc truy vấn SQL | 503 | `{"error":"Không đọc được menu từ cơ sở dữ liệu"}` |

## Đăng ký trong app.py của nhóm

Giữ [hung_app.py](../hung_app.py) để thử riêng ở cổng 5001. Trong ứng dụng chung, đặt hai dòng import ở đầu tệp và đăng ký Blueprint một lần trước khi nhận yêu cầu. Ứng dụng của Trung đã đặt `LAPH_STORAGE_MODE` và tạo hàm `connect` ở chế độ SQL Server.

```python
from src.product_api import make_products_blueprint
from src.product_catalog import get_sample_products, make_sql_products_provider

if app.config["LAPH_STORAGE_MODE"] == "sqlserver":
    menu_provider = make_sql_products_provider(connect)
else:
    menu_provider = get_sample_products

app.register_blueprint(make_products_blueprint(menu_provider))
```

Trong chế độ SQL Server, hàm đọc menu ghép `dbo.products` với `dbo.categories` qua `category_id`, sắp xếp theo `product_id` và đóng kết nối sau mỗi lần đọc. Khi nguồn SQL gặp lỗi, API trả 503 và giữ nguyên nguồn dữ liệu đã cấu hình.

Trong chế độ demo, dùng cùng bộ 38 món khi khởi tạo kho sản phẩm cho `OrderService`. Thay phần khai báo kho sản phẩm mẫu trong nhánh demo bằng đoạn sau.

```python
products = SampleProductRepository({
    p["product_id"]: p for p in get_sample_products()
})
```

## Thử đơn B05 sau khi ghép

Gửi yêu cầu sau tới `POST /api/orders` trên ứng dụng chung. Máy chủ tự lấy giá. Trình duyệt chỉ gửi thẻ, phương thức thanh toán và từng dòng món.

```json
{
  "card_number": "B05",
  "payment_method": "CASH",
  "items": [
    {"product_id": 1, "quantity": 2, "note": "Ít đường"},
    {"product_id": 32, "quantity": 1, "note": "Không đá"}
  ]
}
```

Tổng dự kiến là **101.000 đồng**, gồm hai Cà Phê Muối giá 28.000 đồng mỗi ly và một Hồng Trà Đào Thạch Đào giá 45.000 đồng. Kiểm tra ghi chú trên từng dòng, sau đó thử riêng ID 21 và 38 để xác nhận ứng dụng từ chối món hết hàng.

## Minh chứng ngày 23/12/2026

- [Ảnh chạy pytest](minh-chung/LAPH11-28/pytest.png) trên Linux với Python 3.12.16. Bộ kiểm thử có 24 bài menu trong tổng số 27 bài của nhánh.
- [Ảnh gọi API](minh-chung/LAPH11-28/products.png) và [JSON đầy đủ](minh-chung/LAPH11-28/products.json) từ Flask ở chế độ mẫu.
- Kiểm thử tự động dùng kết nối SQL giả lập. Nhóm cần đối chiếu dữ liệu với SQL Server thật trên máy tích hợp.
