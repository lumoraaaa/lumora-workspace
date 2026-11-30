# Cấu hình môi trường Lumora

Backend đọc `backend/.env` qua `dotenv`, xác thực bằng Zod khi nạp cấu hình và cung cấp các nhóm typed config bằng `@nestjs/config` (`src/config`). Biến `DATABASE_URL`, `REDIS_URL` và `AUTH_JWT_SECRET` luôn bắt buộc. Các giá trị mặc định phục vụ local được ghi trong `backend/.env.example`; production phải khai báo URL công khai, CORS, mail, S3 và SePay rõ ràng. Lỗi cấu hình chỉ liệt kê tên biến, không in giá trị.

Frontend hiện gọi API trực tiếp từ browser và không có Route Handler/proxy API. `NEXT_PUBLIC_API_URL` là URL tuyệt đối, gồm `/api/v1`, truy cập được từ trình duyệt. Next.js đóng giá trị này vào client bundle lúc **build**. Khi đổi domain API, build lại image frontend; đặt biến runtime trên container frontend sẽ không đổi URL đã đóng trong bundle. Không đặt secret trong biến `NEXT_PUBLIC_*` hoặc build args. Nếu sau này thêm SSR/proxy, đặt URL nội bộ trong module có `server-only` và chỉ dùng trên server.

## Migration trước khi deploy

1. Trên Dokploy hoặc secret store, thêm tên mới với **cùng giá trị** tên cũ theo bảng dưới. Không xóa tên cũ cho tới khi image mới được triển khai. Cập nhật cấu hình app trong một lần deploy đồng bộ; phiên bản mới không đọc alias cũ.
2. Backend: cấu hình production bắt buộc `NODE_ENV=production`, `DATABASE_URL`, `REDIS_URL`, `APP_PUBLIC_URL`, `CORS_ORIGIN`, `AUTH_JWT_SECRET`, `MAIL_SMTP_HOST`, `MAIL_SMTP_PORT`, `MAIL_FROM`, `PAYMENT_PROVIDER=sepay`, `PAYMENT_SEPAY_BANK_CODE`, `PAYMENT_SEPAY_ACCOUNT_NUMBER`, `PAYMENT_SEPAY_ACCOUNT_NAME`, `PAYMENT_SEPAY_WEBHOOK_AUTH`, và `PAYMENT_SEPAY_WEBHOOK_SECRET` **hoặc** `PAYMENT_SEPAY_API_KEY` theo kiểu auth; `STORAGE_S3_ENDPOINT`, `STORAGE_S3_BUCKET`, `STORAGE_S3_ACCESS_KEY`, `STORAGE_S3_SECRET_KEY` (nên khai báo cả `STORAGE_S3_REGION`). Nếu bật AI Chat dùng Anthropic, đặt `AI_ANTHROPIC_API_KEY`. Nếu dùng OpenAI embedding cho AI Chat hoặc indexer production, đặt `AI_OPENAI_API_KEY`. Đặt `AI_RAG_INDEXER_ENABLED=false` trên instance không chạy indexer.
3. Frontend: đặt `NEXT_PUBLIC_API_URL` ở **build environment** và build lại. Không có secret frontend. CORS origin phải khớp origin frontend và cookie cần HTTPS ở production.
4. Kiểm tra health API, đăng nhập, gửi mail, signed upload S3, webhook SePay và AI trước khi xóa tên cũ khỏi secret store. Các webhook SePay bên ngoài vẫn giữ nguyên URL API và payload.

| Tên cũ | Tên mới |
| --- | --- |
| `FRONTEND_ORIGIN` | `CORS_ORIGIN` |
| `APP_URL` | `APP_PUBLIC_URL` |
| `JWT_SECRET` | `AUTH_JWT_SECRET` |
| `PAYMENT_WEBHOOK_SECRET` | `PAYMENT_SANDBOX_WEBHOOK_SECRET` |
| `SEPAY_*` | `PAYMENT_SEPAY_*` (giữ nguyên phần hậu tố) |
| `SMTP_HOST`, `SMTP_PORT` | `MAIL_SMTP_HOST`, `MAIL_SMTP_PORT` |
| `S3_*` | `STORAGE_S3_*` (giữ nguyên phần hậu tố) |
| `AI_ENABLED`, `AI_PROVIDER`, `AI_MODEL`, `AI_REQUEST_TIMEOUT_MS` | `AI_CHAT_ENABLED`, `AI_CHAT_PROVIDER`, `AI_CHAT_MODEL`, `AI_CHAT_REQUEST_TIMEOUT_MS` |
| `AI_INDEXER_ENABLED` | `AI_RAG_INDEXER_ENABLED` |

`NODE_ENV`, `PORT`, `DATABASE_URL`, `REDIS_URL`, `PAYMENT_PROVIDER`, `MAIL_FROM`, `AI_EMBEDDING_*`, `AI_ANTHROPIC_*`, `AI_OPENAI_*` và `NEXT_PUBLIC_API_URL` giữ nguyên. `PAYMENT_SANDBOX_WEBHOOK_SECRET` là tùy chọn và chỉ dùng với sandbox; nếu thiếu, sandbox tiếp tục dùng `AUTH_JWT_SECRET`. Mã prefix SePay vẫn mặc định `LMR`/`LMHT` và không được chồng nhau.

`infra/compose.yaml` chỉ chạy PostgreSQL, Redis, Mailpit, S3Proxy cho local. Backend/Frontend chạy trên host nên dùng `localhost` và port ánh xạ. Nếu container hóa app, `DATABASE_URL` dùng hostname `postgres`, `REDIS_URL` dùng `redis`, mail dùng `mailpit`. S3 signed URL phải có endpoint mà browser cũng truy cập được; không đổi endpoint đó sang hostname nội bộ nếu browser không resolve được. Repository hiện không chứa Dockerfile của ứng dụng, workflow GitHub Actions hay cấu hình Dokploy; cần cập nhật các biến trên thủ công ở nơi triển khai. Không thấy GitHub Secrets nào được tham chiếu trong repository.

Migration kho tri thức yêu cầu PostgreSQL có extension `pgvector`. Với container local tạo trước khi có Dockerfile mới, chạy `docker compose -f infra/compose.yaml up -d --build postgres` trước khi áp dụng migration AI. Thao tác này dùng lại volume dữ liệu hiện có; nên sao lưu database trước khi nâng cấp một môi trường đang có dữ liệu quan trọng.
