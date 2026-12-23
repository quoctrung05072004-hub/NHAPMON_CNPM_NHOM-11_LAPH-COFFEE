# LAPH CAFE – API menu Sprint 1

Lê Viết Hưng · LAPH11-28 · [US02 – Xem menu và giá bán](PRODUCT_BACKLOG.md#us02--xem-menu-và-giá-bán)

`GET /api/products` mặc định đọc **10 món mẫu trong bộ nhớ**. Menu chưa đọc SQL Server. Cấu hình cơ sở dữ liệu của API đơn hàng không tự đổi nguồn menu.

## Chạy trên Windows

Mở PowerShell ở thư mục gốc của nhánh `feature/hung-sprint1-products` với Python 3.11 trở lên. Tệp [requirements-dev.txt](../requirements-dev.txt) cài các thư viện chung trong [requirements.txt](../requirements.txt) và bổ sung pytest. Có thể chạy menu mẫu mà không cần máy chủ SQL.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest test/test_product_api.py -v
.\.venv\Scripts\python.exe -m pytest -v
.\.venv\Scripts\python.exe hung_app.py
```

Giữ cửa sổ chạy Flask, mở PowerShell thứ hai để xem JSON.

```powershell
Invoke-RestMethod http://127.0.0.1:5001/api/products | ConvertTo-Json -Depth 5
```

Nhấn Ctrl+C ở cửa sổ thứ nhất để dừng máy chủ thử nghiệm.

## Kiểm tra phản hồi

Khi thành công, API trả HTTP 200 và JSON có `products` là mảng, `count` bằng số phần tử. Menu mẫu có `count = 10`. Chỉ **ID 3 (Bánh ngọt)** và **ID 9 (Trà sen vàng)** có `available = false`.

| Trường | Kiểu và quy tắc |
|---|---|
| `product_id` | Số nguyên dương duy nhất trong danh sách |
| `name` | Chuỗi tên món có nội dung |
| `price` | Số nguyên không âm, đơn vị đồng |
| `available` | Boolean, `true` khi còn bán và `false` khi hết hàng |
| `category` | Tên danh mục đã bỏ khoảng trắng hai đầu. Dùng “Khác” khi bị thiếu, bằng `null` hoặc trống |

Nguồn trả danh sách rỗng thì phản hồi là `{"products":[],"count":0}`. Nếu dữ liệu sai định dạng, có mã trùng hoặc giá âm, API trả HTTP 500 và `{"error":"Dữ liệu menu không hợp lệ"}`.

Minh chứng chạy riêng trên Linux ngày 23/12/2026 gồm [ảnh terminal pytest](minh-chung/LAPH11-28/pytest.png) và [JSON nhận từ Flask](minh-chung/LAPH11-28/products.json). Bộ kiểm thử menu có 17 bài, nằm trong tổng số 20 bài trên nhánh này. Kết quả chỉ áp dụng cho phiên bản đã kiểm tra với dữ liệu mẫu.

## Đăng ký trong ứng dụng chung của Trung

Trong `app.py`, đặt dòng import cùng các import khác. Dòng đăng ký đặt **một lần** sau khi tạo `app`, cạnh Blueprint đơn hàng và trước khi phục vụ yêu cầu đầu tiên.

```python
from src.product_api import make_products_blueprint

app.register_blueprint(make_products_blueprint())
```

Blueprint đã có tiền tố `/api`. Giữ nguyên `app.py` của nhóm làm điểm chạy chính. [hung_app.py](../hung_app.py) chỉ phục vụ việc thử riêng ở cổng 5001.

Khi ứng dụng chung chạy ở cổng 5000, kiểm tra `GET /api/products` trên cổng này và tạo thử đơn ở `POST /api/orders` với ID 1 số lượng 2 và ID 2 số lượng 1. Tổng dự kiến là 91.000 đồng theo giá mẫu.

### Dùng chung dữ liệu khi trình diễn

Ở bản demo của PR #16 và #21, kho tạo đơn mới có ID 1–3 và tên ID 3 là “Bánh”. Nếu giữ nguyên kho này, đơn chứa món số 4 dù còn bán trên menu vẫn bị từ chối. Để dùng đủ 10 món, Trung có thể thay phần khởi tạo kho sản phẩm **chỉ ở chế độ demo** bằng đoạn sau.

```python
from src.product_catalog import get_sample_products

products = SampleProductRepository({
    item["product_id"]: item for item in get_sample_products()
})
```

Truyền `products` trực tiếp làm đối số đầu của `OrderService`. Kiểm tra ID 4 được chấp nhận, ID 3 và 9 bị từ chối do hết hàng. Giữ nguyên nhánh khởi tạo SQL Server.

### Khi kết nối SQL Server

Thay dòng đăng ký mặc định bằng `app.register_blueprint(make_products_blueprint(product_provider=load_products))` sau khi có hàm `load_products` đọc cùng nguồn với đơn hàng. Hàm không nhận tham số và trả danh sách các từ điển theo bảng trên. [Bộ chuẩn hóa](../src/product_catalog.py) cũng nhận các khóa `id`, `product_name`, `list_price`, `is_available`. Nguồn cần chuyển giá sang số nguyên đồng và trạng thái sang boolean trước khi trả về.

Đối chiếu mã, giá, trạng thái với bảng sản phẩm trên SQL Server thử nghiệm trước khi báo đã tích hợp. Các giá trị 10 món và hai mã hết hàng chỉ áp dụng cho bộ mẫu.
