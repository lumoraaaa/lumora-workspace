# Deploy Lumora bằng Dokploy

Toàn bộ hệ thống chạy trong một service **Compose** của Dokploy, dựng từ repo `lumora-workspace` (kèm hai submodule `lumora-be`, `lumora-fe`):

| Service | Vai trò | Domain gợi ý | Cổng |
| --- | --- | --- | --- |
| `frontend` | Next.js | `lumora.example.com` | 3100 |
| `backend` | NestJS API, tự chạy `prisma migrate deploy` khi khởi động | `api.lumora.example.com` | 3101 |
| Cloudflare R2 | Kho ảnh (bên ngoài stack) | `<ACCOUNT_ID>.r2.cloudflarestorage.com` | — |
| `s3` | Tùy chọn: tự host kho ảnh bằng s3proxy thay cho R2 (`COMPOSE_PROFILES=local-s3`) | `s3.lumora.example.com` | 80 |
| `postgres` | PostgreSQL 17 + pgvector | không mở ra ngoài | — |
| `redis` | Redis 7 | không mở ra ngoài | — |
| `mailpit` | SMTP nội bộ, bắt email | tùy chọn `mail.lumora.example.com` | 8025 |

File liên quan: `docker-compose.dokploy.yml`, `deploy/backend.Dockerfile`, `deploy/frontend.Dockerfile`, `.dockerignore`.

## 1. Chuẩn bị

- VPS Ubuntu 22.04/24.04, tối thiểu 2 vCPU, 4 GB RAM (build Next.js tốn RAM), 30 GB đĩa. Mở cổng 80, 443 và 3000 (bảng điều khiển Dokploy).
- Một tên miền. Tạo bản ghi `A` trỏ về IP VPS: `lumora`, `api` (thêm `mail` nếu muốn xem email; thêm `s3` nếu tự host kho ảnh).
- Frontend và API phải là **subdomain của cùng một tên miền**. Cookie đăng nhập dùng `SameSite=Lax` nên khác tên miền sẽ không đăng nhập được.

Cài Dokploy trên VPS:

```bash
ssh root@<IP-VPS>
curl -sSL https://dokploy.com/install.sh | sh
```

Mở `http://<IP-VPS>:3000`, tạo tài khoản quản trị.

## 1b. Cloudflare R2

1. Cloudflare → R2 → **Create bucket**, tên ví dụ `lumora-media`. Backend production **không tự tạo bucket**.
2. R2 → **Manage API tokens** → Create API token, quyền **Object Read & Write**, giới hạn vào bucket trên. Lưu lại Access Key ID, Secret Access Key và endpoint `https://<ACCOUNT_ID>.r2.cloudflarestorage.com`.
3. Bucket → Settings → **CORS Policy**, dán (thay domain frontend):

```json
[
  {
    "AllowedOrigins": ["https://lumora.example.com"],
    "AllowedMethods": ["GET", "PUT", "HEAD"],
    "AllowedHeaders": ["Content-Type"],
    "MaxAgeSeconds": 3600
  }
]
```

Không cần bật Public access: ảnh được xem qua URL ký sẵn có thời hạn.

## 2. Kết nối GitHub

Settings → Git → GitHub → tạo GitHub App và cấp quyền cho **cả ba** repo `lumora-workspace`, `lumora-be`, `lumora-fe` (Dokploy cần đọc được submodule).

## 3. Tạo service Compose

1. Projects → Create Project `lumora` → Create Service → **Compose**.
2. Tab General:
   - Provider: GitHub, repo `lumora-workspace`, branch `main`.
   - Compose Path: `./docker-compose.dokploy.yml`.
   - Bật **Enable Submodules**.
   - Compose Type: Docker Compose (không dùng Stack vì stack không build image).

## 4. Biến môi trường

Tab Environment dùng **đúng tên biến của `backend/.env.example`**. Dokploy ghi chúng vào file `.env` cạnh compose; service `backend` nạp nguyên file (`env_file`). Thêm 2 biến riêng cho stack: `POSTGRES_PASSWORD` và `NEXT_PUBLIC_API_URL`. Compose tự đặt cho backend `DATABASE_URL` (ghép từ `POSTGRES_PASSWORD`), `REDIS_URL`, `NODE_ENV=production`, `PORT=3101`; khai báo các biến này trong Environment cũng bị ghi đè.

```env
# Ứng dụng
APP_PUBLIC_URL=https://lumora.example.com
CORS_ORIGIN=https://lumora.example.com
AUTH_JWT_SECRET=<openssl rand -hex 32>

# Database trong stack (chỉ chữ và số)
POSTGRES_PASSWORD=<openssl rand -hex 24>

# Frontend
NEXT_PUBLIC_API_URL=https://api.lumora.example.com/api/v1

# SePay (production bắt buộc)
PAYMENT_PROVIDER=sepay
PAYMENT_SEPAY_BANK_CODE=MBBank
PAYMENT_SEPAY_ACCOUNT_NUMBER=<số tài khoản>
PAYMENT_SEPAY_ACCOUNT_NAME=<TÊN CHỦ TÀI KHOẢN>
PAYMENT_SEPAY_PAYMENT_CODE_PREFIX=LMR
PAYMENT_SEPAY_REFUND_CODE_PREFIX=LMHT
PAYMENT_SEPAY_WEBHOOK_AUTH=apikey
PAYMENT_SEPAY_API_KEY=<trùng API Key nhập trên SePay>
PAYMENT_SEPAY_WEBHOOK_SECRET=
PAYMENT_SEPAY_QR_BASE_URL=https://qr.sepay.vn/img

# Email (mailpit trong stack)
MAIL_SMTP_HOST=mailpit
MAIL_SMTP_PORT=1025
MAIL_FROM=Lumora <no-reply@example.com>
# MP_UI_AUTH=admin:<mật khẩu>   # bắt buộc nếu gán domain cho mailpit

# Cloudflare R2
STORAGE_S3_ENDPOINT=https://<ACCOUNT_ID>.r2.cloudflarestorage.com
STORAGE_S3_REGION=auto
STORAGE_S3_BUCKET=lumora-media
STORAGE_S3_ACCESS_KEY=<R2 Access Key ID>
STORAGE_S3_SECRET_KEY=<R2 Secret Access Key>

# Trợ lý AI
AI_CHAT_ENABLED=false
AI_CHAT_PROVIDER=anthropic
AI_CHAT_MODEL=
AI_ANTHROPIC_API_KEY=
AI_EMBEDDING_PROVIDER=openai
AI_EMBEDDING_MODEL=text-embedding-3-small
AI_EMBEDDING_DIMENSIONS=1536
AI_OPENAI_API_KEY=
AI_RAG_INDEXER_ENABLED=false

# Seed (dùng khi chạy lệnh seed trong container)
SEED_PUBLIC_ORIGIN=https://lumora.example.com
```

Lưu ý:

- Dùng chuỗi hex cho `POSTGRES_PASSWORD` (ký tự đặc biệt làm hỏng `DATABASE_URL`).
- Postgres chỉ đọc `POSTGRES_PASSWORD` lần đầu khởi tạo volume. Đổi mật khẩu về sau phải chạy trong container postgres: `psql -U lumora -d lumora -c "ALTER USER lumora WITH PASSWORD '<mới>';"`, nếu không backend báo `P1000`.
- Backend ở production **từ chối khởi động** nếu thiếu cấu hình SePay, SMTP, S3, hoặc nếu `AI_RAG_INDEXER_ENABLED=true` mà không có `AI_OPENAI_API_KEY`.
- `NEXT_PUBLIC_API_URL` được đóng vào bundle frontend lúc build: đổi thì phải **Deploy lại**.
- Email đi vào mailpit trong stack, không tới người nhận thật (backend chưa hỗ trợ SMTP có đăng nhập).

## 5. Gán domain

Tab Domains → Add Domain cho từng service, bật HTTPS, Certificate: Let's Encrypt:

| Service | Host | Container Port | Path |
| --- | --- | --- | --- |
| frontend | `lumora.example.com` | 3100 | `/` |
| backend | `api.lumora.example.com` | 3101 | `/` |
| s3 (chỉ khi tự host, không dùng với R2) | `s3.lumora.example.com` | 80 | `/` |
| mailpit (tùy chọn) | `mail.lumora.example.com` | 8025 | `/` |

Không bật Isolated Deployments. Dokploy tự thêm nhãn Traefik và mạng `dokploy-network` cho service có domain.

## 6. Deploy

Bấm **Deploy**, theo dõi tab Deployments/Logs. Lần đầu mất khoảng 5–10 phút (build pgvector, cài phụ thuộc, build Next.js). Backend chạy migration trước khi lắng nghe.

Kiểm tra:

- `https://api.lumora.example.com/api/v1/health/live` trả 200.
- `https://api.lumora.example.com/api/docs` mở được Swagger.

## 7. Dữ liệu khởi tạo (chạy một lần)

Mở tab Monitoring/Terminal của service `backend` trong Dokploy (hoặc `docker exec` trên VPS), thư mục làm việc là `/app/backend`:

```bash
cd /app/backend
SEED_ADMIN_EMAIL=admin@lumora.example.com SEED_ADMIN_PASSWORD='<mật-khẩu-mạnh-12+-ký-tự>' pnpm db:seed
pnpm db:seed:website
pnpm db:seed:knowledge
```

- `db:seed:website` tạo nội dung trang chủ; thiếu bước này trang chủ báo lỗi.
- `db:seed:knowledge` đồng bộ nội dung website vào kho tri thức; chỉ lập chỉ mục được khi có `AI_OPENAI_API_KEY` và `AI_RAG_INDEXER_ENABLED=true`.
- **Không** chạy `pnpm seed`/`seed:fresh` (seed demo) trên production.

## 8. SePay

Trong my.sepay.vn → Webhooks, đặt URL `https://api.lumora.example.com/api/v1/payment-webhooks/sepay`, kiểu xác thực API Key trùng `PAYMENT_SEPAY_API_KEY`.

## 9. Cập nhật phiên bản

Push code lên các repo, cập nhật con trỏ submodule trong `lumora-workspace` rồi push, sau đó Deploy lại (hoặc bật Auto Deploy cho `lumora-workspace`). Dokploy chỉ thấy commit submodule mà repo gốc đang trỏ tới.

## 10. Sao lưu

Dữ liệu nằm trong volume `postgres_data`, `redis_data` (và `s3_data` nếu tự host ảnh). Sao lưu tối thiểu database:

```bash
docker exec $(docker ps -qf name=postgres) pg_dump -U lumora lumora | gzip > lumora-$(date +%F).sql.gz
```

Ảnh nằm trên Cloudflare R2 (hoặc volume `s3_data` nếu tự host).

## Tự host kho ảnh thay cho R2

Thêm vào Environment: `COMPOSE_PROFILES=local-s3`, `STORAGE_S3_ENDPOINT=https://s3.lumora.example.com`, `STORAGE_S3_REGION=us-east-1`, `STORAGE_S3_ACCESS_KEY`/`STORAGE_S3_SECRET_KEY` là chuỗi tự đặt; tạo bản ghi DNS `s3` và gán domain cho service `s3` cổng 80. Production không tự tạo bucket; với s3proxy, bucket là một thư mục trong volume nên tạo bằng: `docker exec $(docker ps -qf name=s3) mkdir -p /data/lumora-media`.

## Kiểm thử trước khi deploy

Đã kiểm tra trong môi trường phát triển: các bước của hai Dockerfile chạy được (cài phụ thuộc theo `--filter`, build backend, build frontend), `docker compose config` hợp lệ, backend khởi động ở `NODE_ENV=production` với bộ biến trên. Chưa build image thật và chưa deploy lên Dokploy. Có thể tự build thử trên máy có Docker:

```bash
cd ~/Documents/do-an-cnpm
docker compose -f docker-compose.dokploy.yml --env-file <file-env-thử> build
```
