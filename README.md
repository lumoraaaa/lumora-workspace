# Lumora

Nền tảng đặt lịch và quản lý dịch vụ chụp ảnh cho một studio. Phase 0 gồm pnpm workspace, Next.js, NestJS, PostgreSQL, Redis, Prisma và OpenAPI. Chưa có bảng hay API nghiệp vụ; migration đầu tiên sẽ được tạo cùng dữ liệu lõi ở Phase 1.

## Yêu cầu

- Node.js 24 (xem `.node-version`; Node 23 không được Prisma 7 hỗ trợ)
- pnpm 11.17.0
- Docker Desktop hoặc Docker Engine với Compose

## Chạy local

```bash
cp backend/.env.example backend/.env
pnpm install
pnpm infra:up
pnpm db:generate
pnpm dev
```

Frontend: <http://localhost:3100>. API: <http://localhost:3101/api/v1>. Swagger: <http://localhost:3101/api/docs>.

Kiểm tra dịch vụ:

```bash
curl http://localhost:3101/api/v1/health/live
curl http://localhost:3101/api/v1/health/ready
```

`live` kiểm tra tiến trình; `ready` truy vấn PostgreSQL và Redis. Cổng local là 5433 (PostgreSQL) và 6380 (Redis), tránh trùng dịch vụ mặc định trên máy. Cấu hình local chỉ dùng để phát triển; thay mật khẩu, URL và CORS origin khi triển khai.

## Lệnh thường dùng

```bash
pnpm build
pnpm lint
pnpm test
pnpm test:e2e  # cần PostgreSQL và Redis đang chạy
pnpm db:migrate
pnpm infra:down
```

Prisma schema nằm ở `backend/prisma/schema.prisma`. `pnpm db:migrate` chạy `prisma migrate dev` từ thư mục backend; Phase 0 chưa có model nên chưa tạo migration. Không dùng `db push` cho thay đổi schema cần lưu lại.

## Git workspace

Repo workspace lưu các file cấu hình ở gốc và tham chiếu `frontend/`, `backend/` bằng Git submodule. Clone đầy đủ bằng:

```bash
git clone --recurse-submodules https://github.com/lumoraaaa/lumora-workspace.git
```

Khi làm việc trong một submodule, commit và push thay đổi ở repo đó trước, sau đó cập nhật commit tham chiếu trong repo workspace. Mỗi submodule vẫn giữ remote và lịch sử Git riêng.
