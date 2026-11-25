# Không gian nhiếp ảnh gia

## Trang và quyền

| Vai trò | Trang | Chức năng |
|---|---|---|
| Nhiếp ảnh gia | `/staff` | Trung tâm điều phối: lịch hôm nay và 7 ngày, việc cần làm, hạn bàn giao, tiến độ, hiệu suất |
| Nhiếp ảnh gia | `/staff/bookings?view=list\|board\|calendar` | Buổi chụp dạng danh sách (lọc trạng thái, hạn bàn giao), Kanban (kéo thả chuyển trạng thái), lịch tháng |
| Nhiếp ảnh gia | `/staff/bookings/[id]` | Không gian dự án: brief, checklist, ảnh preview/thành phẩm, chỉnh sửa, tin nhắn, lịch sử hoạt động |
| Nhiếp ảnh gia | `/staff/schedule` | Lịch tháng, ca nhận lịch hằng tuần, giờ bận, ngày nghỉ, bật/tắt nhận lịch, số buổi tối đa mỗi ngày |
| Nhiếp ảnh gia | `/staff/portfolio`, `/staff/portfolio/[id]/edit` | Lưới bộ ảnh, tải nhiều ảnh, kéo thả sắp xếp, ảnh bìa, gửi duyệt/rút lại |
| Nhiếp ảnh gia | `/staff/profile` | Hồ sơ nghề nghiệp, chuyên môn, khu vực, thiết bị, thống kê công việc |
| Khách hàng | `/account/bookings/[id]` | Chọn ảnh để hậu kỳ, xem ảnh bàn giao, yêu cầu sửa, duyệt hoàn tất, nhắn tin |
| Admin | `/admin/bookings/[id]` | Như trước, kèm không gian dự án: chọn ảnh thay khách, yêu cầu sửa, duyệt, ghi chú nội bộ, hoạt động |
| Admin | `/admin/portfolio/[id]/edit` | Duyệt, yêu cầu chỉnh sửa (bắt buộc ghi chú), ẩn bộ ảnh |

Mọi người dùng đăng nhập có chuông thông báo (trong app); các sự kiện quan trọng gửi thêm email.

## API chính

| API | Vai trò | Ghi chú |
|---|---|---|
| `GET /staff/dashboard` | PHOTOGRAPHER | Hôm nay, 7 ngày, hàng việc, hạn bàn giao, pipeline, thống kê |
| `GET /staff/bookings?statuses=A,B&from&to&deadline=dueSoon\|overdue` | PHOTOGRAPHER | `perPage` tối đa 200 cho Kanban |
| `GET /staff/schedule?from&to` | PHOTOGRAPHER | Ca tuần, khoảng bận/ngày nghỉ và buổi chụp trong khoảng (tối đa 62 ngày) |
| `POST /staff/schedule/blocks` | PHOTOGRAPHER | `kind`: `PERSONAL` (giờ bận) hoặc `DAY_OFF` (`startAt`/`endAt` là ngày, tính trọn ngày); trùng lịch trả 409 |
| `GET/PATCH /shoots/:id`, `/brief`, `/checklist*`, `/messages`, `/activity`, `/photos` | ADMIN, PHOTOGRAPHER, CUSTOMER | Một endpoint cho cả ba vai trò; service quyết định quyền |
| `PUT /shoots/:id/selection`, `POST /shoots/:id/photos/:photoId/revision`, `POST /shoots/:id/approve` | CUSTOMER, ADMIN | Chọn ảnh, yêu cầu sửa, duyệt hoàn tất |
| `GET /me/notifications`, `/unread-count`, `PATCH /:id/read`, `POST /read-all` | Mọi vai trò | Chỉ thông báo của chính người dùng |
| `POST /staff/portfolios/:id/submit\|withdraw`, `PATCH .../cover`, `PUT .../photos/order` | PHOTOGRAPHER (cover/order cả ADMIN) | Quy trình duyệt portfolio |
| `GET /staff/profile/stats`, `POST/PATCH/DELETE /staff/profile/equipment` | PHOTOGRAPHER | Thống kê từ dữ liệu thật; thiết bị |

## Phân quyền dữ liệu

- Nhiếp ảnh gia chỉ thấy buổi chụp mình phụ trách; đơn của khách chỉ hiện khi đã `CONFIRMED` trở đi. Không có quyền thì API trả 404.
- Khách chỉ thấy buổi chụp của mình. Ảnh preview hiện từ `PHOTO_SELECTION`; ảnh thành phẩm chỉ hiện sau lần bàn giao đầu tiên, và ảnh tải lên trong vòng chỉnh sửa chỉ hiện khi được bàn giao lại.
- Ghi chú nội bộ (`internal`) không bao giờ trả cho khách; khách không tạo được ghi chú nội bộ. Brief, checklist và lịch sử hoạt động chỉ dành cho nhiếp ảnh gia và admin.
- Ảnh lưu riêng tư trên S3; URL chỉ được ký sau khi kiểm tra quyền.

## Quy trình buổi chụp

1. Admin tạo hoặc xác nhận buổi chụp → nhiếp ảnh gia nhận thông báo + email. Hệ thống tạo sẵn checklist mẫu và hạn bàn giao = ngày chụp + `deliveryDays` của gói (mặc định 7 ngày, lưu snapshot khi đặt).
2. `Bắt đầu chụp` chỉ mở trong vòng 2 giờ trước giờ hẹn → `Đã chụp xong`.
3. Ở `SHOT`, nhiếp ảnh gia tải ảnh preview (kéo thả nhiều ảnh) rồi gửi khách chọn (`PHOTO_SELECTION`, cần ít nhất 1 preview) hoặc bỏ qua thẳng sang hậu kỳ.
4. Khách (hoặc admin thay khách) chọn ảnh trong giới hạn số ảnh chỉnh sửa của gói. Chỉ sau khi có lựa chọn mới chuyển được sang `EDITING`; ảnh khách đã chọn không xóa được.
5. Ở `EDITING`, tải ảnh thành phẩm rồi bàn giao (`DELIVERED`, ghi `deliveredAt`).
6. Khách/admin yêu cầu sửa từng ảnh → quay về `EDITING`; nhiếp ảnh gia tải ảnh mới, đánh dấu đã xử lý, bàn giao lại.
7. Khách duyệt (`COMPLETED`, ghi `customerApprovedAt`) hoặc admin hoàn tất như trước.

Mỗi bước ghi `ShootStatusHistory` hoặc `ShootActivity` (brief, checklist, tải/xóa ảnh, chọn ảnh, chỉnh sửa, duyệt, đổi người phụ trách). Tải nhiều ảnh liên tiếp được gộp thành một dòng hoạt động.

## Lịch, ngày nghỉ và công suất

- Ca hằng tuần không được làm lỡ buổi chụp hoặc lượt giữ chỗ đã có.
- Giờ bận và ngày nghỉ không được trùng buổi chụp, lượt giữ chỗ đang hiệu lực hoặc khoảng bận khác (kiểm tra trong transaction có `pg_advisory_xact_lock` theo nhiếp ảnh gia).
- `maxShootsPerDay` (1–6) áp dụng cho trang khung giờ trống của khách, đặt lịch, đổi lịch, admin tạo buổi chụp và đổi người phụ trách.

## Thông báo và nhắc hạn

`NotificationsModule` lưu thông báo trong app và gửi email qua `MailModule` cho các sự kiện quan trọng: phân công, đổi người phụ trách, ảnh sẵn sàng để chọn, khách gửi lựa chọn, yêu cầu sửa, bàn giao, duyệt hoàn tất, hủy, kết quả duyệt portfolio. Tin nhắn chỉ báo trong app. Mỗi 15 phút, job nhắc hạn gửi một lần "sắp đến hạn" (24 giờ) cho nhiếp ảnh gia và một lần "quá hạn" cho nhiếp ảnh gia + admin; cờ `dueSoonNotifiedAt`/`overdueNotifiedAt` được claim bằng `updateMany` nên không gửi trùng, và được reset khi đổi lịch.

## Chạy local

```bash
pnpm db:migrate          # gồm migration 20261125120000_photographer_workspace
pnpm db:seed:portfolio   # cần SEED_PORTFOLIO_PHOTOGRAPHER_PASSWORD để có tài khoản ACTIVE
pnpm db:seed:shoots
pnpm test:e2e            # test/workspace.e2e-spec.ts phủ quyền, chọn ảnh, tin nhắn nội bộ, ngày nghỉ, công suất, nhắc hạn, duyệt portfolio
```
