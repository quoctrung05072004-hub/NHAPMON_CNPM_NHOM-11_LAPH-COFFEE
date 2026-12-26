# LAPH CAFE - Hệ thống quản lý gọi món tại quầy

## Giới thiệu

- Nhóm: 11
- Đề tài: Xây dựng hệ thống quản lý order tại quầy cho quán cà phê LAPH CAFE
- Mô tả: Hệ thống web hỗ trợ số hóa quy trình gọi món và thanh toán tại quầy cho quán cà phê LAPH CAFE, kết nối xuyên suốt giữa các bộ phận Thu ngân, Pha chế, Phục vụ và Quản lý. Phần mềm giải quyết các vấn đề thực tế như thất lạc ghi chú riêng của từng món (ít đường, không đá), theo dõi trạng thái pha chế theo thời gian thực và tìm kiếm vị trí khách ngồi tự do theo số thẻ. Các chức năng chính bao gồm xem thực đơn 38 món, tạo đơn nhiều món kèm ghi chú và in hóa đơn, quản lý hàng chờ pha chế, cập nhật vị trí thẻ và xác nhận giao nước, quản lý thực đơn/hết hàng và báo cáo doanh thu đối soát theo ca.
- Công nghệ: Python (Flask), HTML/CSS/JavaScript, Microsoft SQL Server (pyodbc), pytest
- Link Jira: https://quoctrung05072004.atlassian.net/jira/software/projects/LAPH11/boards/3/backlog

## Cài đặt và chạy

1. Yêu cầu: Python 3.10+ (nhóm phát triển trên Python 3.13), Microsoft SQL Server (`.\SQLEXPRESS`) và `ODBC Driver 18 for SQL Server`.
2. Cài thư viện: `python -m pip install -r requirements.txt` (cài thêm `python -m pip install -r requirements-dev.txt` để chạy kiểm thử tự động).
3. Tạo cơ sở dữ liệu: Mở SQL Server Management Studio (SSMS) kết nối `.\SQLEXPRESS`, chạy lần lượt file `LaphCafeDB_Schema.sql` và `LaphCafeDB_Seed_And_Verify.sql` (tùy chọn chạy thêm `LaphCafeDB_Customers_Addon.sql` cho bảng khách hàng thành viên). Nếu chỉ chạy chế độ demo trong bộ nhớ thì không cần tạo CSDL.
4. Chạy chương trình:
   - Chế độ kết nối SQL Server (PowerShell):
     ```powershell
     $env:LAPH_DB_SERVER = ".\SQLEXPRESS"
     $env:LAPH_DB_NAME = "LaphCafeDB"
     python app.py
     ```
   - Chế độ demo (không cần SQL Server): `python app.py`
   - Truy cập trên trình duyệt tại `http://127.0.0.1:5000/`
   - Chạy kiểm thử tự động: `python -m pytest -q`
5. Tài khoản dùng thử: Tại màn hình `/login/` (đăng nhập mô phỏng US01):
   - Thu ngân: `thungan` / `123456`
   - Pha chế: `phache` / `123456`
   - Phục vụ: `phucvu` / `123456`
   - Quản lý: `quanly` / `123456`

## Thành viên

| Mã SV | Họ và tên | GitHub | Email commit | Vai trò |
|---|---|---|---|---|
| 25S1080039 | Mai Quốc Trung | quoctrung05072004-hub | quoctrung05072004@gmail.com | Nhóm trưởng |
| 25S1080041 | Trương Đình Vũ | vu175070-laph | vu175070@gmail.com | Thành viên |
| 25S1080036 | Xa Anh Thơ | kaido-911 | xaanhtho200612@gmail.com | Thành viên |
| 25S1080006 | Hoàng Trương Ngọc Ánh | angt22588-glitch | angt22588@gmail.com | Thành viên |
| 25S1080010 | Mai Văn Cường | cuong2k7-b | maicuong2k7@gmail.com | Thành viên |
| 25S1080017 | Lê Viết Hưng | hungvietle1609-stack | hungvietle1609@gmail.com | Thành viên |

## Phân công và đóng góp

| Mã SV | Họ và tên | Nhiệm vụ chính | PR tiêu biểu | Đóng góp (%) |
|---|---|---|---|---|
| 25S1080039 | Mai Quốc Trung | Backend Order API, tích hợp SQL Server, API hủy đơn (US13), màn hình phục vụ/báo cáo/quản lý, tích hợp hệ thống và điều phối nhóm | #16, #21 | 100 |
| 25S1080041 | Trương Đình Vũ | Menu CSV 38 món, hàm tính tiền và tiền thối (order_calculator), báo cáo doanh thu và đối soát ca (report_calculator, US14, US15) kèm unit test | #17, #29 | 100 |
| 25S1080036 | Xa Anh Thơ | Thiết kế CSDL SQL Server 11 bảng (LaphCafeDB_Schema.sql), dữ liệu mẫu 38 món (LaphCafeDB_Seed_And_Verify.sql), bảng khách hàng/điểm thành viên (US05, US12, US16) và kiểm thử SQL | #6, #9, #20, #28 | 100 |
| 25S1080006 | Hoàng Trương Ngọc Ánh | Giao diện Thu ngân (src/ui/cashier), lọc danh mục, ghi chú từng món, hóa đơn in, đăng nhập demo (US01, US03) và form thêm món mới ở trang Quản lý | #19, #26, #27 | 100 |
| 25S1080010 | Mai Văn Cường | Giao diện Pha chế (giao dien/), hàng chờ đơn, lọc trạng thái, tự động làm mới và cập nhật trạng thái pha chế (US07, US08, US09) | #8, #18, #25 | 100 |
| 25S1080017 | Lê Viết Hưng | Kiến trúc hệ thống và kế hoạch kiểm thử, API Menu GET /api/products kèm SQL provider (US02), kiểm thử tự động HTTP API (US02, US10, US11) và báo cáo kiểm thử | #22, #23, #24 | 100 |

Ghi chú: Không có.

## Các màn hình chức năng (`http://127.0.0.1:5000/`)

- `/`: Trang chủ điều hướng các màn hình và API
- `/login/`: Đăng nhập mô phỏng phân vai trò (US01)
- `/cashier/`: Thu ngân (38 món, lọc danh mục, ghi chú từng món, chọn Tại quán/Mang đi, thanh toán & in hóa đơn)
- `/barista/`: Pha chế (hàng chờ đơn, lọc trạng thái, tự động làm mới & cập nhật trạng thái pha chế)
- `/service/`: Phục vụ (theo dõi đơn sẵn sàng giao, cập nhật vị trí khách, xác nhận đã giao, hủy đơn & đóng phiên thẻ)
- `/admin/`: Quản lý Menu (thêm món mới, bật/tắt hết hàng & cập nhật giá)
- `/reports/`: Báo cáo Doanh thu, lợi nhuận ước tính, Top 10 món bán chạy & đối soát theo ca (Sáng/Chiều/Tối)
