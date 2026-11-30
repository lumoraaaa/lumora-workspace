# Portfolio module

Module này quản lý bộ ảnh giới thiệu công khai của studio hoặc từng nhiếp ảnh gia. Dữ liệu nằm trong `Portfolio` và `PortfolioPhoto`, tách khỏi album khách hàng và booking.

## Quyền và trạng thái

- Admin tạo/sửa/xóa portfolio studio hoặc NAG, duyệt (`APPROVED`) hoặc ẩn (`HIDDEN`). Cần ít nhất một ảnh đã xác thực để duyệt.
- NAG tạo/sửa portfolio gắn với hồ sơ của chính mình. NAG không thể tự duyệt; sửa bộ ảnh đã duyệt sẽ đưa về `DRAFT`.
- Public chỉ đọc portfolio `APPROVED`; ảnh `PENDING` không xuất hiện. Khi xóa ảnh cuối của bộ ảnh đã duyệt, bộ ảnh trở về `DRAFT`.

## API

| Chức năng | Endpoint |
|---|---|
| Danh sách/chi tiết public | `GET /api/v1/portfolios`, `GET /api/v1/portfolios/:slug` |
| Quản lý admin | `GET/POST /api/v1/admin/portfolios`, `GET/PATCH/DELETE /api/v1/admin/portfolios/:id` |
| Duyệt/ẩn | `PATCH /api/v1/admin/portfolios/:id/status` |
| Portfolio của NAG | `GET/POST /api/v1/staff/portfolios`, `GET/PATCH/DELETE /api/v1/staff/portfolios/:id` |
| Ảnh | `POST :id/photos/upload-url`, `POST :id/photos/:photoId/complete`, `PATCH/DELETE :id/photos/:photoId` trên prefix quản lý tương ứng |

Danh sách hỗ trợ `q`, `page`, `perPage`, `sort`, `order`; danh sách quản lý thêm `status`. Public không nhận filter trạng thái để truy vấn nội dung nháp.

## Upload ảnh

1. Client gọi `upload-url` với tên file, MIME và dung lượng. Backend kiểm tra loại (`JPEG`, `PNG`, `WebP`, `AVIF`, tối đa 10 MB), quyền sở hữu và tạo khóa object do server quyết định.
2. Client `PUT` file trực tiếp tới signed URL (15 phút), kèm đúng `Content-Type`.
3. Client gọi `complete`. Backend kiểm tra object tồn tại, dung lượng, MIME và chữ ký file trước khi chuyển ảnh sang `READY`. URL tự nhập không được dùng để gắn ảnh.
4. API trả signed URL xem ảnh có hạn 15 phút. Bucket phải giữ private. File sai hoặc chưa xác thực không được trả về public.

`pnpm infra:up` chạy S3Proxy có xác thực bằng AWS SigV4 tại `localhost:9000`; bucket local được tạo khi upload đầu tiên. Cấu hình từ `backend/.env.example`: `STORAGE_S3_ENDPOINT`, `STORAGE_S3_REGION`, `STORAGE_S3_BUCKET`, `STORAGE_S3_ACCESS_KEY`, `STORAGE_S3_SECRET_KEY`. Endpoint phải truy cập được từ cả backend lẫn browser vì signed upload và ảnh được dùng trực tiếp trên browser. Với storage production, tạo bucket private trước, cấu hình CORS cho origin frontend với `PUT`, `GET`, `HEAD` và `Content-Type`, cấp quyền tối thiểu cho backend. Production bắt buộc khai báo đầy đủ biến S3.

## Dữ liệu mẫu local

Sau khi tạo tài khoản admin bằng `pnpm db:seed`, chạy:

```bash
pnpm db:seed:portfolio
```

Seed tạo 13 portfolio (11 đã duyệt, 1 nháp, 1 ẩn), 29 ảnh trong bucket private và 3 hồ sơ NAG. Ảnh mẫu được đóng gói ở `backend/prisma/seed-assets`; script tải ảnh lên storage rồi lưu khóa object cùng metadata vào DB. Chạy lại lệnh giữ nguyên slug và không nhân đôi dữ liệu; nó cũng tải lại object nếu volume storage đã bị xóa. Nguồn ảnh và quyền sử dụng được ghi tại [demo-image-sources.md](demo-image-sources.md).

Ba tài khoản NAG mẫu mặc định ở trạng thái `INVITED`, không có mật khẩu. Nếu cần thử giao diện NAG, đặt mật khẩu riêng cho các tài khoản mẫu bằng biến `SEED_PORTFOLIO_PHOTOGRAPHER_PASSWORD` (ít nhất 12 ký tự) khi chạy seed. Script chỉ cấp mật khẩu cho tài khoản mẫu chưa có mật khẩu và không đặt lại mật khẩu đã tồn tại. Có thể chọn admin dùng làm người tải ảnh bằng `SEED_PORTFOLIO_ADMIN_EMAIL`. Seed từ chối chạy khi `NODE_ENV=production`.

Chạy kiểm thử tích hợp: `pnpm --filter backend exec vitest run --config ./vitest.config.e2e.ts test/portfolio.e2e-spec.ts` sau khi chạy `pnpm infra:up` và migration. Kiểm thử xác nhận quyền NAG, trạng thái public, file sai, upload hoàn tất và signed URL xem ảnh.
