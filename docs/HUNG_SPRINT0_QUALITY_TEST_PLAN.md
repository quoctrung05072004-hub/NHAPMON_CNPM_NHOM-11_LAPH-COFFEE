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
- **Thẻ khách** trong `table_cards` định danh thẻ được phát cho khách. Bảng `card_sessions` lưu lượt sử dụng và vị trí có thể thay đổi. Khách đổi chỗ vẫn giữ số thẻ.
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
| NFR08 | Đúng nghiệp vụ | Sửa giá trong yêu cầu gửi lên và tạo nhiều dòng cùng món với ghi chú khác nhau. Máy chủ phải tính đúng tổng và giữ riêng từng ghi chú. |
| NFR09 | Dễ bảo trì | Chạy kiểm thử nghiệp vụ độc lập với SQL Server. Đối chiếu phương thức, đường dẫn, trường dữ liệu và mã HTTP với tài liệu API. |
| NFR10 | Phân biệt nguồn dữ liệu | Đối chiếu nhãn nguồn dữ liệu với cấu hình và kết quả đọc lại của từng API. Mọi màn hình dùng mẫu phải có nhãn demo. |

## 3. Danh sách kiểm thử Sprint 1

### Menu và tạo đơn

- [ ] **TC01 – Menu.** Gọi `GET /api/products`. Yêu cầu HTTP 200, `count` bằng độ dài `products`. Mỗi món có `product_id` duy nhất, `name`, `category`, `price` nguyên không âm và `available` kiểu boolean. Riêng bộ mẫu của Hưng có 10 món, chỉ ID 3 và 9 hết hàng.
- [ ] **TC02 – Đơn nhiều món.** Gửi `POST /api/orders` với hai món còn hàng. Với giá mẫu 28.000 và 35.000 đồng, số lượng lần lượt là 2 và 1, tổng dự kiến là 91.000 đồng kể cả khi trình duyệt gửi giá khác. Kiểm tra mã đơn và từng đơn giá đã lưu.
- [ ] **TC03 – Ghi chú riêng.** Đặt cùng một món hai lần với ghi chú “ít đường” và “không đá”. Thêm một dòng không có ghi chú. Đọc lại từng dòng và đối chiếu với màn hình pha chế.
- [ ] **TC04 – Số lượng sai.** Lần lượt gửi 0, số âm, `true` và chuỗi không phải số. Mỗi yêu cầu phải bị từ chối và không tạo đơn.
- [ ] **TC05 – Món không bán được.** Thử mã không tồn tại và món đã hết hàng. Máy chủ phải từ chối cả đơn kể cả khi các dòng khác hợp lệ.

### Thẻ khách và giao dịch

- [ ] **TC06 – Cấp thẻ.** Cho hai lượt khách khác nhau đồng thời xin cùng một thẻ. Chỉ một lượt được cấp. Sau khi kết thúc phiên, thẻ có thể được cấp lại. Nhóm cần thống nhất quy tắc gọi thêm món trong cùng phiên.
- [ ] **TC07 – Hoàn tác giao dịch.** Trên SQL Server thử nghiệm, ghi lại trạng thái ban đầu rồi gây lỗi khi ghi dòng thứ hai. Dùng kết nối khác kiểm tra `orders`, `order_items`, `order_status_history` và `card_sessions`. Không được còn dữ liệu mới của giao dịch lỗi hoặc làm thay đổi phiên cũ.
- [ ] **TC08 – Thanh toán mô phỏng.** Thử tiền mặt và chuyển khoản giả lập. Đối chiếu phương thức và số tiền, không phát sinh giao dịch ngân hàng thật.

### Pha chế, phục vụ và phân quyền

- [ ] **TC09 – Hàng chờ.** Khi áp dụng quy tắc chỉ pha đơn đã thanh toán, kiểm tra đơn chưa trả tiền bị ẩn và xuất hiện đúng một lần sau khi xác nhận.
- [ ] **TC10 – Pha chế.** Đối chiếu số thẻ, món, số lượng và ghi chú. Chuyển trạng thái một dòng và kiểm tra các dòng còn lại giữ nguyên.
- [ ] **TC11 – Phục vụ.** Chỉ hiển thị món đã pha xong. Đổi vị trí của khách và kiểm tra số thẻ giữ nguyên.
- [ ] **TC12 – Kết thúc đơn.** Thử hoàn tất khi còn món chưa giao. Chỉ cho hoàn tất sau khi giao đủ và lưu người giao cùng thời điểm.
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
