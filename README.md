# Lumora

Nền tảng dịch vụ chụp ảnh cho một studio. Hiện có xác thực, phân quyền, cấu hình studio, danh mục/gói chụp, portfolio, bài viết, Media, không gian làm việc cho nhiếp ảnh gia, đặt lịch với hai cách thanh toán toàn bộ: ngay khi đặt (giữ lịch 30 phút) hoặc sau buổi chụp, qua QR (sandbox khi chạy local).

## Yêu cầu

- Node.js 24 (xem `.node-version`; Node 23 không được Prisma 7 hỗ trợ)
- pnpm 11.17.0
- Docker Desktop hoặc Docker Engine với Compose

## Chạy local

```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env.local
pnpm install
pnpm infra:up
pnpm db:migrate
pnpm db:seed
pnpm db:seed:website
pnpm dev
```

Frontend: <http://localhost:3100>. API: <http://localhost:3101/api/v1>. Swagger: <http://localhost:3101/api/docs>. Mailpit: <http://localhost:8025>. Object storage S3 local: <http://localhost:9000>.

Seed tạo studio, ba danh mục, tám gói công khai và một số dịch vụ bổ sung mẫu với ảnh bìa demo. Để tạo tài khoản quản trị local lần đầu:

```bash
SEED_ADMIN_EMAIL=admin@example.local SEED_ADMIN_PASSWORD='your-strong-password' pnpm db:seed
```

Khách đăng ký tại `/register`. Admin mời nhiếp ảnh gia ở `/admin/photographers`; thư mời xuất hiện trong Mailpit. Nhiếp ảnh gia đặt mật khẩu qua liên kết trong thư rồi đăng nhập.

Để có dữ liệu Portfolio mẫu trong môi trường local, tạo tài khoản admin trước rồi chạy `pnpm db:seed:portfolio`. Lệnh này tải 29 ảnh vào S3 local và tạo 13 bộ ảnh, 3 NAG mẫu; chạy lại không tạo bản ghi trùng. Xem [hướng dẫn module Portfolio](docs/portfolio-module.md) để cấp mật khẩu tùy chọn cho NAG mẫu. Ảnh demo và nguồn ảnh được ghi tại [docs/demo-image-sources.md](docs/demo-image-sources.md). Nếu frontend không chạy tại `http://localhost:3100`, đặt `SEED_PUBLIC_ORIGIN` khi chạy `pnpm db:seed` để URL ảnh bìa gói chụp trỏ đúng origin.

Các khu vực Phase 1: `/services` (gói công khai), `/account` (khách hàng), `/staff` (nhiếp ảnh gia), `/admin` (studio, nhân sự và dịch vụ). API dùng access cookie ngắn hạn, refresh cookie xoay vòng và kiểm tra role trên backend.

Portfolio: `/portfolio` (công khai), `/staff/portfolio` (NAG) và `/admin/portfolio` (duyệt/quản lý). Xem [hướng dẫn module Portfolio](docs/portfolio-module.md) để cấu hình storage và API upload.

Bài viết: `/blog` (công khai) và `/admin/articles` (soạn thảo, xuất bản). Xem [hướng dẫn module bài viết](docs/articles-module.md) để áp dụng migration, sử dụng editor và API ảnh.

Media: `/admin/media` và `/staff/media` để tải ảnh riêng, tìm ảnh trong portfolio, buổi chụp và bài viết theo quyền; xem [hướng dẫn module Media](docs/media-module.md).

Website Builder: `/admin/website-builder/home` để sắp xếp section, sửa nội dung, xem trước, lưu nháp và xuất bản trang chủ. Chạy `pnpm db:seed:website` sau migration; seed không ghi đè nội dung đã chỉnh sửa. Xem [hướng dẫn triển khai Website Builder](docs/website-builder.md).

Album khách hàng: `/account/albums` để xem các bộ ảnh của mình, chọn ảnh preview, yêu cầu chỉnh sửa và tải ảnh thành phẩm sau bàn giao. Xem [hướng dẫn Album](docs/customer-albums.md).

Thành viên & phân quyền: `/admin/members` để mời quản trị viên hoặc nhiếp ảnh gia, đổi vai trò, khoá tài khoản, thu hồi phiên đăng nhập và xem ma trận quyền sinh trực tiếp từ guard của API. Xem [hướng dẫn module phân quyền](docs/members-module.md).

Đánh giá và hỗ trợ: khách đánh giá booking hoàn tất ở trang chi tiết đơn, gửi và theo dõi yêu cầu tại `/account/support`; admin kiểm duyệt tại `/admin/reviews` và xử lý ticket tại `/admin/support`. Xem [hướng dẫn module hậu mãi](docs/reviews-support.md).

Trợ lý AI tư vấn: widget trên trang công khai và `/account`, cấu hình tại `/admin/ai/settings`. Tắt mặc định; đặt `AI_CHAT_ENABLED=true` và `AI_ANTHROPIC_API_KEY`, hoặc `AI_CHAT_PROVIDER=openai` với `AI_OPENAI_API_KEY` (hoặc `AI_CHAT_PROVIDER=fake` để chạy demo không cần key). Xem [hướng dẫn module trợ lý AI](docs/ai-assistant-module.md) và [kế hoạch](docs/AI_ASSISTANT_PLAN.md).

Kho tri thức (RAG) cho trợ lý được quản lý tại `/admin/ai/knowledge`, với Playground và trang giám sát đi kèm.

- PostgreSQL cần extension pgvector. `infra/compose.yaml` đã build sẵn image có pgvector; sau khi kéo code, chạy `docker compose -f infra/compose.yaml build postgres` một lần.
- Embedding mặc định là OpenAI `text-embedding-3-small`, cần đặt `AI_OPENAI_API_KEY`.
- Đồng bộ nội dung website vào kho bằng `pnpm db:seed:knowledge` hoặc nút "Đồng bộ từ website".

Xem [hướng dẫn kho tri thức](docs/ai-knowledge-base.md).

Không gian nhiếp ảnh gia: `/staff/profile`, `/staff/schedule`, `/staff/bookings`; admin tạo và phân công ở `/admin/bookings`. Chạy `pnpm db:seed:shoots` để thêm 3 công việc mẫu trong local sau khi đã có NAG active. Xem [hướng dẫn không gian nhiếp ảnh gia](docs/photographer-workspace.md).

Lịch trống công khai của gói chụp được tính từ dữ liệu thật tại `GET /api/v1/availability`; trang chi tiết gói hiển thị các khung giờ tham khảo. Xem [phạm vi và giới hạn hiện tại](docs/availability-module.md).

Khách hàng đăng nhập có thể chọn dịch vụ bổ sung và tạo đơn tại `/booking`, xem lịch sử tại `/account/bookings`, hủy trước giờ chụp hoặc gửi yêu cầu đổi lịch. Admin quản lý add-on trong trang chỉnh sửa gói, cấu hình hạn đổi lịch và xử lý yêu cầu ở chi tiết đơn. API ghi nhận giá gói/add-on tại thời điểm đặt và kiểm tra xung đột slot trước khi xác nhận. Khi đặt, khách chọn thanh toán ngay hoặc sau buổi chụp; xem [hai cách thanh toán](docs/payment-options.md).

Đơn thanh toán ngay hiện QR ngay sau khi đặt và tự hủy nếu quá 30 phút chưa trả. Đơn thanh toán sau: khi nhiếp ảnh gia hoàn tất buổi chụp, admin hoặc người được phân công mở QR cho khách chuyển khoản **toàn bộ**. Webhook SePay (HMAC-SHA256 hoặc API Key) đối chiếu mã và số tiền, ghi nhận một lần; khách và nhân viên thấy trạng thái trong hệ thống. Local mặc định dùng sandbox (`PAYMENT_PROVIDER=sandbox`); đặt `PAYMENT_PROVIDER=sepay` và các biến `SEPAY_*` để dùng tài khoản thật. Admin đối soát giao dịch tại `/admin/payments`. Đơn đã trả trước bị hủy được hoàn theo mốc hủy của studio. Xem [hai cách thanh toán](docs/payment-options.md) và [chi tiết PaymentModule](docs/payment-module.md).

Kiểm tra dịch vụ:

```bash
curl http://localhost:3101/api/v1/health/live
curl http://localhost:3101/api/v1/health/ready
```

`live` kiểm tra tiến trình; `ready` truy vấn PostgreSQL và Redis. Cổng local là 5433 (PostgreSQL), 6380 (Redis), 1025 (SMTP Mailpit), 9000 (S3Proxy). Cấu hình local chỉ dùng để phát triển; thay mật khẩu, JWT secret, URL và CORS origin khi triển khai.

## Lệnh thường dùng

```bash
pnpm build
pnpm lint
pnpm format:check
pnpm test
pnpm test:e2e  # cần PostgreSQL, Redis và Mailpit đang chạy
pnpm db:migrate
pnpm infra:down
```

Prisma schema nằm ở `backend/prisma/schema.prisma`, migration trong `backend/prisma/migrations`. Dùng `pnpm db:migrate` cho thay đổi schema cần lưu lịch sử, không dùng `db push`.

## Tài liệu thiết kế đầy đủ

- [SRS Lumora](docs/SRS-Lumora.md): yêu cầu, luồng nghiệp vụ, quy tắc, phân quyền và kiểm thử nghiệm thu cho toàn sản phẩm.
- [Báo cáo thiết kế hệ thống](docs/bao-cao-thiet-ke-he-thong.md): kiến trúc, use case và lược đồ lớp đầy đủ, kèm giải thích từng use case và lớp.
- [Nguồn sơ đồ](docs/diagrams/README.md): cách cập nhật và dựng lại bốn hình SVG. Ba sơ đồ chính không chia theo phase.
- [Phân công song song](docs/phan-cong-song-song.md): hai nhiệm vụ Scheduling và Portfolio, phạm vi bàn giao và cách phối hợp khi merge.

## Git workspace

Repo workspace lưu các file cấu hình ở gốc và tham chiếu `frontend/`, `backend/` bằng Git submodule. Clone đầy đủ bằng:

```bash
git clone --recurse-submodules https://github.com/lumoraaaa/lumora-workspace.git
```

Khi làm việc trong một submodule, commit và push thay đổi ở repo đó trước, sau đó cập nhật commit tham chiếu trong repo workspace. Mỗi submodule vẫn giữ remote và lịch sử Git riêng.

## Cấu hình môi trường

Sao chép `backend/.env.example` thành `backend/.env` và `frontend/.env.example` thành `frontend/.env.local`, rồi chỉnh giá trị local. Cách đặt tên, biến production và bảng migration xem [hướng dẫn cấu hình](docs/configuration.md). `NEXT_PUBLIC_API_URL` được đóng vào frontend tại build time.

Website Builder đọc dữ liệu trang chủ trên Next.js server. Đặt thêm `API_INTERNAL_URL` ở runtime frontend, trỏ đến backend bằng hostname nội bộ nếu chạy container (ví dụ `http://backend:3101/api/v1`).
