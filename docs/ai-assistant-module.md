# Trợ lý AI tư vấn khách hàng

Trạng thái: **Phase 0 + Phase 1** của [kế hoạch](AI_ASSISTANT_PLAN.md). Trợ lý tra cứu chính sách và hướng dẫn bằng kho tri thức (RAG). Xem [kho tri thức](ai-knowledge-base.md). Trợ lý chỉ **đọc**: tư vấn gói chụp, lịch trống, chi phí dự kiến, thông tin studio và cách liên hệ nhân viên. Trợ lý không tạo, đổi hay hủy lịch hẹn; khách tự đặt ở trang `/booking`. Đặt lịch qua chat có xác nhận thuộc Phase 2.

## Bật trên máy local

1. Áp dụng migration `20261129200000_ai_assistant`: `pnpm db:migrate`.
2. Trong `backend/.env`:
   - Dùng Claude thật: `AI_CHAT_ENABLED=true`, `AI_CHAT_PROVIDER=anthropic`, `AI_CHAT_MODEL=claude-haiku-5-5`, `AI_ANTHROPIC_API_KEY=<key>`.
   - Dùng OpenAI: `AI_CHAT_ENABLED=true`, `AI_CHAT_PROVIDER=openai`, `AI_OPENAI_API_KEY=<key>`; để trống `AI_CHAT_MODEL` để dùng `gpt-6-luna`. Khoá này dùng chung với embedding của kho tri thức.
   - Hoặc chạy demo không cần key: `AI_CHAT_ENABLED=true`, `AI_CHAT_PROVIDER=fake`, `AI_CHAT_MODEL=fake`. Kịch bản demo chỉ hiện danh sách gói hoặc thông tin liên hệ.
3. Khởi động lại backend. Widget "Tư vấn cùng Lumora" xuất hiện ở góc phải dưới các trang công khai và `/account`; nó ẩn ở `/admin`, `/staff`, `/pay/`.
4. Admin chỉnh tại **AI & Tự động hóa → Trợ lý AI** (`/admin/ai/settings`): bật/tắt, cho phép khách chưa đăng nhập, model, giới hạn số lượt, ngân sách ngày và ngân sách mỗi cuộc trò chuyện.

Trợ lý chỉ hoạt động khi đủ cả ba điều kiện: `AI_CHAT_ENABLED=true`, công tắc admin bật, và nhà cung cấp có API key. Thiếu điều kiện nào thì `GET /api/v1/ai/status` trả `enabled: false` và widget không hiển thị. Production từ chối `AI_CHAT_PROVIDER=fake`.

## Nhà cung cấp OpenAI

Admin có thể chuyển giữa Anthropic và OpenAI ngay tại `/admin/ai/settings`; nhà cung cấp chưa có API key được ghi "chưa có key" và trợ lý sẽ tắt cho tới khi có key. Khi đổi nhà cung cấp mà không chọn model, hệ thống tự dùng model mặc định của nhà cung cấp đó để không gửi nhầm tên model Claude sang OpenAI.

- Adapter `providers/openai.provider.ts` gọi **Responses API** (`POST /v1/responses`, stream SSE, `store: false`) vì các model GPT mới chỉ hỗ trợ gọi công cụ qua API này. Lời nhắc hệ thống phần cố định được đặt trước để tận dụng bộ nhớ đệm prompt tự động của OpenAI.
- Model gợi ý: `gpt-6-luna` (mặc định, rẻ nhất) và `gpt-6.1-terra`. Có thể nhập tên model khác; nhớ khai giá trong bảng giá model để tính ngân sách đúng.
- Model suy luận (GPT-5 trở lên, dòng o) không nhận temperature: adapter bỏ temperature, đặt mức suy luận `low` và cộng thêm 2.048 token vào giới hạn đầu ra cho phần suy luận. Nếu model từ chối một tham số tùy chọn (temperature/reasoning), adapter tự gửi lại một lần không có tham số đó.
- Giá mặc định (USD / 1 triệu token, kiểm tra ngày 30/11/2026): `gpt-6-luna` 0,10 vào / 0,01 vào đã cache / 0,50 ra; `gpt-6.1-terra` 1 / 0,05 / 5. Prompt trên 272K token tính 2× giá vào và 1,5× giá ra.
- `AI_OPENAI_BASE_URL` có thể trỏ tới cổng tương thích OpenAI có hỗ trợ Responses API.

## Kiến trúc

```
frontend/components/ai-assistant/   widget, block UI (thẻ gói, lịch trống, chi phí, liên hệ)
frontend/hooks/use-ai-chat.ts       trạng thái hội thoại, đọc stream SSE
frontend/lib/ai-assistant.ts        kiểu dữ liệu và client
frontend/app/admin/ai/settings      trang cấu hình
backend/src/modules/ai/
  ai.controller.ts                  /ai/* (SSE) và /admin/ai/settings
  orchestrator/                     vòng lặp tool, system prompt, guardrail
  providers/                        LlmProvider: Anthropic, OpenAI (fetch, không SDK), Fake; bảng giá
  tools/                            tool đọc dữ liệu từ Catalog/Availability/Studio
  ai-settings.service.ts            cấu hình hiệu lực (env + DB)
  ai-limits.service.ts              rate limit, khóa lượt, ngân sách ngày (Redis)
  ai-conversations.service.ts       hội thoại, cookie khách vãng lai
```

Tool hiện có: `search_packages`, `get_package_detail`, `quote_booking`, `check_availability`, `get_studio_info`, `request_human_support` (chế độ hiển thị liên hệ), và `search_studio_knowledge` (tra cứu kho tri thức có trích nguồn, xem [ai-knowledge-base.md](ai-knowledge-base.md)). Tool gọi lại service sẵn có (`CatalogService`, `AvailabilityService`, `StudioService`) và hàm tính giá dùng chung `computeBookingQuote` (`bookings/booking-quote.ts`, cũng được `BookingsService.create` sử dụng).

Giá, lịch trống, chi phí hiển thị trong **thẻ do server dựng từ kết quả tool**; model chỉ viết lời dẫn. Sau mỗi câu trả lời, `groundingFlags` đối chiếu số tiền và giờ trong văn bản với dữ liệu tool và tin nhắn của khách. Số không khớp hoặc câu khẳng định "đã đặt lịch" được gắn cờ (`AiMessage.groundingFlags`), và câu trả lời có thêm dòng lưu ý cho khách.

## API

| Phương thức | Đường dẫn | Quyền | Mô tả |
| --- | --- | --- | --- |
| `GET` | `/api/v1/ai/status` | Công khai | Trợ lý có bật không, lời chào, gợi ý |
| `POST` | `/api/v1/ai/conversations` | Khách / CUSTOMER / ADMIN | Tạo hội thoại; khách vãng lai nhận cookie `lumora_ai_guest` |
| `GET` | `/api/v1/ai/conversations/current` | Chủ hội thoại | Hội thoại còn hoạt động trong 24 giờ gần nhất |
| `GET` | `/api/v1/ai/conversations/:id/messages` | Chủ hội thoại | Lịch sử (văn bản đã che dữ liệu cá nhân + thẻ) |
| `POST` | `/api/v1/ai/conversations/:id/messages` | Chủ hội thoại | Gửi `{ text }`, trả `text/event-stream` |
| `POST` | `/api/v1/ai/conversations/:id/stop` | Chủ hội thoại | Dừng lượt đang trả lời |
| `GET`/`PATCH` | `/api/v1/admin/ai/settings` | ADMIN | Cấu hình; không bao giờ trả API key |

Sự kiện SSE: `message.start`, `text.delta`, `tool.status`, `ui.block`, `quick_replies`, `message.end`, `error` (kèm `fallback` là các thẻ liên kết gói chụp, đặt lịch và liên hệ studio). Nhiếp ảnh gia nhận `403`. Route dùng `@OptionalAuth()` (`auth.decorators.ts`): phiên hợp lệ thì nhận diện khách, không có phiên thì coi là khách vãng lai. Hội thoại khách vãng lai được gắn vào tài khoản ở lần chat đầu tiên sau khi đăng nhập; sau khi đăng xuất, trình duyệt không xem được hội thoại đó nữa.

## Giới hạn và an toàn

- Rate limit (Redis): 30 tin/10 phút và 300 tin/ngày theo IP; 20 tin/10 phút và 150 tin/ngày theo khách; tạo tối đa 10 hội thoại/giờ. Mỗi hội thoại chỉ chạy một lượt tại một thời điểm (`409` nếu gửi chồng).
- Mỗi tin nhắn: tối đa 1.000 ký tự, 6 lần tra cứu, 5 lần gọi model. Mỗi hội thoại: tối đa 40 tin. Ngân sách mặc định 0,1 USD/hội thoại và 5 USD/ngày (theo ngày giờ Việt Nam). Vượt giới hạn thì trợ lý chuyển sang chế độ dự phòng, chỉ hiện liên kết và thông tin liên hệ.
- Tin nhắn lưu trong DB đã che email, số điện thoại và dãy số dài (`orchestrator/guards.ts → redact`).
- Quy tắc an toàn nằm trong code (`system-prompt.ts`), không nằm trong phần admin chỉnh được.
- Phạm vi chủ đề (Tự do / Linh hoạt / Cân bằng / Nghiêm ngặt) do admin chọn; câu ngoài phạm vi bị chặn trước khi tra cứu hay stream. Chi tiết: [ai-scope-strictness.md](ai-scope-strictness.md).
- Khi deploy sau reverse proxy, cần cấu hình `trust proxy` để rate limit theo IP đúng (mục 11.1 của kế hoạch).

## Kiểm thử

```bash
pnpm --filter backend test                  # unit: thời gian VN, giá, provider, guardrail
pnpm --filter backend test:e2e              # gồm test/ai-chat.e2e-spec.ts (FakeProvider)
# Đánh giá model thật (cần DB đã seed, có NAG có ca làm, Redis, API key):
AI_CHAT_ENABLED=true AI_CHAT_PROVIDER=anthropic AI_CHAT_MODEL=claude-haiku-5-5 AI_ANTHROPIC_API_KEY=... pnpm --filter backend ai:eval
```

Bộ eval nằm ở `backend/test/ai-evals/cases.json` (16 ca tiếng Việt: tư vấn, ngày tương đối, đa lượt, khuyến mãi, chặn khẳng định đặt lịch, prompt injection, ngoài phạm vi, chuyển nhân viên). Báo cáo được ghi vào `backend/test/ai-evals/reports/` (đã gitignore). Chạy lại bộ eval mỗi khi đổi model hoặc prompt.
