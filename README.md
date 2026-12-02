# Lumora

**Nền tảng đặt lịch và quản lý dịch vụ chụp ảnh trực tuyến tích hợp trí tuệ nhân tạo** — đồ án ngành Công nghệ phần mềm tại Trường Đại học Giao thông vận tải TP. Hồ Chí Minh (UTH).

Website: [lumora.kdigital.vn](https://lumora.kdigital.vn/) · [Frontend](https://github.com/lumoraaaa/lumora-fe) · [Backend](https://github.com/lumoraaaa/lumora-be) · [Tài liệu kỹ thuật](docs/README.md)

Workspace chứa cấu hình phát triển và triển khai, hai Git submodule, migration/seed, sơ đồ và tài liệu. Sản phẩm hiện có trang công khai, tài khoản khách hàng, không gian nhiếp ảnh gia và quản trị viên; đặt lịch và thanh toán toàn bộ bằng hai lựa chọn (trả ngay hoặc sau buổi chụp); album giao ảnh, portfolio, bài viết, Website Builder và trợ lý AI tư vấn chỉ đọc dữ liệu nghiệp vụ.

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

## Demo data

Bộ seed demo chỉ chạy với `NODE_ENV=development` hoặc `test`, PostgreSQL `lumora` và S3 trên máy local. Cần chạy migration, seed cơ sở và bật `pnpm infra:up` trước. Không chạy bộ seed này trên production.

```bash
pnpm db:seed
pnpm seed -- --preset=small       # Khoảng 60 booking để thử nhanh
pnpm seed:fresh -- --preset=demo # Làm mới riêng dữ liệu demo và tạo khoảng 800 booking
pnpm seed:verify                # Đếm bảng, kiểm tra lịch, tiền, review, FK
```

`seed` chạy lại không nhân đôi bản ghi. `seed:fresh` chỉ xóa các booking mang mã `LM-DEMO-*`, ảnh và dữ liệu phụ thuộc của chúng, ghi chú CRM và ngày nghỉ có đánh dấu demo; giữ nguyên dữ liệu khác. Gói dịch vụ, portfolio, bài viết và tài khoản demo được giữ và dùng lại. `demo` tạo khoảng 150 khách, 8 nhiếp ảnh gia active trên database local hiện tại, 25 gói, 800 booking tổng cộng, khoảng 300 review, hơn 700 ảnh booking, 20 portfolio và 8 bài viết. Con số chính xác phụ thuộc dữ liệu đã có. Dữ liệu tĩnh nằm ở `backend/prisma/demo/`; ảnh booking dùng S3 local.

Seed local tạo tài khoản demo cho ba role. Đặt `SEED_DEMO_PASSWORD` khi seed; không dùng tài khoản hoặc mật khẩu demo trên production. Chỉ cấp tài khoản trải nghiệm giới hạn quyền qua kênh riêng và không công khai thông tin đăng nhập quản trị của website triển khai.

Kịch bản demo 5 phút theo màn hình hiện có:

1. Đăng nhập Admin, mở `/admin` để xem booking, doanh thu và công việc gần đây; vào `/admin/bookings` lọc trạng thái và `/admin/customers` xem khách quen.
2. Mở một booking hoàn tất, đối chiếu gói và dịch vụ thêm với tổng tiền; chuyển sang `/admin/payments`, `/admin/invoices` và `/admin/reviews`.
3. Đăng nhập nhiếp ảnh gia, mở `/staff/schedule` xem lịch hôm nay, `/staff/bookings` xem việc được giao và `/staff/profile` xem thiết bị.
4. Đăng nhập khách, mở `/account/bookings` xem lịch sắp tới và lịch đã hoàn tất; vào `/account/albums` xem ảnh, rồi `/account/support` xem yêu cầu hỗ trợ.
5. Mở `/services`, `/portfolio` và `/blog` để giới thiệu phần nội dung công khai.

Seed tuân theo cách thanh toán hiện có: trả **toàn bộ** ngay hoặc sau buổi chụp, không tạo cọc hay mã khuyến mãi. Hệ thống không có trạng thái `NO_SHOW`, phân bổ lịch theo chi nhánh/phòng, hoa hồng và các role makeup, retoucher, lễ tân; seed không tạo dữ liệu giả cho những mục này.

Admin quản lý địa chỉ cơ sở chính và các chi nhánh hiển thị tại **Thông tin studio → Liên hệ** (`/admin/settings`). Bấm **Thêm chi nhánh**, nhập tên và địa chỉ rồi **Lưu thay đổi**; footer public sẽ hiển thị danh sách này. Chi nhánh ở đây là thông tin liên hệ, chưa tham gia phân bổ lịch đặt chụp. Khi triển khai bản này lên môi trường khác, chạy `prisma migrate deploy` cho backend trước khi cập nhật ứng dụng.

### Ảnh studio có ghi nguồn

Chạy công cụ tại [tools/fetch_images/README.md](tools/fetch_images/README.md) để tải, kiểm tra và duyệt ảnh; sau đó chạy `cd backend && pnpm seed:imagery`. Lệnh chỉ hoạt động với PostgreSQL `lumora` trên máy local và S3 local hoặc Cloudflare R2 được cấp quyền. Nó tạo 4 portfolio demo từ 68 ảnh đã duyệt, 3 album bàn giao cho booking demo đã hoàn tất, gắn 21 cover gói phù hợp (gồm 11 ảnh từ nhiếp ảnh gia/studio Việt Nam), thay ảnh mặc định của trang chủ khi bản Website Builder chưa được Admin chỉnh sửa, và tạo trang `/photo-credits`. Chạy `pnpm seed:imagery:verify` để kiểm tra object storage và số ảnh. Nếu chạy `seed:fresh` sau đó, hãy chạy lại `seed:imagery` để phục hồi album booking demo.

E2E có các ca sửa/xóa fixture nên phải dùng database riêng; runner sẽ từ chối database `lumora` đang chứa demo data:

```bash
docker exec infra-postgres-1 createdb -U lumora lumora_e2e_demo
DATABASE_URL=postgresql://lumora:lumora_local@localhost:5433/lumora_e2e_demo pnpm --filter backend exec prisma migrate deploy
DATABASE_URL=postgresql://lumora:lumora_local@localhost:5433/lumora_e2e_demo AI_OPENAI_API_KEY='' AI_CHAT_PROVIDER=fake pnpm test:e2e
docker exec infra-postgres-1 dropdb -U lumora lumora_e2e_demo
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

Trợ lý AI tư vấn: widget trên trang công khai và `/account`, cấu hình tại `/admin/ai/settings`. Tắt mặc định; đặt `AI_CHAT_ENABLED=true` và `AI_ANTHROPIC_API_KEY`, hoặc `AI_CHAT_PROVIDER=openai` với `AI_OPENAI_API_KEY` (hoặc `AI_CHAT_PROVIDER=fake` chỉ trên local/test). Xem [hướng dẫn module trợ lý AI](docs/ai-assistant-module.md) và [kế hoạch](docs/AI_ASSISTANT_PLAN.md).

Kho tri thức (RAG) cho trợ lý được quản lý tại `/admin/ai/knowledge`, với Playground và trang giám sát đi kèm.

- PostgreSQL cần extension pgvector. `infra/compose.yaml` đã build sẵn image có pgvector; sau khi kéo code, chạy `docker compose -f infra/compose.yaml build postgres` một lần.
- Embedding mặc định là OpenAI `text-embedding-3-small`, cần đặt `AI_OPENAI_API_KEY`.
- Đồng bộ nội dung website vào kho bằng `pnpm db:seed:knowledge` hoặc nút "Đồng bộ từ website".

Xem [hướng dẫn kho tri thức](docs/ai-knowledge-base.md).

Không gian nhiếp ảnh gia: `/staff/profile`, `/staff/schedule`, `/staff/bookings`; admin tạo và phân công ở `/admin/bookings`. Chạy `pnpm db:seed:shoots` để thêm 3 công việc mẫu trong local sau khi đã có NAG active. Xem [hướng dẫn không gian nhiếp ảnh gia](docs/photographer-workspace.md).

Lịch trống công khai của gói chụp được tính từ dữ liệu thật tại `GET /api/v1/availability`; trang chi tiết gói hiển thị các khung giờ tham khảo. Xem [phạm vi và giới hạn hiện tại](docs/availability-module.md).

Khách hàng đăng nhập có thể chọn dịch vụ bổ sung và tạo đơn tại `/booking`, xem lịch sử tại `/account/bookings`, hủy trước giờ chụp hoặc gửi yêu cầu đổi lịch. Admin quản lý add-on trong trang chỉnh sửa gói, cấu hình hạn đổi lịch và xử lý yêu cầu ở chi tiết đơn. API ghi nhận giá gói/add-on tại thời điểm đặt và kiểm tra xung đột slot trước khi xác nhận. Khi đặt, khách chọn thanh toán ngay hoặc sau buổi chụp; xem [hai cách thanh toán](docs/payment-options.md).

Đơn thanh toán ngay hiện QR ngay sau khi đặt và tự hủy nếu quá 30 phút chưa trả. Đơn thanh toán sau: khi nhiếp ảnh gia hoàn tất buổi chụp, admin hoặc người được phân công mở QR cho khách chuyển khoản **toàn bộ**. Webhook SePay (HMAC-SHA256 hoặc API Key) đối chiếu mã và số tiền, ghi nhận một lần; khách và nhân viên thấy trạng thái trong hệ thống. Local mặc định dùng sandbox (`PAYMENT_PROVIDER=sandbox`); production dùng `PAYMENT_PROVIDER=sepay` và các biến `PAYMENT_SEPAY_*` trong [mẫu môi trường backend](https://github.com/lumoraaaa/lumora-be/blob/main/.env.example). Admin đối soát giao dịch tại `/admin/payments`. Đơn đã trả trước bị hủy được hoàn theo mốc hủy của studio. Xem [hai cách thanh toán](docs/payment-options.md) và [chi tiết PaymentModule](docs/payment-module.md).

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
pnpm test:e2e  # cần PostgreSQL, Redis, Mailpit và DATABASE_URL trỏ tới database lumora_e2e* riêng
pnpm db:migrate
pnpm infra:down
```

Prisma schema nằm ở `backend/prisma/schema.prisma`, migration trong `backend/prisma/migrations`. Dùng `pnpm db:migrate` cho thay đổi schema cần lưu lịch sử, không dùng `db push`.

## Tài liệu thiết kế đầy đủ

- [Chỉ mục tài liệu kỹ thuật](docs/README.md): kiến trúc, cơ sở dữ liệu, UML, nghiệp vụ, API, AI, kiểm thử, triển khai và hướng dẫn sử dụng.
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
