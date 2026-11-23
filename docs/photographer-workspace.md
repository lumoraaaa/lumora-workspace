# Không gian nhiếp ảnh gia

## Trang và quyền

| Vai trò | Trang | Chức năng |
|---|---|---|
| Nhiếp ảnh gia | `/staff` | Tổng quan lịch và công việc |
| Nhiếp ảnh gia | `/staff/profile`, `/staff/schedule` | Hồ sơ, ca làm việc, khoảng bận |
| Nhiếp ảnh gia | `/staff/bookings`, `/staff/bookings/[id]` | Công việc được giao, tiến độ, ảnh và yêu cầu sửa |
| Nhiếp ảnh gia | `/staff/portfolio` | Portfolio cá nhân hiện có |
| Admin | `/admin/bookings`, `/admin/bookings/new`, `/admin/bookings/[id]` | Tạo/phân công, đổi nhiếp ảnh gia, theo dõi, yêu cầu sửa ảnh, đóng/hủy công việc |

Toàn bộ API `/api/v1/staff/*` yêu cầu vai trò `PHOTOGRAPHER`, API `/api/v1/admin/bookings/*` yêu cầu `ADMIN`. Backend lọc công việc theo `userId` của profile được phân công; người khác không xem được chi tiết hoặc ảnh. URL ảnh chỉ được ký sau khi kiểm tra quyền và có hạn 15 phút.

## Quy trình

1. Nhiếp ảnh gia bật nhận lịch và khai báo ca làm việc. Ca trong một ngày không được trùng; khoảng bận không được trùng lịch đã phân công.
2. Admin tạo buổi chụp với khách, thời gian, địa điểm, gói chụp tùy chọn và người phụ trách. Backend kiểm tra tài khoản hoạt động, ca làm việc, khoảng bận và booking khác trong transaction có khóa theo nhiếp ảnh gia.
   Với lịch còn ở `ASSIGNED`, hoặc đơn khách đã cọc ở `DEPOSIT_PAID`/`CONFIRMED`, admin có thể đổi người phụ trách trước giờ chụp. Dialog chỉ gợi ý người đang trống; backend kiểm tra lại lúc lưu. Lịch sử ghi lý do và người cũ/mới; quyền xem công việc chuyển ngay theo phân công mới.
3. Nhiếp ảnh gia chuyển `ASSIGNED → IN_PROGRESS → SHOT → EDITING → DELIVERED`; mỗi bước ghi lịch sử. Bàn giao cần ít nhất một ảnh `FINAL` đã xác thực.
4. Ảnh đi qua presigned upload; backend kiểm tra MIME, dung lượng và chữ ký file trước khi đánh dấu `READY`. Admin có thể yêu cầu sửa ảnh thành phẩm; công việc trở lại `EDITING`. Nhiếp ảnh gia phải tải ảnh `FINAL` mới, đánh dấu yêu cầu đã xử lý rồi bàn giao lại.
5. Admin chuyển `DELIVERED → COMPLETED` hoặc hủy công việc chưa đóng.

Lịch tuần dùng múi giờ `Asia/Ho_Chi_Minh`; các mốc `startAt`/`endAt` truyền qua API ở ISO 8601 UTC. Một ca chụp nằm trong cùng một ngày địa phương, tối đa 12 giờ. Dữ liệu demo là bản ghi thật trong PostgreSQL và ảnh thật ở S3 local. Seeder không chạy ở production.

## Chạy local

```bash
pnpm db:migrate
pnpm db:seed:portfolio # cần SEED_PORTFOLIO_PHOTOGRAPHER_PASSWORD để có tài khoản ACTIVE
pnpm db:seed:shoots
```

Seeder lịch chụp có thể chạy lại mà không tạo trùng; nó bổ sung ca mặc định cho nhiếp ảnh gia chưa khai báo lịch và tạo ba booking demo. Luồng đặt lịch công khai tại `/booking` hiện là giao diện giới thiệu, chưa ghi vào `ShootBooking`; các booking trong workspace này do admin tạo. Album khách hàng và thanh toán thuộc các module tiếp theo theo SRS.
