# PaymentModule — thanh toán và đối soát

Module này triển khai luồng cọc/đối soát theo FR-PAY-01–03 trong SRS v3.1. Tích hợp thanh toán hiện là **sandbox local**, chỉ dùng để phát triển và kiểm thử. Không có tiền thật được chuyển. Môi trường production từ chối các endpoint sandbox cho đến khi có adapter nhà cung cấp thật theo OI-06.

## Luồng khách hàng

1. Khách tạo đơn. Backend lưu `depositSnapshotVnd`, tổng tiền và thời hạn giữ chỗ 15 phút.
2. `POST /api/v1/bookings/:bookingId/payments/deposit` tạo hoặc trả lại Payment `PENDING`. Số tiền luôn lấy từ snapshot của đơn, không nhận từ request. API trả URL checkout sandbox và ảnh QR mở URL đó.
3. Khách mở `/pay/sandbox/:id` và mô phỏng thanh toán. Chỉ môi trường development/test cho phép thao tác này. Việc tạo Payment hoặc mở QR không chuyển trạng thái đơn.
4. Kết quả đã xác minh chuyển Payment sang `SUCCEEDED`, đơn sang `DEPOSIT_PAID`, nhả hold và ghi lịch sử. Admin xác nhận đơn trên trang chi tiết; nhiếp ảnh gia chỉ bắt đầu sau khi đơn được xác nhận.
5. `GET /api/v1/bookings/:bookingId/payments` chỉ trả khoản thanh toán của đơn thuộc khách đăng nhập, kèm số tiền còn lại.

## Callback và an toàn dữ liệu

`POST /api/v1/payment-webhooks/sandbox` yêu cầu `x-lumora-timestamp` và `x-lumora-signature`. Chữ ký HMAC-SHA256 được tính trên `timestamp.eventId.paymentId.amountVnd.result` bằng `PAYMENT_WEBHOOK_SECRET`; timestamp chỉ hợp lệ trong 5 phút. Endpoint từ chối chữ ký sai và eventId dùng lại với khoản hoặc số tiền khác. `PaymentTransaction.providerEventId` là duy nhất, giúp callback gửi lặp không ghi tiền hai lần.

Callback đối chiếu Payment, số tiền và trạng thái đơn trong transaction có khóa hàng. Sai số tiền chuyển khoản vào `NEEDS_REVIEW`; tiền đến sau khi đơn hết hạn/hủy chuyển `LATE_PAID` và **không chiếm lại slot**. Admin có thể ghi nhận hoàn tiền kèm chứng từ. Payment và booking có trạng thái riêng; `receivedVnd` ghi số thực nhận, khác `amountVnd` khi thông báo sai số tiền.

## Admin

- `/admin/payments`: DataTable server-side tìm theo mã đơn/khách, lọc trạng thái, sắp xếp và phân trang.
- `/admin/payments/:id`: xem sự kiện, chứng từ, số đã nhận, khoản hoàn và công nợ của đơn.
- `POST /api/v1/admin/payments/bookings/:bookingId/final`: ghi nhận khoản cuối bằng tiền mặt/chuyển khoản, không vượt công nợ; yêu cầu mã chứng từ.
- `POST /api/v1/admin/payments/:id/refunds`: ghi nhận khoản đã hoàn, không vượt tiền thực nhận chưa hoàn; yêu cầu chứng từ và lý do. Chứng từ thanh toán/hoàn tiền có ràng buộc duy nhất theo phương thức.
- Admin xác nhận `DEPOSIT_PAID → CONFIRMED` trong chi tiết đơn sau khi kiểm tra lại nhiếp ảnh gia còn hoạt động, nhận lịch, có ca làm việc và không có khoảng bận.

## Cấu hình và kiểm thử

Đặt `PAYMENT_WEBHOOK_SECRET` riêng trong `backend/.env` (tối thiểu 32 ký tự). Production bắt buộc có khóa này và từ chối adapter sandbox. `APP_URL` dùng để tạo checkout URL. Sau khi pull code, chạy `pnpm db:migrate`; migration Payment đã thêm ba bảng `Payment`, `PaymentTransaction`, `Refund` và các chỉ mục cần thiết.

Kiểm thử end-to-end gồm: tạo cọc không đổi trạng thái đơn, IDOR, callback sai chữ ký, sai số tiền, callback gửi lặp, xác nhận đơn, khoản cuối không vượt công nợ, tiền đến muộn và hoàn tiền không vượt số thực nhận.

## Chưa thuộc bản tích hợp sandbox

Nhà cung cấp thanh toán production chưa được chọn theo OI-06. Cần adapter API/QR và bộ xác minh callback đúng định dạng/chữ ký của nhà cung cấp đã chọn, kèm đối soát vận hành và xử lý refund thực tế. `Refund` hiện lưu khoản admin đã hoàn bên ngoài hệ thống; nó không tự gọi ngân hàng. Chính sách phí hủy/hoàn tiền định lượng theo OI-01 vẫn cần chốt trước khi tự động hóa hủy đơn đã cọc.
