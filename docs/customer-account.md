# Tài khoản khách hàng

## Trang

| Trang | Chức năng |
|---|---|
| `/account` | Buổi chụp sắp tới, việc cần làm (thanh toán cọc, bổ sung tài khoản hoàn tiền, chọn ảnh, duyệt ảnh), số lịch theo nhóm, tổng đã thanh toán, thông báo gần đây |
| `/account/bookings?group=upcoming\|production\|done\|closed&q=` | Danh sách lịch chụp theo nhóm, tìm theo mã đơn / gói / địa điểm, gợi ý bước tiếp theo cho từng đơn |
| `/account/bookings/[id]` | Tiến trình buổi chụp, gợi ý bước tiếp theo, ảnh & tin nhắn, thanh toán, đổi lịch, hủy đơn, thông tin và chính sách, lịch sử trạng thái |
| `/account/notifications` | Toàn bộ thông báo, lọc chưa đọc, đánh dấu đã đọc |
| `/account/settings` | Họ tên, số điện thoại, bật/tắt email tiến độ, đổi mật khẩu, thiết bị đang đăng nhập |

Mọi trang dùng chung `app/account/layout.tsx` (`AccountShell`): kiểm tra đăng nhập với vai trò `CUSTOMER`, thanh điều hướng bên trái trên máy tính và thanh tab cuộn ngang trên điện thoại.

## API

| API | Vai trò | Ghi chú |
|---|---|---|
| `GET/PATCH /me/account` | Mọi vai trò | Họ tên, số điện thoại, `emailNotifications`. Email không đổi được qua API này |
| `POST /me/account/password` | Mọi vai trò | Cần mật khẩu hiện tại; giới hạn 5 lần / 15 phút. Đăng xuất mọi thiết bị khác và vô hiệu hóa link đặt lại mật khẩu còn hạn; thiết bị hiện tại vẫn đăng nhập |
| `GET /me/account/sessions` | Mọi vai trò | Thiết bị (từ User-Agent), IP, lần đăng nhập và hoạt động gần nhất, đánh dấu thiết bị hiện tại |
| `DELETE /me/account/sessions/:id`, `POST /me/account/sessions/revoke-others` | Mọi vai trò | Đăng xuất từ xa; không xóa được phiên hiện tại (dùng Đăng xuất) |
| `GET /me/account/overview` | `CUSTOMER` | Dữ liệu trang tổng quan |
| `GET /me/bookings?group&q&page&perPage` | `CUSTOMER` | Nhóm `upcoming` sắp theo ngày chụp tăng dần, các nhóm khác giảm dần |

## Ghi chú

- Khi `emailNotifications = false`, Lumora không gửi email cho các thông báo tiến độ (ảnh sẵn sàng, bàn giao, đổi trạng thái); thông báo trong tài khoản vẫn được lưu. Email đặt lại mật khẩu không bị ảnh hưởng.
- Phiên đăng nhập lưu `userAgent` (cắt 300 ký tự) và `ipAddress` khi đăng nhập hoặc đăng ký; các phiên tạo trước migration `20261126120000_customer_account` hiện là "Thiết bị không xác định".
- Test: `test/account.e2e-spec.ts`.
