# Module Thành viên & phân quyền

Màn hình `/admin/members` (chỉ **Quản trị viên**) quản lý tài khoản nội bộ của studio. Hệ thống giữ đúng ba vai trò nghiệp vụ trong SRS: Quản trị viên (`ADMIN`), Nhiếp ảnh gia (`PHOTOGRAPHER`) và Khách hàng (`CUSTOMER`). Khách hàng được quản lý ở `/admin/customers`, không xuất hiện ở đây.

## Chức năng

| Màn hình | Nội dung |
| --- | --- |
| `/admin/members` | Danh sách quản trị viên và nhiếp ảnh gia, lọc theo vai trò/trạng thái, tìm theo tên, email, tên hiển thị; thống kê số người đang hoạt động, chờ nhận lời mời, đã khoá. |
| Mời thành viên | Chọn vai trò, nhập họ tên, email (và tên hiển thị với nhiếp ảnh gia). Tài khoản ở trạng thái `INVITED`, email chứa liên kết đặt mật khẩu hiệu lực 48 giờ. |
| `/admin/members/:id` | Đổi vai trò, khoá/mở khoá, xem và đăng xuất từng phiên đăng nhập, gửi lại/huỷ lời mời, lịch sử thay đổi quyền. |
| `/admin/members/permissions` | Ma trận quyền theo nhóm API × vai trò (kể cả khách vãng lai). |
| `/admin/members/activity` | 50 thay đổi gần nhất về lời mời, vai trò, trạng thái và phiên. |

## Quy tắc an toàn

- Không thể tự đổi vai trò, tự khoá hay tự đăng xuất tài khoản của mình tại đây.
- Studio luôn phải còn ít nhất một quản trị viên đang hoạt động.
- Không chuyển nhiếp ảnh gia sang quản trị viên khi họ còn lịch chụp chưa hoàn tất; sau khi chuyển, hồ sơ nhiếp ảnh gia được giữ nhưng ngừng nhận lịch.
- Quản trị viên chuyển sang nhiếp ảnh gia được tạo hồ sơ nhiếp ảnh gia từ họ tên.
- Khoá tài khoản thu hồi mọi phiên ngay lập tức; `AuthGuard` đọc vai trò và trạng thái từ cơ sở dữ liệu ở mỗi yêu cầu nên thay đổi có hiệu lực ngay.
- Chỉ huỷ được lời mời chưa chấp nhận và chưa phát sinh dữ liệu; nếu đã có dữ liệu liên quan, hãy khoá tài khoản.

## Ma trận quyền

`PermissionsService` dùng `DiscoveryService` của NestJS để đọc chính các decorator mà guard áp dụng (`@Public`, `@OptionalAuth`, `@Roles`) trên mọi controller khi ứng dụng khởi động, nhóm theo `@ApiTags`. Vì vậy ma trận không thể lệch với quyền thực tế của API. Một route không có `@Roles` nhưng cần đăng nhập được tính là "mọi tài khoản đã đăng nhập". Kiểm tra theo bản ghi (nhiếp ảnh gia chỉ thấy lịch được giao, khách chỉ thấy đơn của mình) vẫn nằm trong service và không thể hiện trong ma trận.

## API

Tất cả nằm dưới `/api/v1/admin/members`, yêu cầu vai trò `ADMIN`.

| Method | Đường dẫn | Mô tả |
| --- | --- | --- |
| GET | `/` | Danh sách (`q`, `role`, `status`, `page`, `perPage`, `sort`, `order`) kèm `summary`. |
| GET | `/permissions` | Ma trận quyền. |
| GET | `/audit` | Nhật ký thay đổi gần nhất. |
| GET | `/:id` | Chi tiết, phiên đang mở, lời mời, lịch sử, số lịch chưa hoàn tất. |
| POST | `/` | Mời thành viên `{ email, name, role, displayName? }`. |
| POST | `/:id/resend-invite` | Gửi lại lời mời. |
| DELETE | `/:id` | Huỷ lời mời chưa chấp nhận. |
| PATCH | `/:id/role` | `{ role, reason? }`. |
| PATCH | `/:id/status` | `{ status: ACTIVE \| SUSPENDED, reason? }`. |
| POST | `/:id/sessions/revoke` | `{ sessionId? }` — một phiên hoặc tất cả. |

## Dữ liệu

Migration `20261130200000_member_permissions` thêm enum `MemberAuditAction` và bảng `MemberAuditEvent` (người thực hiện, thành viên bị tác động, ảnh chụp email/họ tên, hành động, ghi chú). Áp dụng bằng:

```bash
pnpm --filter backend exec prisma migrate deploy
pnpm db:generate
```

Kiểm thử: `test/members.e2e-spec.ts`.
