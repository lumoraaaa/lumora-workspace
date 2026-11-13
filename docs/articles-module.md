# Module bài viết

Module lưu bài viết thật trong PostgreSQL và ảnh trong object storage S3 đang dùng cho portfolio. Áp dụng migration `20261113090000_articles` trước khi khởi động API mới: `pnpm --filter backend db:migrate` ở môi trường development hoặc `pnpm --filter backend exec prisma migrate deploy` khi triển khai.

Sau khi đã tạo admin, chạy `pnpm db:seed:articles` để thêm ba bài demo và sáu ảnh vào database/S3 local. Seeder chỉ chạy ngoài production, có thể chạy lại mà không tạo bài trùng; bài đã được người dùng chỉnh sửa sẽ được giữ nguyên.

## Giao diện

- `/admin/articles`: danh sách có tìm kiếm, lọc trạng thái, sắp xếp, phân trang và thao tác từng dòng.
- `/admin/articles/new`, `/admin/articles/:id/edit`: form chung cho tạo/chỉnh sửa, editor Tiptap với tiêu đề, danh sách, trích dẫn, liên kết, ảnh trong bài; ảnh bìa riêng. Phải lưu bản nháp trước khi tải ảnh.
- `/blog`, `/blog/:slug`: chỉ hiển thị bài công khai; nội dung được dựng từ JSON đã kiểm tra, không chèn HTML thô.

## API

| Quyền | Endpoint | Công dụng |
| --- | --- | --- |
| Công khai | `GET /api/v1/articles`, `GET /api/v1/articles/:slug` | Danh sách và chi tiết bài `PUBLISHED` |
| Công khai | `GET /api/v1/articles/media/:assetId` | Đọc ảnh đã xác thực qua API |
| Admin | `GET/POST /api/v1/admin/articles` | Danh sách và tạo bản nháp |
| Admin | `GET/PATCH/DELETE /api/v1/admin/articles/:id` | Xem, sửa, xóa bài |
| Admin | `PATCH /api/v1/admin/articles/:id/status` | Chuyển `DRAFT`, `PUBLISHED`, `ARCHIVED` |
| Admin | `POST /api/v1/admin/articles/:id/assets/upload-url` | Lấy URL upload ảnh trực tiếp lên S3 |
| Admin | `POST /api/v1/admin/articles/:id/assets/:assetId/complete` | Kiểm tra định dạng, dung lượng và hoàn tất upload |

Danh sách dùng `q`, `page`, `perPage`, `sort`, `order`; danh sách admin nhận thêm `status`. Bài nháp/lưu trữ không thể lấy qua API công khai. Khi công khai, bài phải có nội dung và mọi ảnh được tham chiếu phải thuộc chính bài đó, đã hoàn tất upload. Ảnh trong nội dung lưu dạng `article-asset:<UUID>` để URL API có thể thay theo môi trường; backend chỉ nhận tập node/mark của editor và liên kết HTTP(S).

Ảnh đã tải lên nhưng không dùng trong nội dung vẫn thuộc bài viết và sẽ được xóa khi xóa bài. Backup PostgreSQL và bucket ảnh cùng nhau để tránh nội dung trỏ tới ảnh thất lạc.
