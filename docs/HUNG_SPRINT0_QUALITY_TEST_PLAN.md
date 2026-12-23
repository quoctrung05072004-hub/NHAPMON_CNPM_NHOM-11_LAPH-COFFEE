# S0-06 – Kiến trúc và kế hoạch kiểm thử LAPH CAFE

**Lê Viết Hưng · Sprint 0 · LAPH11-22 · [Issue #15](https://github.com/quoctrung05072004-hub/NHAPMON_CNPM_NHOM-11_LAPH-COFFEE/issues/15)**

Tài liệu này đề xuất cách kiểm thử các luồng trong [Product Backlog](PRODUCT_BACKLOG.md) dựa trên [kiến trúc chung](ARCHITECTURE.md). Nhóm cần duyệt các tiêu chí trước khi áp dụng. Các ô kiểm thử dưới đây để trống cho đến khi có minh chứng trên đúng phiên bản và môi trường.

## 1. Kiến trúc đề xuất cho bản demo trên một máy tính

Thu ngân chọn món, ghi chú riêng từng dòng và cấp thẻ cho lượt khách. Sau khi thu ngân xác nhận thanh toán mô phỏng, pha chế nhận đơn và cập nhật từng món. Nhân viên phục vụ theo dõi vị trí khách, xác nhận giao đủ món và kết thúc lượt dùng thẻ.

```mermaid
flowchart TD
    U["Giao diện web"] --> A["Flask API"]
    A --> S["Kiểm tra quyền và xử lý nghiệp vụ"]
    S --> R["Lớp truy cập dữ liệu"]
    R --> D["Bộ nhớ khi chạy demo"]
    R --> Q[("SQL Server khi chạy tích hợp")]
```

- **Giao diện web** dùng HTML, CSS và JavaScript. Mỗi vai trò có màn hình riêng. Giao diện cần cho biết nguồn dữ liệu đang dùng.
- **Flask** đăng ký các Blueprint menu và đơn hàng trong cùng ứng dụng. API kiểm tra dữ liệu đầu vào và quyền thao tác trước khi gọi lớp nghiệp vụ.
- **Lớp nghiệp vụ** lấy giá và trạng thái bán từ nguồn tin cậy. Mỗi dòng trong `order_items` giữ đơn giá tại thời điểm bán (`unit_price`), số lượng, ghi chú và trạng thái riêng.
- **Thẻ khách** trong `table_cards` định danh thẻ được phát cho khách. Mỗi thẻ có tối đa một phiên mở trong `card_sessions`. Một phiên có thể có nhiều đơn. Khách đổi chỗ vẫn giữ số thẻ.
- **Lớp truy cập dữ liệu** tách nguồn mẫu khỏi SQL Server. Cấu hình kết nối qua biến môi trường. Khi đã chọn SQL Server, lỗi kết nối phải được báo cho người dùng và không được tự động chuyển sang dữ liệu mẫu.

### Phạm vi kiểm chứng theo nguồn dữ liệu

| Môi trường | Cần kiểm tra | Giới hạn của minh chứng |
|---|---|---|
| Demo trong bộ nhớ | Ghi rõ nguồn mẫu trên màn hình. Kiểm tra cấu trúc JSON, giá, ghi chú và phản hồi khi nhập sai. | Dữ liệu có thể mất khi khởi động lại. |
| Kiểm thử với đối tượng giả lập | Mô phỏng lỗi ghi dòng món và kiểm tra lời gọi `rollback()`. | Cần chạy lại trên SQL Server để xác nhận trạng thái các bảng. |
| SQL Server thử nghiệm | Đối chiếu menu với dữ liệu trong cơ sở dữ liệu. Đọc lại đơn qua kết nối độc lập sau khi khởi động lại Flask. | Ghi phiên bản lược đồ, bộ dữ liệu, cấu hình trình điều khiển và kết quả truy vấn đã loại thông tin nhạy cảm. |

Ghi nguồn của **từng API**. Nếu đơn hàng đã dùng SQL Server nhưng menu vẫn dùng danh mục mẫu, ghi rõ cả hai nguồn trong báo cáo.

## 2. Mười tiêu chí chất lượng đề xuất

| Mã | Yêu cầu | Cách kiểm chứng |
|---|---|---|
| NFR01 | Dễ sử dụng | Thử chọn món, ghi chú và xác nhận giao ở chiều rộng 375 px và 1366 px. Các nút chính phải nhìn thấy và dùng được, không tràn ngang. |
| NFR02 | Hiệu năng | Gọi mỗi API đọc menu và danh sách đơn ít nhất 20 lần trên máy demo. Ghi cấu hình, số bản ghi, nguồn dữ liệu và thời gian từng lần. Mục tiêu đề xuất là p95 dưới 2 giây cho từng API. |
| NFR03 | Toàn vẹn dữ liệu | Ghi đơn, dòng món và lịch sử trong cùng giao dịch. Khi một bước lỗi, không còn bản ghi dở dang. |
| NFR04 | Xử lý đồng thời | Cho hai lượt khách cùng yêu cầu một thẻ trống. Tại mọi thời điểm chỉ được có tối đa một phiên đang mở cho thẻ đó. |
| NFR05 | Bảo mật | Kiểm tra quyền ở máy chủ, băm mật khẩu, dùng truy vấn có tham số và loại bí mật cùng tệp `.env` khỏi Git. |
| NFR06 | Xử lý sự cố | Ngắt kết nối SQL trong môi trường thử nghiệm. API phải báo lỗi có kiểm soát, không để lộ chuỗi kết nối hoặc chi tiết ngoại lệ. |
| NFR07 | Truy vết | Đối chiếu người thực hiện và thời điểm thay đổi thanh toán, vị trí, trạng thái món và đơn. |
| NFR08 | Đúng nghiệp vụ | Kiểm tra trình duyệt không gửi giá và máy chủ lấy đơn giá từ cơ sở dữ liệu khi chạy SQL. Thử nhiều dòng cùng món và đối chiếu ghi chú riêng. |
| NFR09 | Dễ bảo trì | Chạy kiểm thử nghiệp vụ độc lập với SQL Server. Đối chiếu phương thức, đường dẫn, trường dữ liệu và mã HTTP với tài liệu API. |
| NFR10 | Phân biệt nguồn dữ liệu | Đối chiếu nhãn nguồn dữ liệu với cấu hình và kết quả đọc lại của từng API. Mọi màn hình dùng mẫu phải có nhãn demo. |

## 3. Danh sách kiểm thử Sprint 1

### Menu và tạo đơn

- [ ] **TC01 – Menu.** Gọi `GET /api/products`. Kiểm tra HTTP 200, `count = 38`, mảng `products` có đủ ID 1–38 và 9 danh mục. Đối chiếu `product_id`, `name`, `category`, `price` và `available`. Chỉ Cold Brew Dứa (21) và Cacao Cốt Dừa (38) được đặt hết hàng trong bộ kiểm thử. Khi kết nối SQL lỗi, yêu cầu HTTP 503 và JSON báo lỗi.
- [ ] **TC02 – Đơn B05.** Gửi `POST /api/orders` với thẻ `B05`, phương thức `CASH`, hai Cà Phê Muối (ID 1, 28.000 đồng mỗi ly, “Ít đường”) và một Hồng Trà Đào Thạch Đào (ID 32, 45.000 đồng, “Không đá”). Trình duyệt không gửi giá. Máy chủ lấy giá từ nguồn dữ liệu và tính tổng 101.000 đồng.
- [ ] **TC03 – Ghi chú riêng.** Đặt cùng một món hai lần với ghi chú “ít đường” và “không đá”. Thêm một dòng không có ghi chú. Đọc lại từng dòng và đối chiếu với màn hình pha chế.
- [ ] **TC04 – Mã món và số lượng.** Cả `product_id` và `quantity` phải là số nguyên dương. Thử lần lượt 0, số âm, `true`, số thập phân và chuỗi `"1"` ở từng trường. Mỗi yêu cầu phải bị từ chối và không tạo đơn.
- [ ] **TC05 – Món không bán được.** Thử mã không tồn tại và món đã hết hàng. Máy chủ phải từ chối cả đơn kể cả khi các dòng khác hợp lệ.

### Thẻ khách và giao dịch

- [ ] **TC06 – Phiên thẻ.** Gọi thêm món bằng B05 khi đơn trước chưa xong. Hai đơn có mã riêng và cùng dùng một phiên đang mở. Thử hai yêu cầu đồng thời và kiểm tra mỗi thẻ có tối đa một phiên với `ended_at IS NULL`. Sau khi đóng phiên qua `POST /api/sessions/B05/close`, lượt khách tiếp theo phải dùng phiên mới.
- [ ] **TC07 – Hoàn tác giao dịch.** Trên SQL Server thử nghiệm, ghi lại trạng thái ban đầu rồi gây lỗi khi ghi dòng thứ hai. Dùng kết nối khác kiểm tra `orders`, `order_items`, `order_status_history` và `card_sessions`. Không được còn dữ liệu mới của giao dịch lỗi hoặc làm thay đổi phiên cũ.
- [ ] **TC08 – Thanh toán mô phỏng.** Thử lần lượt tiền mặt (`CASH`), chuyển khoản (`TRANSFER`) và thẻ (`CARD`). Đối chiếu phương thức, số tiền và kiểm tra hệ thống từ chối mã khác. Không phát sinh giao dịch ngân hàng thật.

### Pha chế, phục vụ và phân quyền

- [ ] **TC09 – Hàng chờ.** Khi áp dụng quy tắc chỉ pha đơn đã thanh toán, kiểm tra đơn chưa trả tiền bị ẩn và xuất hiện đúng một lần sau khi xác nhận.
- [ ] **TC10 – Pha chế.** Đọc số thẻ, món, số lượng và ghi chú từ `GET /api/orders`. Gọi `PATCH /api/orders/<order_id>/status` để chuyển từ `CHO_PHA` sang `DANG_PHA` rồi `DA_PHA`. Đối chiếu trạng thái và ghi chú từng món.
- [ ] **TC11 – Phục vụ.** Chỉ hiển thị món đã pha xong. Gọi `PATCH /api/sessions/B05/location` với vị trí “Bàn 3 - Tầng 1”. Kiểm tra `current_location` thay đổi và số thẻ vẫn là B05.
- [ ] **TC12 – Giao món và hủy đơn.** Chỉ chuyển sang `DA_GIAO` sau khi giao đủ. Kiểm tra `DA_HUY` cho đơn hủy theo quy trình được nhóm duyệt. Từ chối trạng thái ngoài năm mã quy định.
- [ ] **TC13 – Phân quyền.** Dùng tài khoản thu ngân gọi trực tiếp API quản lý và cập nhật trạng thái pha chế. Yêu cầu bị từ chối và dữ liệu giữ nguyên.
- [ ] **TC14 – Dữ liệu lỗi.** Thử thiếu trường, JSON hỏng và ghi chú chứa ký tự đặc biệt. Kiểm tra phản hồi lỗi, truy vấn có tham số và cách hiển thị ghi chú dưới dạng văn bản.
- [ ] **TC15 – Giao diện.** Thử quy trình từ chọn món đến giao món ở 375 px và 1366 px. Ghi nhận nút bị che hoặc nội dung tràn ngang nếu có.

## 4. Rủi ro và cách giảm thiểu

| Rủi ro | Mức độ | Biện pháp đề xuất |
|---|---|---|
| Menu hiển thị món mà API tạo đơn chưa nhận | Cao | Dùng chung nguồn sản phẩm. Đối chiếu mã, giá và trạng thái từng món trước khi trình diễn. |
| Tên cột SQL lệch với API | Cao | Chốt ánh xạ trường và kiểm thử trên cùng phiên bản lược đồ. |
| Các nhánh cùng sửa tệp phụ thuộc hoặc đăng ký trùng đường dẫn | Cao | So sánh tệp phụ thuộc, kiểm tra bảng định tuyến Flask và chạy lại toàn bộ kiểm thử sau khi ghép thử. |
| Máy demo thiếu SQL Server hoặc trình điều khiển ODBC | Cao | Kiểm tra kết nối và dữ liệu thử trước buổi demo. Chuẩn bị chế độ mẫu có nhãn rõ ràng. |
| Tranh chấp thẻ khi tạo đơn | Cao | Kiểm thử bằng hai kết nối và đặt ràng buộc cho phiên đang mở. |
| Chưa thống nhất chính sách hủy đơn, hoàn tiền | Trung bình | Giữ US13 ngoài phạm vi bản đầu cho đến khi quán xác nhận. |

## 5. Điều kiện nghiệm thu và minh chứng

- [ ] Nhóm trưởng và thành viên rà soát kiến trúc, 10 tiêu chí, 15 ca kiểm thử và các rủi ro.
- [ ] Xác nhận tài khoản GitHub, quyền truy cập Jira và các quyết định còn mở với nhóm.
- [ ] Khi chạy từng ca, lưu mã ca, mã commit, môi trường, nguồn dữ liệu, thao tác, kết quả mong đợi, kết quả thực tế và liên kết tới log hoặc ảnh.
- [ ] Chỉ đánh dấu đạt cho ca đã chạy đúng môi trường. Các ca cần SQL Server thật phải có minh chứng truy vấn và trạng thái dữ liệu trước, sau giao dịch.
