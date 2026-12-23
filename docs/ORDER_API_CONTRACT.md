# Hợp đồng API tạo đơn – LAPH CAFE (Sprint 1)

Đây là định dạng dữ liệu chung để Vũ, Thơ, Ánh, Cường, Hưng phối hợp với Trung.

## POST /api/orders

Yêu cầu JSON:

```json
{
  "card_number": "B05",
  "items": [
    {"product_id": 1, "quantity": 2, "note": "Ít đường"},
    {"product_id": 2, "quantity": 1, "note": "Không đá"}
  ]
}
```

Phản hồi dự kiến HTTP 201:

```json
{
  "order_id": 1,
  "card_number": "B05",
  "total_amount": 91000,
  "status": "CHO_PHA",
  "items": [
    {"product_id": 1, "name": "Cà phê sữa", "quantity": 2, "unit_price": 28000, "note": "Ít đường", "subtotal": 56000, "status": "CHO_PHA"},
    {"product_id": 2, "name": "Trà đào", "quantity": 1, "unit_price": 35000, "note": "Không đá", "subtotal": 35000, "status": "CHO_PHA"}
  ]
}
```

Giá ví dụ là dữ liệu thử, chưa phải giá bán thực tế. Số thẻ khách cầm không phải số bàn cố định.

## Cách ghép các phần

- **Trung:** `src/order_service.py`, `src/order_api.py` và kiểm tra nghiệp vụ.
- **Vũ:** `menu_mau.csv`, các hàm tính tiền và test; trao đổi để tránh tính tiền trùng nhau.
- **Thơ:** bảng SQL Server, đối chiếu tên cột và repository có transaction.
- **Ánh:** gửi JSON nêu trên từ giao diện thu ngân.
- **Cường:** hiển thị danh sách dòng món và ghi chú cho pha chế.
- **Hưng:** Flask app và GET /api/products; đăng ký blueprint: `app.register_blueprint(make_order_blueprint(order_service))`.

## Tình trạng

9 unit test cho phần tính đơn chạy đạt với `InMemoryOrderRepository`. Đây là repository thử nghiệm, **chưa lưu dữ liệu vào SQL Server**. Chưa kiểm thử HTTP với Flask app thực tế. Để hoàn thành chức năng, cần tích hợp các phần, kiểm tra SQL Server và chạy thử toàn bộ quy trình.
