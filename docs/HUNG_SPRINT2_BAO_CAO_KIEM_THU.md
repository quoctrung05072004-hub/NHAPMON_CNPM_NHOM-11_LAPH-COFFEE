# LAPH CAFE · Báo cáo kiểm thử Sprint 2

**Nhóm 11 · Lê Viết Hưng ([hungvietle1609-stack](https://github.com/hungvietle1609-stack)) · 24/12/2026, giờ Việt Nam**

**101/104 bài pytest đạt.** Ba ca thất bại đã được đánh dấu `xfail(strict=True)` và chạy lại với `--runxfail`. US11 chưa đủ điều kiện nghiệm thu vì API vẫn cho phép giao đơn chưa pha. Hai API PATCH cũng chưa xử lý đúng khi nhận một mảng JSON.

Phạm vi gồm [US02](https://quoctrung05072004.atlassian.net/browse/LAPH11-2), [US10](https://quoctrung05072004.atlassian.net/browse/LAPH11-10) và [US11](https://quoctrung05072004.atlassian.net/browse/LAPH11-11). [LAPH11-28](https://quoctrung05072004.atlassian.net/browse/LAPH11-28) là công việc API menu từ Sprint 1 được kiểm thử lại.

## 1. Kết quả chạy

| Phạm vi | Lệnh | Kết quả |
|---|---|---|
| main trước khi thêm test, chạy riêng trên [d44c6ab](https://github.com/quoctrung05072004-hub/NHAPMON_CNPM_NHOM-11_LAPH-COFFEE/commit/d44c6ab) và [73e6665](https://github.com/quoctrung05072004-hub/NHAPMON_CNPM_NHOM-11_LAPH-COFFEE/commit/73e6665) | `python -m pytest -q` | Mỗi lần 52 passed, 3 subtests passed |
| [Menu](../test/test_product_api.py), nằm trong 52 bài gốc | `python -m pytest -q test/test_product_api.py` | 24 passed |
| [Bộ test mới tại bf2a707](https://github.com/quoctrung05072004-hub/NHAPMON_CNPM_NHOM-11_LAPH-COFFEE/blob/bf2a707de6d57d9e19fa6a4e773a98864088f1d8/test/test_order_api_endpoints.py) | `python -m pytest -q test/test_order_api_endpoints.py -rx` | 49 passed, 3 xfailed |
| Toàn dự án trên `feature/hung-sprint2-tests` | `python -m pytest -q` | 101 passed, 3 xfailed, 3 subtests passed |
| Toàn dự án khi bỏ hiệu lực xfail | `python -m pytest -q --runxfail --tb=no` | 3 failed, 101 passed, 3 subtests passed |

Tổng đạt bằng 52 bài gốc cộng 49 bài mới. Ba subtest nằm trong bài kiểm tra giá của bộ gốc. Các kiểm tra bổ sung bằng JavaScript và ứng dụng demo được ghi riêng dưới đây. Xem [kết quả TC01–TC15](HUNG_SPRINT0_QUALITY_TEST_PLAN.md#6-kết-quả-sprint-2).

## 2. Môi trường và dữ liệu

- Debian GNU/Linux 13, Python 3.12.16, Flask 3.1.3, Werkzeug 3.1.9, pytest 9.2.0, pyodbc 5.5.0. Môi trường ảo dùng các gói có sẵn. Kiểm tra bổ sung dùng Node.js 24.24.0.
- [requirements.txt](../requirements.txt) khai báo `Flask>=3.1,<4` và `pyodbc>=5,<6`. [requirements-dev.txt](../requirements-dev.txt) đã bao gồm tệp này và `pytest>=8,<10`. Cả hai lệnh `pip install --no-index --dry-run` với từng tệp đều thành công. `python -m pip check` trả `No broken requirements found.`
- Flask `test_client` đăng ký Blueprint thật. Menu và đơn dùng cùng danh mục mẫu 38 món. Mỗi ca tạo một `InMemoryOrderRepository` mới. Các nhánh lỗi kho và thiếu phiên dùng đối tượng giả lập. Không kết nối SQL Server.

## 3. Phạm vi đã kiểm tra

| Luồng | Quan sát |
|---|---|
| US02 · Menu và tạo đơn | GET menu trả 38 món thuộc 9 danh mục. POST B05 trả 201, tổng 2 × 28.000 + 45.000 = 101.000 đồng. Món hết hàng và mã lạ làm cả đơn bị từ chối. Tìm theo tên và lọc danh mục đúng với ba ví dụ Cà Phê Muối, Cold Brew Dứa và Cacao Cốt Dừa. Hai nút thêm món hết hàng bị vô hiệu hóa trong DOM mô phỏng. |
| GET đơn và PATCH trạng thái | Hàng chờ lấy 100 đơn mới nhất. Từ `CHO_PHA` sang `DANG_PHA` rồi `DA_PHA`, các dòng giữ ghi chú và đơn đã pha rời hàng chờ. Mã sai trả 400, đơn không tồn tại trả 404. |
| US10 · PATCH vị trí | Đơn được tạo khi chưa có vị trí. Đổi bàn không đổi số thẻ, không ảnh hưởng thẻ khác. Đọc lại đúng vị trí. Kho demo chỉ lưu vị trí theo số thẻ, thiếu người và thời điểm cập nhật. |
| US11 · POST đóng phiên | Khi giao đúng trình tự, hai dòng chuyển sang `DA_GIAO`. Đóng B05 trả 200, xóa vị trí B05 và giữ vị trí B07. Kho demo không lưu người và thời điểm xác nhận giao. |

## 4. Lỗi và cách tái hiện

### Ba ca pytest còn lỗi

| Ca | Thao tác và mong đợi | Thực tế trên 73e6665 |
|---|---|---|
| US11 · `test_us11_reject_delivery_before_preparation` | Tạo đơn hai dòng, PATCH ngay `{"status":"DA_GIAO"}`. Cần từ chối và giữ đơn ở `CHO_PHA`. | **FAIL** HTTP 200, cả hai dòng thành `DA_GIAO` và đơn biến mất khỏi hàng chờ. |
| TC14 · `test_patch_rejects_json_array` cho trạng thái | PATCH `/api/orders/1/status` với `["x"]`. Cần trả 400 JSON. | **FAIL** `AttributeError` tại [order_api.py dòng 37](../src/order_api.py#L37). |
| TC14 · `test_patch_rejects_json_array` cho vị trí | PATCH `/api/sessions/B05/location` với `["x"]`. Cần trả 400 JSON. | **FAIL** `AttributeError` tại [order_api.py dòng 56](../src/order_api.py#L56). |

Ở hai ca TC14, Flask chuyển ngoại lệ ra ngoài khi bật `TESTING`. Chạy lại qua `app.py` ở chế độ demo mặc định cho HTTP 500 HTML ở cả hai đường dẫn. Nhóm backend cần kiểm tra kiểu dữ liệu trước khi gọi `.get()` và kiểm tra điều kiện giao đủ món trước khi cập nhật. Khi sửa xong, chạy lại và bỏ dấu xfail tương ứng. Với `strict=True`, ca bất ngờ đạt sẽ báo XPASS(strict) để nhóm rà soát.

### Kiểm tra bổ sung ngoài pytest

- **Đã sửa trên main** trong [d44c6ab](https://github.com/quoctrung05072004-hub/NHAPMON_CNPM_NHOM-11_LAPH-COFFEE/commit/d44c6ab). Hàm `updateOrderStatus` đã được đưa ra ngoài `loadOrders`. Chạy mã Pha chế bằng Node.js với DOM mô phỏng, kích hoạt “Bắt đầu pha” và “Đã pha xong” trên cùng một đơn. Hai PATCH trả 200, mỗi lần đều có GET tải lại và đơn đã pha rời hàng chờ.
- **FAIL khi đóng sớm trong demo.** Tạo đơn B07, đặt “Bàn 3” rồi POST `/api/sessions/B07/close` khi đơn còn `CHO_PHA`. API trả 200 và xóa vị trí nhưng đơn vẫn còn trong hàng chờ. Cần kiểm tra đơn chưa giao trước khi đóng phiên.
- **Trang Phục vụ đã mở được, danh sách demo còn lỗi.** Trên `d44c6ab`, cả `/service/` và `/api/service/orders` trả 404. Trên `73e6665`, trang đã trả 200 nhưng yêu cầu tải danh sách vẫn trả 404 trong demo. [app.py](../app.py) chỉ đăng ký API mở rộng khi có cấu hình SQL Server. Chưa thể đối chiếu danh sách phục vụ sau giao.
- **Giới hạn kho demo.** Đổi vị trí B99 hoặc đóng B98 khi chưa có phiên vẫn trả 200. Ca 404 trong bộ test chỉ xác minh phản hồi HTTP khi kho trả `None`. Chưa kiểm tra phiên thật, lịch sử, đồng thời, phân quyền hoặc bố cục trình duyệt 375/1366 px.

Nhánh này chỉ bổ sung kiểm thử và tài liệu. Các lỗi còn mở cần được xử lý trong mã ứng dụng rồi kiểm thử lại.

## 5. Chạy lại bằng PowerShell tại thư mục gốc

```powershell
py -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements-dev.txt
& $py -m pip check
& $py -m pytest -q
& $py -m pytest -q test/test_order_api_endpoints.py -rx
```

Lệnh sau tái hiện ba lỗi và trả mã thoát 1 trên phiên bản đã kiểm thử.

```powershell
& $py -m pytest -q --runxfail --tb=short test/test_order_api_endpoints.py
```
