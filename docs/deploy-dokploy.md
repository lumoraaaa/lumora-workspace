# Deploy Lumora bằng Dokploy

Toàn bộ hệ thống chạy trong một service **Compose** của Dokploy, dựng từ repo `lumora-workspace` (kèm hai submodule `lumora-be`, `lumora-fe`):

| Service | Vai trò | Domain gợi ý | Cổng |
| --- | --- | --- | --- |
| `frontend` | Next.js | `lumora.example.com` | 3100 |
| `backend` | NestJS API, tự chạy `prisma migrate deploy` khi khởi động | `api.lumora.example.com` | 3101 |
| `s3` | Kho ảnh tương thích S3 (s3proxy, lưu trên volume) | `s3.lumora.example.com` | 80 |
| `postgres` | PostgreSQL 17 + pgvector | không mở ra ngoài | — |
| `redis` | Redis 7 | không mở ra ngoài | — |
| `mailpit` | SMTP nội bộ, bắt email | tùy chọn `mail.lumora.example.com` | 8025 |

File liên quan: `docker-compose.dokploy.yml`, `deploy/backend.Dockerfile`, `deploy/frontend.Dockerfile`, `.dockerignore`.

## 1. Chuẩn bị

- VPS Ubuntu 22.04/24.04, tối thiểu 2 vCPU, 4 GB RAM (build Next.js tốn RAM), 30 GB đĩa. Mở cổng 80, 443 và 3000 (bảng điều khiển Dokploy).
- Một tên miền. Tạo 3 bản ghi `A` trỏ về IP VPS: `lumora`, `api`, `s3` (thêm `mail` nếu muốn xem email).
- Frontend và API phải là **subdomain của cùng một tên miền**. Cookie đăng nhập dùng `SameSite=Lax` nên khác tên miền sẽ không đăng nhập được.

Cài Dokploy trên VPS:

```bash
ssh root@<IP-VPS>
curl -sSL https://dokploy.com/install.sh | sh
```

Mở `http://<IP-VPS>:3000`, tạo tài khoản quản trị.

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

Tab Environment, dán và thay giá trị. Tạo chuỗi ngẫu nhiên bằng `openssl rand -hex 32` (chỉ dùng chữ và số cho mật khẩu Postgres để không phải mã hóa URL).

```env
APP_URL=https://lumora.example.com
API_URL=https://api.lumora.example.com
S3_URL=https://s3.lumora.example.com

POSTGRES_PASSWORD=<hex-ngẫu-nhiên>
AUTH_JWT_SECRET=<hex-ngẫu-nhiên-64-ký-tự>
S3_ACCESS_KEY=lumora
S3_SECRET_KEY=<hex-ngẫu-nhiên>
S3_BUCKET=lumora-media
MAIL_FROM=Lumora <no-reply@lumora.example.com>
# MAILPIT_UI_AUTH=admin:<mật-khẩu>   # bắt buộc nếu gán domain cho mailpit

# SePay (production bắt buộc)
PAYMENT_SEPAY_BANK_CODE=MBBank
PAYMENT_SEPAY_ACCOUNT_NUMBER=<số-tài-khoản>
PAYMENT_SEPAY_ACCOUNT_NAME=<TÊN CHỦ TÀI KHOẢN>
PAYMENT_SEPAY_WEBHOOK_AUTH=apikey
PAYMENT_SEPAY_API_KEY=<API key webhook đặt trong my.sepay.vn>

# Trợ lý AI (tùy chọn)
AI_CHAT_ENABLED=false
AI_CHAT_PROVIDER=anthropic
AI_ANTHROPIC_API_KEY=
AI_OPENAI_API_KEY=
AI_RAG_INDEXER_ENABLED=false
```

Lưu ý:

- Backend ở production **từ chối khởi động** nếu thiếu cấu hình SePay, SMTP, S3 hoặc nếu bật indexer RAG (`AI_RAG_INDEXER_ENABLED=true`) mà không có `AI_OPENAI_API_KEY`.
- `API_URL` được đóng vào bundle frontend lúc build. Đổi domain API thì phải **Deploy lại** để build lại frontend.
- Email gửi qua `mailpit` trong stack: email không đi tới người nhận thật mà nằm trong giao diện mailpit. Backend hiện chưa hỗ trợ SMTP có đăng nhập (Gmail, Resend…).

## 5. Gán domain

Tab Domains → Add Domain cho từng service, bật HTTPS, Certificate: Let's Encrypt:

| Service | Host | Container Port | Path |
| --- | --- | --- | --- |
| frontend | `lumora.example.com` | 3100 | `/` |
| backend | `api.lumora.example.com` | 3101 | `/` |
| s3 | `s3.lumora.example.com` | 80 | `/` |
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

Dữ liệu nằm trong volume `postgres_data`, `s3_data`, `redis_data`. Sao lưu tối thiểu database:

```bash
docker exec $(docker ps -qf name=postgres) pg_dump -U lumora lumora | gzip > lumora-$(date +%F).sql.gz
```

và thư mục volume `s3_data` (ảnh).

## Kiểm thử trước khi deploy

Đã kiểm tra trong môi trường phát triển: các bước của hai Dockerfile chạy được (cài phụ thuộc theo `--filter`, build backend, build frontend), `docker compose config` hợp lệ, backend khởi động ở `NODE_ENV=production` với bộ biến trên. Chưa build image thật và chưa deploy lên Dokploy. Có thể tự build thử trên máy có Docker:

```bash
cd ~/Documents/do-an-cnpm
docker compose -f docker-compose.dokploy.yml --env-file <file-env-thử> build
```
