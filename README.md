# Lumora

Nền tảng dịch vụ chụp ảnh cho một studio. Phase 1 đã có xác thực, phân quyền, cấu hình studio, hồ sơ nhiếp ảnh gia và danh mục/gói chụp. Đặt lịch, thanh toán và album sẽ được triển khai ở các phase sau.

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
pnpm dev
```

Frontend: <http://localhost:3100>. API: <http://localhost:3101/api/v1>. Swagger: <http://localhost:3101/api/docs>. Mailpit: <http://localhost:8025>.

Seed tạo studio, danh mục và hai gói công khai. Để tạo tài khoản quản trị local lần đầu:

```bash
SEED_ADMIN_EMAIL=admin@example.local SEED_ADMIN_PASSWORD='your-strong-password' pnpm db:seed
```

Khách đăng ký tại `/register`. Admin mời nhiếp ảnh gia ở `/admin/photographers`; thư mời xuất hiện trong Mailpit. Nhiếp ảnh gia đặt mật khẩu qua liên kết trong thư rồi đăng nhập.

Các khu vực Phase 1: `/services` (gói công khai), `/account` (khách hàng), `/staff` (nhiếp ảnh gia), `/admin` (studio, nhân sự và dịch vụ). API dùng access cookie ngắn hạn, refresh cookie xoay vòng và kiểm tra role trên backend.

Kiểm tra dịch vụ:

```bash
curl http://localhost:3101/api/v1/health/live
curl http://localhost:3101/api/v1/health/ready
```

`live` kiểm tra tiến trình; `ready` truy vấn PostgreSQL và Redis. Cổng local là 5433 (PostgreSQL), 6380 (Redis), 1025 (SMTP Mailpit). Cấu hình local chỉ dùng để phát triển; thay mật khẩu, JWT secret, URL và CORS origin khi triển khai.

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

## Git workspace

Repo workspace lưu các file cấu hình ở gốc và tham chiếu `frontend/`, `backend/` bằng Git submodule. Clone đầy đủ bằng:

```bash
git clone --recurse-submodules https://github.com/lumoraaaa/lumora-workspace.git
```

Khi làm việc trong một submodule, commit và push thay đổi ở repo đó trước, sau đó cập nhật commit tham chiếu trong repo workspace. Mỗi submodule vẫn giữ remote và lịch sử Git riêng.
