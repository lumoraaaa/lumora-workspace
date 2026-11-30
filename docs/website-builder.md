# Website Builder

Website Builder quản lý trang chủ tại `/admin/website-builder/home`. Chỉ tài khoản `ADMIN` được lưu bản nháp, xuất bản, xem revision và sửa Header/Footer. Khách truy cập chỉ nhận snapshot đã xuất bản. Dữ liệu gói chụp, portfolio, bài viết và đánh giá vẫn lấy từ các bảng nghiệp vụ hiện có.

## Triển khai

1. Sao lưu PostgreSQL trước khi triển khai.
2. Triển khai backend với migration `20261130190000_website_builder`, chạy `pnpm --filter backend exec prisma migrate deploy`.
3. Chạy `pnpm db:seed:website` **một lần hoặc nhiều lần đều an toàn**. Seed chỉ tạo trang chủ nếu chưa tồn tại và chỉ bổ sung các trường Header/Footer còn trống; không ghi đè nội dung Admin đã sửa. Không chạy `db push` hoặc reset database.
4. Đảm bảo backend public API `GET /api/v1/website/pages/home` trả 200 trước khi chuyển frontend sang phiên bản mới. Trang chủ frontend đọc API này trên Next.js server; nếu chưa seed, request sẽ trả 404.
5. Đặt `API_INTERNAL_URL` ở **runtime** của Next.js, ví dụ `http://backend:3101/api/v1` nếu container backend có hostname `backend`. Không đặt `localhost` trong container Next.js để trỏ sang backend. `NEXT_PUBLIC_API_URL` vẫn là địa chỉ API mà trình duyệt truy cập được và được cố định lúc build image.
6. Build/deploy frontend. Mở Website Builder bằng tài khoản Admin, kiểm tra nội dung trang chủ và xuất bản lần đầu khi cần cập nhật. Seed đã tạo revision v1 từ nội dung landing hiện tại.

Không có secret hoặc build argument mới. Trên Dokploy/GitHub Secrets chỉ cần bổ sung `API_INTERNAL_URL` cho môi trường **runtime frontend** nếu chưa có. Các biến backend hiện tại giữ nguyên.

## Mô hình dữ liệu

- `WebsitePage`: snapshot `draft` và `published` riêng, version riêng; `draftVersion` dùng để phát hiện hai Admin cùng chỉnh sửa.
- `WebsitePageRevision`: snapshot bất biến tạo trong cùng transaction khi publish. Khôi phục revision chỉ thay thế bản nháp, cần publish lần nữa để lên public.
- `StudioSettings`: tiếp tục là nguồn thông tin studio; bổ sung menu, liên kết footer, slogan, ghi chú và logo Media. Những thay đổi Global Settings có hiệu lực ngay sau khi lưu.
- `backend/src/modules/website/website.schema.ts`: registry và schema Zod cho từng section; chỉ nhận URL nội bộ/HTTPS và ảnh thuộc Media hoặc thư mục ảnh đã có. Không nhận HTML/CSS/JavaScript tùy ý.

Trang public và preview dùng cùng `LandingPage`/section renderer. Public fetch đặt `no-store`, nên bản publish mới được đọc ở request kế tiếp; không cần webhook revalidation. Những section dùng nguồn tự động lấy bản ghi đã công bố/duyệt tại thời điểm request. Revision lưu cấu hình section; dữ liệu giá và bài viết liên kết vẫn lấy từ nguồn nghiệp vụ hiện tại.

## API

Public:

- `GET /api/v1/website/pages`
- `GET /api/v1/website/pages/home`
- `GET /api/v1/website/pages/global/settings`

Admin (`ADMIN`):

- `GET /api/v1/admin/website-builder/pages`
- `GET /api/v1/admin/website-builder/section-types`
- `GET|PUT /api/v1/admin/website-builder/global`
- `GET|PUT /api/v1/admin/website-builder/pages/home/draft`
- `POST /api/v1/admin/website-builder/pages/home/publish`
- `GET /api/v1/admin/website-builder/pages/home/revisions`
- `GET /api/v1/admin/website-builder/pages/home/revisions/:version`
- `POST /api/v1/admin/website-builder/pages/home/revisions/:version/restore`

`PUT draft` nhận `{ snapshot, expectedVersion }`; publish nhận `{ expectedVersion, note? }`; restore nhận `{ expectedVersion }`. Gửi version cũ trả 409. Public API không có route trả bản nháp.

## Vận hành

- Ảnh được chọn trong thư viện Media phải ở trạng thái `READY` trước khi lưu và publish. Ảnh legacy trong `/demo` hoặc `/images` vẫn dùng được.
- Nếu frontend báo `Website content unavailable (404)`, kiểm tra migration, seed và `API_INTERNAL_URL` từ bên trong container Next.js.
- Tài khoản Admin có nút “Chỉnh sửa section” trên trang chủ; liên kết mở đúng section trong editor. Người xem thông thường không thấy nút này.
- Trước khi thay đổi schema section ở các phiên bản sau, cần bổ sung migration cho snapshot cũ hoặc giữ parser tương thích với `schemaVersion` cũ.
