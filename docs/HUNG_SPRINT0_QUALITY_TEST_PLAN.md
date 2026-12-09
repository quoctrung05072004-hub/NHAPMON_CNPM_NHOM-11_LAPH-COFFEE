# S0-06 — Kiến trúc, yêu cầu phi chức năng và kế hoạch kiểm thử

**Dự án:** LAPH CAFE · **Người phụ trách theo phân công:** Lê Viết Hưng (rà soát kỹ thuật hỗ trợ)  
**Phạm vi:** Tài liệu chuẩn bị Sprint 0; không coi đây là bằng chứng các chức năng đã lập trình hoặc đã chạy với SQL Server thật.

## 1. Kiến trúc cho bản demo trên một laptop

- **Giao diện:** HTML/CSS/JavaScript, có thể dùng Bootstrap; các màn hình thu ngân, pha chế, phục vụ và quản lý gọi API Flask bằng HTTP.
- **Backend:** Flask quản lý routing, xác thực/phân quyền, kiểm tra đầu vào, xử lý nghiệp vụ và trả lỗi nhất quán. Chia lớp route → service → repository để thuận tiện unit test.
- **Dữ liệu:** Microsoft SQL Server qua pyodbc/SQLAlchemy; lưu tại cùng máy demo hoặc SQL Server được kết nối qua mạng. Thiết lập connection string trong biến môi trường, không hardcode tài khoản.
- **Demo mode:** Có thể dùng dữ liệu bộ nhớ để trình diễn giao diện trong trường hợp chưa có SQL Server, nhưng phải gắn nhãn **dữ liệu mẫu/không lưu bền vững**. Không báo là đã tích hợp SQL khi chưa kiểm chứng.
- **Luồng chính:** Thu ngân chọn món và ghi chú từng dòng → tạo đơn với số thẻ đang rảnh → xác nhận thanh toán giả lập → pha chế xem danh sách đơn đã thanh toán, cập nhật trạng thái từng món → phục vụ cập nhật vị trí (nếu có), xác nhận giao món → hoàn tất đơn.
- **Quản trị dữ liệu:** Mỗi order item lưu `unit_price` tại thời điểm bán, `note`, `quantity`, `status`; `table_cards` không tương đương `table_number`. `card_sessions` chứa phiên sử dụng thẻ và thông tin vị trí tùy chọn.

```mermaid
flowchart LR
  U[Thu ngân / Pha chế / Phục vụ / Quản lý] --> W[Giao diện web]
  W --> A[Flask REST API]
  A --> S[Services: nghiệp vụ + phân quyền]
  S --> R[Repositories]
  R --> DB[(SQL Server)]
```

## 2. Yêu cầu phi chức năng (đề xuất kiểm chứng)

| ID | Yêu cầu | Cách kiểm chứng / tiêu chí đề xuất |
|---|---|---|
| NFR01 | Dễ sử dụng | Màn hình order, pha chế, phục vụ hoạt động trên laptop và điện thoại; văn bản và nút đủ đọc, không tràn ngang ở 375 px. |
| NFR02 | Hiệu năng demo | Đo ít nhất 20 lần thao tác GET menu / GET orders trên laptop demo; mục tiêu p95 < 2 giây với dữ liệu nhỏ. Ghi rõ cấu hình và điều kiện đo. |
| NFR03 | Toàn vẹn dữ liệu | Tạo đơn và các dòng món trong cùng transaction; lỗi giữa chừng rollback, không tạo đơn dang dở. |
| NFR04 | Đồng thời | Không cho phép hai phiên khách hoạt động cùng chiếm một thẻ số; kiểm thử hai request tranh chấp. |
| NFR05 | Bảo mật | Không lưu mật khẩu dạng rõ; kiểm tra quyền phía server; dùng truy vấn tham số; không commit bí mật hoặc file .env. |
| NFR06 | Khả dụng | Khi SQL Server lỗi, API trả lỗi có kiểm soát, không lộ connection string hoặc stack trace cho người dùng. |
| NFR07 | Truy vết | Lưu người thực hiện và thời điểm các thay đổi thanh toán, vị trí, trạng thái món/đơn. |
| NFR08 | Đúng nghiệp vụ | Tổng tiền được tính từ đơn giá tin cậy ở backend, không dùng giá do client gửi; ghi chú từng món luôn gắn đúng dòng. |
| NFR09 | Dễ bảo trì | Unit test tách service khỏi database; tài liệu API mô tả request, response, mã lỗi và cách chạy local. |
| NFR10 | Phân biệt dữ liệu thật và demo | Khi dùng fallback, hiển thị nhãn demo; không tuyên bố dữ liệu được lưu SQL Server. |

**Lưu ý:** Đây là các chỉ tiêu đề xuất để nhóm chốt; chưa phải số đo hiệu năng hoặc kết quả kiểm thử đã đạt.

## 3. Checklist kiểm thử Sprint 1

- [ ] TC01 — Xem menu: tên, danh mục, giá và tình trạng còn/hết hàng đúng.
- [ ] TC02 — Tạo đơn có ít nhất 2 món; số lượng nguyên dương; backend tính tổng tiền đúng.
- [ ] TC03 — Ghi chú `ít đường` ở món A và `không đá` ở món B, đọc lại qua API vẫn đúng từng dòng.
- [ ] TC04 — Từ chối số lượng 0, âm, bool, chuỗi không phải số; không lưu đơn.
- [ ] TC05 — Từ chối sản phẩm hết hàng hoặc mã sản phẩm không tồn tại.
- [ ] TC06 — Thẻ đang sử dụng không được cấp đồng thời cho lượt thứ hai; thẻ không gắn cố định số bàn.
- [ ] TC07 — Lỗi SQL giữa transaction phải rollback toàn bộ `orders`, `order_items` và lịch sử trạng thái.
- [ ] TC08 — Ghi nhận thanh toán mô phỏng tiền mặt/chuyển khoản, đúng số tiền, không phát sinh giao dịch ngân hàng thật.
- [ ] TC09 — Đơn chưa thanh toán không xuất hiện trong hàng đợi chỉ dành cho đơn đã thanh toán.
- [ ] TC10 — Pha chế đọc số thẻ, món, ghi chú và cập nhật trạng thái từng món hợp lệ.
- [ ] TC11 — Phục vụ chỉ thấy món đã pha xong; có thể thay đổi vị trí khách mà không đổi số thẻ.
- [ ] TC12 — Không cho hoàn tất đơn nếu vẫn có món chưa giao; lưu người và thời điểm giao.
- [ ] TC13 — Tài khoản thu ngân không gọi được API quản lý hoặc cập nhật trạng thái pha chế.
- [ ] TC14 — Thử payload thiếu trường, JSON hỏng, SQL injection, HTML injection: phải từ chối/escape đúng, không lộ nội bộ.
- [ ] TC15 — Dùng trình duyệt ở 375 px và 1366 px; không tràn bố cục; các nút chính thao tác được.

## 4. Rủi ro và cách giảm thiểu

| Rủi ro | Mức độ | Giảm thiểu |
|---|---|---|
| Schema SQL trong PR riêng lệch với API | Cao | Chốt tên bảng/cột và kiểm thử integration trên cùng branch trước merge. |
| Nhiều PR chưa được ghép vào main | Cao | Review từng PR, thống nhất thứ tự merge; không tự khẳng định hoàn tất. |
| Máy demo thiếu SQL Server/ODBC driver | Cao | Kiểm tra phiên bản driver, cấu hình kết nối, file schema và dữ liệu seed trước ngày demo. |
| Màn hình chạy dữ liệu giả mà tưởng dữ liệu thật | Trung bình | Hiển thị demo mode và thực hiện kiểm tra đọc-lại đơn từ SQL Server. |
| Tranh chấp thẻ số khi tạo đơn đồng thời | Cao | Transaction và ràng buộc DB; integration test hai phiên. |
| Thiếu thông tin huỷ/hoàn tiền | Trung bình | Giữ US13 ngoài MVP đến khi quán xác nhận chính sách. |

## 5. Điều kiện để đánh dấu công việc Done

- [x] Có bản đề xuất kiến trúc trên một laptop.
- [x] Có danh sách yêu cầu phi chức năng có tiêu chí kiểm chứng.
- [x] Có checklist kiểm thử và rủi ro Sprint 1.
- [ ] Nhóm trưởng và các thành viên review/xác nhận tài liệu.
- [ ] Xác nhận tài khoản GitHub và quyền truy cập Jira theo yêu cầu Sprint 0.
- [ ] Chạy kiểm thử SQL Server/Flask trên môi trường thật và lưu minh chứng (thuộc Sprint sau; không đánh dấu đạt khi chưa chạy).

Tài liệu này là bản nháp để nhóm review; không thay thế việc xác nhận của thành viên hoặc kết quả kiểm thử thực tế.
