# Media cho admin và nhiếp ảnh gia

## Màn hình

- `/admin/media`: admin xem ảnh trong thư viện riêng, portfolio, buổi chụp và bài viết của studio.
- `/staff/media`: nhiếp ảnh gia xem ảnh trong thư viện của mình, portfolio của mình và các buổi chụp hiện được phân công.
- Mỗi nguồn có tìm kiếm, sắp xếp và phân trang bằng URL search params. Ảnh được lấy từ PostgreSQL, không có dữ liệu mẫu cứng trên màn hình.
- Ảnh portfolio, buổi chụp và bài viết mở về trang quản lý gốc để giữ nguyên quy tắc duyệt, chọn ảnh, chỉnh sửa và bàn giao. Chỉ ảnh thuộc thư viện riêng được sửa tên/mô tả và xóa trực tiếp trong Media.

## Tải ảnh riêng

`POST /api/v1/{admin|staff}/media/upload-url` nhận `fileName`, `contentType`, `sizeBytes`, tạo bản ghi `PENDING` và URL PUT có hạn 15 phút. Client PUT ảnh lên S3 rồi gọi `POST /:id/complete`. API kiểm tra dung lượng, Content-Type và chữ ký tệp trước khi chuyển `READY`. Hỗ trợ JPEG, PNG, WebP, AVIF, tối đa 10 MB/tệp; giao diện nhận tối đa 20 tệp mỗi lần.

`GET /:id/url` trả URL xem ảnh được ký sau khi kiểm tra quyền. `PATCH /:id` đổi tên/mô tả; `DELETE /:id` xóa ảnh riêng và tệp S3. Ảnh thư viện là riêng tư, chưa được dùng làm ảnh công khai trên website. Lượt tải dở có thể xóa từ màn hình Media.

## Phân quyền

- Admin truy cập toàn bộ nguồn và có thể quản lý ảnh thư viện do mọi nhân sự tải lên.
- Nhiếp ảnh gia chỉ truy cập bản ghi thư viện của mình, ảnh portfolio thuộc hồ sơ của mình, và ảnh buổi chụp thuộc phân công hiện tại ở các trạng thái mà workspace cho phép xem. Sau khi đổi người phụ trách, quyền xem ảnh buổi chụp chuyển sang người mới.
- Khách hàng không truy cập các API Media. Phản hồi danh sách không trả `objectKey`; URL ảnh có hạn 15 phút.

## Chạy và kiểm thử

Áp dụng migration `20261128120000_media_library` bằng `pnpm db:migrate`. Kiểm thử quyền và luồng ảnh bằng `pnpm --filter backend exec vitest run --config ./vitest.config.e2e.ts test/media.e2e-spec.ts`.
