# Quy trình đặt lịch và thanh toán sau buổi chụp

> **Đã thay thế (01/12/2026):** khách chọn thanh toán ngay hoặc sau buổi chụp; đặt cọc đã bị gỡ. Xem [hai cách thanh toán](payment-options.md).

Quyết định nghiệp vụ ngày 28/11/2026. Tài liệu này thay thế mọi yêu cầu đặt cọc, giữ chỗ chờ cọc và thu phần còn lại trong SRS v3.1, `booking-module.md` và `payment-module.md` đối với **đơn mới**. Dữ liệu và API của đơn cũ vẫn được giữ để lịch sử, hoàn tiền và đối soát hoạt động.

## Quy tắc

1. Khách chọn gói, dịch vụ thêm, giờ chụp. Server kiểm tra slot và lưu giá trọn gói vào booking. Booking chuyển thẳng sang `CONFIRMED`, phân công nhiếp ảnh gia và chiếm slot. `depositSnapshotVnd = 0`, không tạo hold, không tạo Payment tại thời điểm đặt. Khách không phải chuyển khoản trước khi chụp.
2. Nhiếp ảnh gia thực hiện `CONFIRMED → IN_PROGRESS → SHOT`. Tại `SHOT`, admin hoặc nhiếp ảnh gia **được phân công** bấm **Bật QR cho khách chuyển khoản**. Riêng lịch admin tạo tại quầy, admin có thể chọn **chuyển khoản toàn bộ ngay** và mở QR khi đơn vừa `CONFIRMED`; mặc định là thu sau buổi chụp. API tính số còn phải thu từ giá snapshot trừ các khoản đã được xác minh, tạo Payment `FINAL/PENDING` đúng một lần và trả VietQR chứa tài khoản, số tiền, mã tham chiếu duy nhất.
3. Khách thấy cùng QR trên chi tiết đơn. Quét QR không đồng nghĩa đã thanh toán. Webhook SePay đã xác thực, đúng mã và **đúng toàn bộ số tiền** mới chuyển Payment sang `SUCCEEDED`. Gửi lại webhook không ghi tiền lần hai. Sai số tiền hoặc chuyển khoản trùng đưa vào `NEEDS_REVIEW`; admin đối soát tại module Thanh toán.
4. Với đơn mới, từ `SHOT` chỉ chuyển sang `PHOTO_SELECTION` hoặc `EDITING` khi đã thu đủ giá snapshot. Không nhận ghi thanh toán thủ công cho đơn mới. Sau đó luồng chọn ảnh, hậu kỳ và bàn giao giữ nguyên.
5. Khách hủy trước giờ chụp: không có cọc, phí hủy hoặc khoản hoàn. Đơn cũ đã đặt cọc tiếp tục dùng snapshot chính sách cũ. Payment QR còn `PENDING` của đơn bị hủy chuyển `EXPIRED`; tiền báo đến sau đó là `LATE_PAID` để đối soát.
6. Local dùng sandbox để mô phỏng QR/thanh toán; production dùng SePay và tài khoản ngân hàng đã cấu hình. Không dùng sandbox như một giao dịch ngân hàng thật.

## API

| Vai trò | Phương thức | Endpoint | Kết quả |
| --- | --- | --- | --- |
| Admin | `POST` | `/api/v1/admin/payments/bookings/:bookingId/qr` | Bật/trả lại QR tại quầy khi `CONFIRMED` hoặc sau khi chụp ở `SHOT` |
| Admin | `GET` | `/api/v1/admin/payments/bookings/:bookingId/qr` | Số còn phải thu, Payment và QR hiện tại |
| Nhiếp ảnh gia được giao | `POST` | `/api/v1/staff/payments/bookings/:bookingId/qr` | Bật/trả lại QR sau khi chụp |
| Nhiếp ảnh gia được giao | `GET` | `/api/v1/staff/payments/bookings/:bookingId/qr` | Xem trạng thái và QR |
| Khách sở hữu đơn | `GET` | `/api/v1/bookings/:bookingId/payments` | Xem QR đã mở và trạng thái |

Các endpoint cọc và ghi nhận khoản cuối thủ công chỉ còn phục vụ đơn cũ có `depositSnapshotVnd > 0`. Backend giữ các trường và trạng thái cũ để không cần migration dữ liệu và không làm mất lịch sử tài chính.

## Nghiệm thu

- Hai khách đặt cùng một slot chỉ một người thành công; đơn thành công đã `CONFIRMED`, không có Payment/hold.
- Chỉ admin được mở QR sớm ở `CONFIRMED`; nhiếp ảnh gia chỉ được mở ở `SHOT` cho đơn được giao. Đơn không có giá không thể mở QR.
- Hai lần bấm mở QR cho cùng đơn trả cùng mã và số tiền; không tạo khoản chờ trùng.
- Quét QR chưa ghi doanh thu. Callback đúng số tiền ghi nhận một lần; callback sai tiền hoặc bị lặp phải đối soát.
- Không thể chuyển `SHOT → PHOTO_SELECTION/EDITING` trước khi đã thu đủ; sau thanh toán thì chuyển được nếu các điều kiện ảnh khác hợp lệ.
- Khách và nhân viên xem được trạng thái cập nhật; hủy trước giờ chụp không phát sinh phí.
