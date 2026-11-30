# Đặt lịch khách hàng

> **Cập nhật 01/12/2026:** không còn đặt cọc. Khách chọn thanh toán ngay (giữ lịch 30 phút) hoặc sau buổi chụp; xem [hai cách thanh toán](payment-options.md).

> Quy trình đơn mới đã đổi: [đặt lịch xác nhận ngay và thanh toán toàn bộ sau buổi chụp](payment-after-shoot.md). Các đoạn mô tả giữ chỗ/chờ cọc dưới đây chỉ áp dụng để hiểu và vận hành đơn cũ.

Module này triển khai phần đặt lịch cơ bản theo FR-BOOK-01/02, FR-CAT-04 và AT-03 của SRS v3.1. Khách đăng nhập với role `CUSTOMER` chọn gói công khai, dịch vụ bổ sung, ngày, khung giờ, địa điểm và ghi chú trên `/booking`. Trang `/account/bookings` hiển thị đơn của chính họ, còn `/account/bookings/:id` hiển thị chi tiết, giá/chính sách đã chốt và lịch sử trạng thái. Khách có thể hủy đơn chờ cọc, đã cọc hoặc đã xác nhận (trước giờ chụp) với lý do; hệ thống nhả giữ chỗ ngay và tính phí/hoàn tiền theo chính sách hủy đã lưu khi đặt.

## Đặt lịch trực tiếp tại studio

`/admin/bookings/new` dùng các gói công khai và giá thật để hiển thị card, dịch vụ thêm, lịch trống theo ngày và nhiếp ảnh gia khả dụng. Admin tìm và liên kết khách đã có tài khoản, hoặc nhập tên/số điện thoại/email cho khách vãng lai. Khách vãng lai chưa có cổng album cá nhân vì chưa có tài khoản. API `GET /api/v1/admin/availability` trả khung giờ kèm nhiếp ảnh gia khả dụng; `POST /api/v1/admin/bookings` kiểm tra lại ca làm việc, giờ studio, lịch bận và giá tại thời điểm lưu. Đơn có gói được xác nhận ngay, lưu snapshot giá gói/dịch vụ thêm và thông tin liên hệ. Trường hợp admin tạo buổi chụp nội bộ không chọn gói vẫn được giữ tương thích với API cũ.

Admin chọn thu đủ bằng QR ngay tại quầy hoặc thu đủ sau buổi chụp. QR trước buổi chụp chỉ admin được mở ở trạng thái `CONFIRMED`; nhiếp ảnh gia tiếp tục chỉ mở QR ở `SHOT`. Webhook xác nhận tiền và số tiền còn lại hiển thị tại chi tiết buổi chụp/thanh toán. Xem [quy trình thanh toán](payment-after-shoot.md).

## API

| Phương thức | Đường dẫn | Mô tả |
| --- | --- | --- |
| `GET` | `/api/v1/availability?packageId=<uuid>&date=YYYY-MM-DD` | Xem giờ trống; loại lượt giữ chỗ còn hiệu lực |
| `POST` | `/api/v1/bookings` | Tạo đơn và giữ chỗ 15 phút |
| `GET` | `/api/v1/me/bookings?page=1&perPage=10` | Xem đơn của khách hiện tại |
| `GET` | `/api/v1/bookings/:id` | Xem chi tiết đơn của khách hiện tại |
| `GET` | `/api/v1/bookings/:id/cancellation-quote` | Xem trước phí hủy và số tiền được hoàn |
| `POST` | `/api/v1/bookings/:id/cancel` | Hủy đơn, yêu cầu `reason`; cần `refundAccount` nếu có tiền hoàn |
| `POST` | `/api/v1/bookings/:id/reschedule` | Khách gửi thời gian mới và lý do |
| `PATCH` | `/api/v1/admin/bookings/:id/reschedule` | Admin duyệt hoặc từ chối kèm lý do |
| `GET` | `/api/v1/admin/bookings/:id/available-photographers` | Xem nhiếp ảnh gia khác còn nhận được lịch này |
| `PATCH` | `/api/v1/admin/bookings/:id/photographer` | Đổi người phụ trách với `photographerId` và `reason` |
| `GET` | `/api/v1/admin/packages/:id/add-ons` | Admin xem add-on của gói |
| `POST` | `/api/v1/admin/packages/:id/add-ons` | Admin tạo add-on |
| `PATCH` | `/api/v1/admin/packages/:id/add-ons/:addOnId` | Admin sửa giá, nội dung hoặc ẩn/hiện add-on |

`POST /bookings` nhận `packageId`, `addOnIds` tùy chọn, `startAt` (ISO 8601), `location`, `note` tùy chọn và `idempotencyKey` dài 8–100 ký tự. Gửi lại cùng khóa và cùng payload trả cùng đơn. Gửi khóa cũ với nội dung khác trả `409`. `SLOT_TAKEN` cũng trả `409`; client tải lại lịch trống. Backend không nhận giá từ client.

## Quy tắc và dữ liệu

- Chỉ dùng gói `PUBLISHED` thuộc danh mục đang hoạt động. Thời gian bắt đầu nằm trong tương lai, căn mốc 30 phút, nằm trong giờ studio và ca làm việc của nhiếp ảnh gia còn hoạt động.
- Tài nguyên giữ chỗ hiện là `PHOTOGRAPHER:<id>`. Giao tác khóa theo nhiếp ảnh gia, kiểm tra khoảng bận, buổi chụp và hold; PostgreSQL GiST exclusion constraint chống hai hold hiệu lực chồng nhau. `bookingBufferMinutes` được áp dụng khi giữ chỗ.
- Add-on thuộc một gói chụp, có thể ẩn để ngừng bán mà không ảnh hưởng đơn cũ. Khách chỉ chọn được add-on còn hoạt động của đúng gói; ID trùng hoặc không hợp lệ bị từ chối. Admin quản lý add-on ở trang chỉnh sửa gói.
- Đơn lưu snapshot tên gói, giá gốc, từng add-on và giá của nó, tổng tiền, tiền cọc, thời lượng, số ảnh, tỷ lệ cọc và chính sách studio. Tiền cọc được tính trên tổng tiền. Sửa giá gói hoặc add-on sau đó không làm đổi đơn cũ.
- Hold hết hạn sau 15 phút thì đơn chuyển `EXPIRED`, ghi lịch sử và nhả tài nguyên. Một tác vụ chạy mỗi 30 giây; các API đọc/ghi đơn cũng xử lý lượt đến hạn.
- Nhiếp ảnh gia chưa thấy đơn chờ cọc trong khu vực công việc. Admin vẫn xem được và nếu hủy đơn chờ cọc, hold cũng được nhả.
- Admin cấu hình `rescheduleCutoffHours` trong thông tin studio (0–720 giờ; 0 cho phép gửi trước giờ chụp). Giá trị này được lưu vào đơn khi tạo. Khách chỉ gửi yêu cầu từ `PENDING_DEPOSIT`, `DEPOSIT_PAID` hoặc `CONFIRMED`, trước cả giờ chụp cũ và giờ đề xuất theo ngưỡng đã lưu. Từ `PENDING_DEPOSIT`, giữ chỗ phải còn hiệu lực.
- Khi có yêu cầu, đơn chuyển `RESCHEDULE_REQUESTED` nhưng lịch cũ vẫn chiếm tài nguyên. Admin từ chối thì đơn quay về `previousStatus` với lịch cũ. Khi duyệt, backend kiểm tra lại giờ studio, ca làm việc, lịch bận, đơn và hold của nhiếp ảnh gia; nếu hết chỗ trả `409` và giữ yêu cầu chờ. Khi duyệt thành công, đơn chuyển sang giờ mới và quay về `previousStatus`, hold tạm được di chuyển nếu đơn còn chờ cọc. Mọi bước ghi lịch sử và lý do.
- Nếu hold 15 phút hết hạn khi yêu cầu đang chờ từ `PENDING_DEPOSIT`, cả đơn và yêu cầu chuyển sang hết hạn, tài nguyên được nhả. Khách vẫn có thể hủy đơn trong trạng thái này khi hold còn hiệu lực.
- Admin được đổi nhiếp ảnh gia khi đơn ở `DEPOSIT_PAID`, `CONFIRMED` hoặc lịch admin tạo đang `ASSIGNED` và giờ chụp còn trong tương lai. Danh sách ứng viên chỉ mang tính tham khảo; API ghi lại kiểm tra trạng thái tài khoản, `isAvailable`, ca làm việc, khoảng bận, lịch đã có và hold trong transaction có khóa theo nhiếp ảnh gia. Lịch, trạng thái và giá đơn giữ nguyên; lịch sử ghi người thực hiện, tên/ID cũ và mới cùng lý do. Người cũ mất quyền xem công việc ngay sau khi đổi.

## Chạy và kiểm tra

Áp dụng migration theo quy trình local: `pnpm db:migrate`. Chạy lại `pnpm db:seed` nếu muốn thêm các add-on demo vào một số gói mẫu; seed không tạo trùng khi chạy lại. Cần một nhiếp ảnh gia active có ca làm việc, studio có giờ mở cửa phù hợp và ít nhất một gói công khai. Dùng `pnpm test` và `pnpm test:e2e` trong `backend/`; e2e kiểm tra trùng lịch, idempotency, phân quyền, snapshot giá gói/add-on, hết hạn và hủy giữ chỗ.

## Phần còn lại của SRS

Thanh toán cọc chạy qua [PaymentModule](payment-module.md): chuyển khoản VietQR xác nhận bằng webhook SePay (production) hoặc sandbox (local). Sau khi cọc được xác minh, admin xác nhận đơn; hệ thống không tự xác nhận khi khách chỉ mở QR. Hủy đơn đã cọc áp dụng các mốc hoàn cọc của studio (mặc định ≥72 giờ hoàn 100%, 24–72 giờ hoàn 50%, dưới 24 giờ không hoàn; studio hủy hoàn 100%) và tạo khoản hoàn được SePay đối soát tự động — xem mục hủy đơn trong tài liệu PaymentModule. Tài nguyên phòng chụp và quy tắc chọn nhiếp ảnh gia cần được chốt theo OI-05/OI-07 trước khi mở rộng mô hình giữ chỗ.
