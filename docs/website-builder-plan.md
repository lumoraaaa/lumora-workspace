# Website Builder — kế hoạch triển khai

## Audit

- Trang chủ hiện nằm trong `frontend/components/landing/landing-page.tsx`, là Client Component với 11 khối: hero, quy trình nhanh, hai banner, dịch vụ, portfolio, cam kết, giá, đánh giá, bài viết, liên hệ và CTA cuối. Nội dung tĩnh nằm trong JSX; dịch vụ, portfolio, bài viết, đánh giá và studio lấy qua năm API riêng sau hydration.
- `StudioSettings` đã lưu tên, logo, giới thiệu, liên hệ và chính sách. `ServicePackage`, `Portfolio`, `Article`, `MediaAsset` là nguồn nghiệp vụ chính. Media upload/signed URL và quyền `ADMIN` đã có. Header/footer đang dùng dữ liệu studio nhưng menu và vài câu chữ còn hardcode.
- Trang chủ chưa có SSR data và metadata cố định ở root layout. Không có quick-edit tại từng section. Next đang bật Cache Components/PPR, nên dữ liệu publish phải dùng đường đọc động hoặc được revalidate chủ động.

## Thiết kế

1. `WebsitePage` lưu draft/published snapshot JSONB, version để phát hiện xung đột; `WebsitePageRevision` lưu snapshot publish bất biến. Section là discriminated union Zod, gồm id/type/version/variant/position/visibility/config/source/timestamps. Chỉ đăng ký `home` hiện tại, schema hỗ trợ thêm page slug sau này.
2. Seed trang chủ idempotent từ nội dung hiện tại; không ghi đè bản ghi đã có. Public chỉ đọc `published`; admin cập nhật draft với optimistic version, publish trong transaction tạo revision và cập nhật published atomically. Restore tạo draft mới.
3. Dữ liệu dịch vụ/portfolio/bài viết/đánh giá tiếp tục lấy từ bảng nghiệp vụ. Hình ảnh mới dùng MediaAsset READY; `/demo` giữ cho ảnh legacy đã seed. `StudioSettings` là nguồn global cho logo/liên hệ, bổ sung phần menu/footer còn thiếu.
4. Renderer tái sử dụng CSS/component landing, nhận snapshot đã validate. Editor quản lý cấu trúc, chọn section, form theo schema, preview bằng cùng renderer. Public không tải editor. Public fetch không cache để bản publish có hiệu lực ngay, tránh webhook secret và stale content.
5. Kiểm tra schema, RBAC, xung đột, draft/public isolation, revision, build/lint/typecheck và E2E trên database tạm có pgvector.
