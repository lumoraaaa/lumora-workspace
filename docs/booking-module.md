# Đặt lịch khách hàng

Module này triển khai phần đặt lịch cơ bản theo FR-BOOK-01/02 và AT-03 của SRS v3.1. Khách đăng nhập với role `CUSTOMER` chọn gói công khai, ngày, khung giờ, địa điểm và ghi chú trên `/booking`. Trang `/account/bookings` hiển thị đơn của chính họ, còn `/account/bookings/:id` hiển thị chi tiết, giá/chính sách đã chốt và lịch sử trạng thái. Khi đơn đang `PENDING_DEPOSIT`, khách có thể hủy với lý do; hệ thống nhả giữ chỗ ngay.

## API

| Phương thức | Đường dẫn | Mô tả |
| --- | --- | --- |
| `GET` | `/api/v1/availability?packageId=<uuid>&date=YYYY-MM-DD` | Xem giờ trống; loại lượt giữ chỗ còn hiệu lực |
| `POST` | `/api/v1/bookings` | Tạo đơn và giữ chỗ 15 phút |
| `GET` | `/api/v1/me/bookings?page=1&perPage=10` | Xem đơn của khách hiện tại |
| `GET` | `/api/v1/bookings/:id` | Xem chi tiết đơn của khách hiện tại |
| `POST` | `/api/v1/bookings/:id/cancel` | Hủy đơn đang chờ cọc, yêu cầu `reason` |

`POST /bookings` nhận `packageId`, `startAt` (ISO 8601), `location`, `note` tùy chọn và `idempotencyKey` dài 8–100 ký tự. Gửi lại cùng khóa và cùng payload trả cùng đơn. Gửi khóa cũ với nội dung khác trả `409`. `SLOT_TAKEN` cũng trả `409`; client tải lại lịch trống. Backend không nhận giá từ client.

## Quy tắc và dữ liệu

- Chỉ dùng gói `PUBLISHED` thuộc danh mục đang hoạt động. Thời gian bắt đầu nằm trong tương lai, căn mốc 30 phút, nằm trong giờ studio và ca làm việc của nhiếp ảnh gia còn hoạt động.
- Tài nguyên giữ chỗ hiện là `PHOTOGRAPHER:<id>`. Giao tác khóa theo nhiếp ảnh gia, kiểm tra khoảng bận, buổi chụp và hold; PostgreSQL GiST exclusion constraint chống hai hold hiệu lực chồng nhau. `bookingBufferMinutes` được áp dụng khi giữ chỗ.
- Đơn lưu snapshot tên gói, giá, tiền cọc, thời lượng, số ảnh, tỷ lệ cọc và chính sách studio. Sửa giá gói sau đó không làm đổi đơn cũ.
- Hold hết hạn sau 15 phút thì đơn chuyển `EXPIRED`, ghi lịch sử và nhả tài nguyên. Một tác vụ chạy mỗi 30 giây; các API đọc/ghi đơn cũng xử lý lượt đến hạn.
- Nhiếp ảnh gia chưa thấy đơn chờ cọc trong khu vực công việc. Admin vẫn xem được và nếu hủy đơn chờ cọc, hold cũng được nhả.

## Chạy và kiểm tra

Áp dụng migration theo quy trình local: `pnpm db:migrate`. Cần một nhiếp ảnh gia active có ca làm việc, studio có giờ mở cửa phù hợp và ít nhất một gói công khai. Dùng `pnpm test` và `pnpm test:e2e` trong `backend/`; e2e kiểm tra trùng lịch, idempotency, phân quyền, snapshot, hết hạn và hủy giữ chỗ.

## Phần còn lại của SRS

Chưa có thanh toán cọc trực tuyến, add-on cho gói, đổi lịch và tự động xác nhận sau cọc. Giao diện báo rõ trạng thái này, không hiển thị nút thanh toán giả. Tài nguyên phòng chụp và quy tắc chọn nhiếp ảnh gia cần được chốt theo OI-05/OI-07 trước khi mở rộng mô hình giữ chỗ.
