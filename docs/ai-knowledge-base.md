# Kho tri thức và RAG cho trợ lý AI

Trợ lý AI ([module trợ lý](ai-assistant-module.md)) trả lời câu hỏi về chính sách, quy trình và hướng dẫn bằng cách tra cứu kho tri thức của studio. Phần này không thay chatbot hiện có. Nó thêm tool `search_studio_knowledge` vào vòng lặp Function Calling đang chạy.

Kho tri thức **không** chứa giá dịch vụ, lịch trống, khuyến mãi, thông tin khách hàng hay dữ liệu giao dịch. Các dữ liệu này vẫn lấy qua tool riêng (`search_packages`, `quote_booking`, `check_availability`…), đọc trực tiếp từ hệ thống tại thời điểm hỏi.

## Luồng xử lý

```
Tài liệu (nhập tay / FAQ / tệp MD-TXT / đồng bộ website)
  → AiKnowledgeDocumentVersion (mỗi lần sửa nội dung = 1 phiên bản)
  → Chuẩn hóa (normalize.ts)
  → Chia đoạn (chunker.ts)
  → Embedding theo lô (embeddings/*)
  → AiKnowledgeChunk.embedding (cột pgvector)
  → Truy xuất: cosine + từ khóa (knowledge-retrieval.service.ts)
  → Tool search_studio_knowledge trả đoạn kèm citationId [K1]…
  → Model viết câu trả lời có trích nguồn → kiểm tra trích dẫn → block "sources"
```

Không dùng LangChain hay vector DB riêng. Vector nằm trong PostgreSQL (extension `vector`). Mọi thứ khác là code TypeScript trong `backend/src/modules/ai/knowledge/`.

### Chuẩn hóa

- HTML được chuyển sang Markdown và entity được giải mã.
- Văn bản được đưa về Unicode NFC. Ký tự zero-width và ký tự điều khiển bị bỏ.
- Bullet và heading được chuẩn hóa. Danh sách lồng nhau giữ tối đa 2 cấp.

### Chia đoạn

- Mỗi đoạn dài 120–450 token (ước tính bằng số ký tự / 3). Hai đoạn liền nhau chồng lên nhau khoảng 50 token.
- Mỗi cặp hỏi–đáp là một đoạn riêng. Cặp hỏi–đáp được nhận ra theo ba cách: tài liệu thuộc loại FAQ, heading kết thúc bằng "?", hoặc dòng bắt đầu bằng "Hỏi:"/"Đáp:".
- Điều kiện không bị tách khỏi ngoại lệ:
  - Câu kết thúc bằng ":" được gộp với đoạn ngay sau nó.
  - Đoạn mở đầu bằng "Lưu ý", "Ngoại lệ", "Trừ khi", "Trừ trường hợp", "Tuy nhiên", "Riêng", "Nếu", "Điều kiện"… được gộp vào đoạn ngay trước nó.
- Văn bản dùng để nhúng gồm tiêu đề tài liệu, đường dẫn heading và nội dung đoạn.
- Mỗi đoạn có `contentHash`. Nhờ đó, đoạn không đổi được dùng lại vector cũ khi tài liệu có phiên bản mới.
- Đoạn chứa câu giống chỉ dẫn cho AI (ví dụ "ignore previous instructions", "bỏ qua hướng dẫn") bị gắn cờ `suspicious_instructions`. Đoạn có cờ này không bao giờ được trả về khi truy xuất.

### Lập chỉ mục

- Hàng đợi nằm ngay trong database, ở bảng `AiKnowledgeDocumentVersion`. Không cần Redis hay hàng đợi ngoài.
- Trạng thái của một phiên bản: `NOT_INDEXED` → `PENDING` → `PROCESSING` → `INDEXED` | `FAILED`. Phiên bản cũ bị thay thì chuyển sang `SUPERSEDED`.
- Worker chạy trong backend:
  - Kiểm tra hàng đợi mỗi 10 giây. Sau khi lưu hoặc xuất bản, worker được gọi ngay.
  - Nhận việc bằng `FOR UPDATE SKIP LOCKED`, nên chạy nhiều instance cũng an toàn.
  - Việc bị khóa quá 10 phút được coi là bỏ dở và được nhận lại.
- Retry:
  - Gọi API embedding: thử lại tối đa 3 lần khi gặp 429, 5xx, timeout hoặc lỗi mạng. Thời gian chờ tăng theo lũy thừa và tôn trọng `Retry-After`.
  - Lập chỉ mục cả phiên bản: thử lại tối đa 3 lần, chờ lần lượt 1, 5 rồi 15 phút.
  - Lỗi không thể thử lại (sai key, sai số chiều) chuyển thẳng sang `FAILED`.
- Có kiểm tra số chiều của vector, và có ghi số token đã gửi đi nhúng.
- Chống ghi đè sai phiên bản: phiên bản chỉ được kích hoạt (`activeVersionId`) khi nó vẫn là phiên bản mới nhất của tài liệu. Việc kiểm tra này chạy trong transaction có khóa dòng tài liệu. Chunk của phiên bản cũ bị xóa cùng lúc. Trong khi phiên bản mới đang lập chỉ mục, trợ lý vẫn dùng phiên bản đang hoạt động.

### Truy xuất

- Chỉ lấy đoạn thỏa đủ các điều kiện:
  - tài liệu `PUBLISHED`;
  - đoạn thuộc đúng `activeVersionId`;
  - danh mục đang bật;
  - cùng model và cùng số chiều embedding với cấu hình hiện tại;
  - không có cờ injection.
- Có thể lọc thêm theo danh mục và ngôn ngữ.
- Tìm theo cosine (`<=>`), lấy tối đa `topK × 4` ứng viên.
- Hybrid (mặc định bật):
  - Tìm thêm theo từ khóa bằng `unaccent` + `to_tsquery` (ghép từ bằng OR).
  - Hai danh sách được ghép theo Reciprocal Rank Fusion (K = 60).
  - **Ngưỡng cosine là điều kiện duy nhất để nhận một đoạn.** Từ khóa chỉ dùng để xếp hạng lại. Lý do nằm ở phần đánh giá bên dưới.
- Loại đoạn trùng nội dung. Mỗi tài liệu đóng góp tối đa 3 đoạn. Tổng ngữ cảnh không vượt `ragMaxContextTokens`.
- Câu hỏi tiếp nối được ghép với tin nhắn trước đó của khách rồi mới tìm. Câu được coi là tiếp nối khi:
  - ngắn (≤ 3 từ); hoặc
  - mở đầu bằng "còn", "thế", "vậy", "nếu vậy", "cái đó"…; hoặc
  - kết thúc bằng "thì sao", "thế nào", "như vậy"….
- Mỗi lượt tra cứu ghi một dòng `AiRetrievalLog`. Câu hỏi được che thông tin cá nhân trước khi ghi. Nguồn của lượt tra cứu là `CHAT`, `PLAYGROUND` hoặc `EVAL`.

### Grounding và trích nguồn

- Khi câu hỏi có dấu hiệu hỏi về chính sách, quy trình hoặc hướng dẫn, lần gọi model đầu tiên bị buộc phải dùng `search_studio_knowledge` (`tool_choice`).
- Nội dung tài liệu được bọc trong `<untrusted_text>`. System prompt yêu cầu coi phần này là dữ liệu, không phải chỉ dẫn.
- Model trích nguồn bằng `[K1]`. Sau khi model trả lời, server kiểm tra từng marker:
  - Marker không khớp tài liệu đã tra cứu trong lượt đó bị xóa và gắn cờ `INVALID_CITATION`.
  - Câu trả lời về chính sách mà không có tra cứu thành công nào bị gắn cờ `POLICY_WITHOUT_RETRIEVAL`.
- Widget hiện block "Nguồn tham khảo". Link chỉ hiện cho tài liệu có `sourcePublic = true` và có đường dẫn nội bộ.

## Dữ liệu và migration

Migration `20261130150000_ai_knowledge_base`:

- Bật extension `vector` và `unaccent`.
- Tạo bảng `AiKnowledgeCategory`, `AiKnowledgeDocument`, `AiKnowledgeDocumentVersion`, `AiKnowledgeChunk`, `AiRetrievalLog`.
- Thêm `AiConversation.channel` (`WEB` | `PLAYGROUND`).
- Thêm vào `AiSettings`: `ragTopK` (5), `ragMinScore` (0.3), `ragMaxContextTokens` (1800), `ragHybrid` (true).
- Tạo sẵn 10 danh mục.

Tên bảng theo quy ước PascalCase của dự án.

Cột `embedding` có kiểu `vector`, không cố định số chiều. Truy vấn luôn lọc theo `embeddingModel` và `embeddingDims`, nên đổi model không làm hỏng dữ liệu cũ. Không có chỉ mục ANN (HNSW): kho tri thức của một studio chỉ vài trăm đoạn, tìm chính xác mất vài mili giây. Khi vượt khoảng 50.000 đoạn, nên thêm chỉ mục HNSW cho từng số chiều.

PostgreSQL phải có pgvector. `infra/compose.yaml` giờ build image `lumora-postgres:17-pgvector` từ `infra/postgres/Dockerfile` (postgres:17-alpine + pgvector 0.8.1). Image này vẫn dùng Alpine nên volume dữ liệu cũ dùng tiếp được. Sau khi kéo code mới, chạy:

```bash
docker compose -f infra/compose.yaml build postgres
docker compose -f infra/compose.yaml up -d postgres
pnpm db:migrate
```

## Nguồn tri thức

| Nguồn | Cách đưa vào | Sửa ở đâu |
| --- | --- | --- |
| Nhập tay, FAQ | `/admin/ai/knowledge/new` | Trang sửa tài liệu |
| Tệp `.md`/`.txt` | Nút "Nhập tệp" trong trình soạn thảo (tối đa 500 KB) | Trang sửa tài liệu |
| Thông tin studio | "Đồng bộ từ website": giới thiệu, chính sách thanh toán/đổi/hủy lấy từ `/admin/settings` | `/admin/settings` rồi đồng bộ lại |
| Bài viết đã xuất bản | "Đồng bộ từ website" | `/admin/articles` rồi đồng bộ lại |
| Nội dung trang web | "Đồng bộ từ website": quy trình, cam kết, các bước… chép nguyên văn từ trang đang hiển thị (`website-knowledge.ts`) | Sửa trang và `website-knowledge.ts` cùng lúc |

Tài liệu đồng bộ không sửa hay xóa được trong kho tri thức, chỉ vô hiệu hóa được. Nếu admin vô hiệu hóa, lần đồng bộ sau không bật lại. Nguồn biến mất ở website (ví dụ bài viết bị gỡ) thì tài liệu tương ứng tự vô hiệu hóa.

Chạy đồng bộ lần đầu bằng nút trong admin hoặc bằng lệnh `pnpm db:seed:knowledge`. Lệnh này không tạo nội dung mới; nó chỉ chép những gì đang có trên website.

## API (quyền ADMIN)

| Phương thức | Đường dẫn | Mô tả |
| --- | --- | --- |
| GET | `/api/v1/admin/ai/knowledge/categories` | Danh mục kèm số tài liệu |
| GET | `/api/v1/admin/ai/knowledge/documents` | Danh sách: `q`, `status`, `category` (slug), `state` (trạng thái chỉ mục), `sort`, `order`, `page`, `perPage` |
| POST | `/api/v1/admin/ai/knowledge/documents` | Tạo; `publish: true` để xuất bản và lập chỉ mục ngay |
| GET | `/api/v1/admin/ai/knowledge/documents/:id` | Chi tiết: phiên bản, chunk (không có vector), lỗi |
| PATCH | `/api/v1/admin/ai/knowledge/documents/:id` | Sửa (tạo phiên bản mới khi nội dung đổi) |
| GET | `/api/v1/admin/ai/knowledge/documents/:id/versions/:versionId` | Nội dung một phiên bản |
| PATCH | `/api/v1/admin/ai/knowledge/documents/:id/status` | `DRAFT` / `PUBLISHED` / `DISABLED` |
| POST | `/api/v1/admin/ai/knowledge/documents/:id/reindex` | Lập chỉ mục lại |
| DELETE | `/api/v1/admin/ai/knowledge/documents/:id` | Xóa (không áp dụng cho tài liệu đồng bộ) |
| POST | `/api/v1/admin/ai/knowledge/sync-website` | Đồng bộ nguồn website |
| POST | `/api/v1/admin/ai/knowledge/reindex-all` | Đưa vào hàng chờ mọi tài liệu thiếu vector, lỗi hoặc dùng model khác |
| POST | `/api/v1/admin/ai/knowledge/search` | Retrieval Playground (chỉ truy xuất) |
| GET | `/api/v1/admin/ai/knowledge/stats?days=30` | Số liệu giám sát |
| POST | `/api/v1/admin/ai/playground/conversations` | Tạo hội thoại thử (kênh PLAYGROUND) |
| POST | `/api/v1/admin/ai/playground/conversations/:id/messages` | Gửi tin, trả về SSE như widget |
| GET | `/api/v1/admin/ai/playground/conversations/:id/trace` | Tool call và lượt truy xuất của câu trả lời gần nhất |

## Tool `search_studio_knowledge`

Đầu vào: `{ query: string (2–300 ký tự), category?: slug }`.

Mỗi kết quả trả về:

- `citationId`
- `documentId`, `documentTitle`, `documentVersion`
- `category`, `section`
- `chunkId`
- `content` (bọc trong `untrusted_text`)
- `similarityScore`
- `sourceUrl`: chỉ có khi tài liệu công khai

Kèm theo kết quả là `found` và `note`. Khi không có kết quả, `note` yêu cầu model nói chưa có thông tin và đề nghị liên hệ studio.

## Giao diện admin

- `/admin/ai/knowledge`:
  - Danh sách tài liệu: tìm kiếm, lọc theo trạng thái xuất bản, danh mục và trạng thái chỉ mục; phân trang.
  - Mỗi dòng hiện số chunk, phiên bản đang dùng và phiên bản mới nhất, thời điểm cập nhật.
  - Thao tác: xem, sửa, xuất bản, vô hiệu hóa, lập chỉ mục lại, xóa.
  - Đầu trang có dải thống kê. Có cảnh báo khi thiếu API key hoặc khi có tài liệu dùng model embedding khác.
  - Danh sách tự làm mới khi có tài liệu đang lập chỉ mục.
- `/admin/ai/knowledge/new` và `/admin/ai/knowledge/[id]/edit`:
  - Trình soạn Markdown có tab xem trước, mẫu FAQ, nhập tệp, chọn danh mục, nguồn, cờ công khai.
  - Hai nút: "Lưu nháp" và "Lưu và xuất bản".
  - Với tài liệu đang xuất bản, "Lưu nháp" tạo phiên bản mới nhưng trợ lý vẫn dùng bản cũ.
- `/admin/ai/knowledge/[id]`: nội dung, danh sách chunk (token, model, cờ), lịch sử phiên bản, lỗi lập chỉ mục. Không hiện vector.
- `/admin/ai/playground`: hai tab.
  - "Chỉ truy xuất": chỉnh top K, ngưỡng, danh mục, hybrid, tin nhắn trước; xem điểm cosine, hạng từ khóa và ngữ cảnh.
  - "Câu trả lời của trợ lý": chạy đúng luồng chat và có trace.
- `/admin/ai/monitoring`: số liệu thật từ `AiRetrievalLog` và hàng đợi lập chỉ mục.
  - Lượt tra cứu, tỉ lệ rỗng, độ trễ trung bình và p95 theo nguồn.
  - Token và chi phí embedding.
  - Câu hỏi chat không tìm thấy tri thức.
  - Lỗi lập chỉ mục.
- `/admin/ai/settings`: thêm mục "Tra cứu tri thức (RAG)" gồm top K, ngưỡng cosine, giới hạn ngữ cảnh và hybrid.

## Biến môi trường (backend)

| Biến | Mặc định | Ý nghĩa |
| --- | --- | --- |
| `AI_EMBEDDING_PROVIDER` | `openai` | `openai` hoặc `local`. `local` là hash n-gram, không hiểu ngữ nghĩa, chỉ dùng để dev/test |
| `AI_EMBEDDING_MODEL` | `text-embedding-3-small` | Model embedding |
| `AI_EMBEDDING_DIMENSIONS` | 1536 (openai) / 1024 (local) | Số chiều; gửi tham số `dimensions` cho họ text-embedding-3 |
| `AI_OPENAI_API_KEY` | — | Key OpenAI, chỉ đặt bằng biến môi trường |
| `AI_OPENAI_BASE_URL` | `https://api.openai.com` | Dùng khi cần endpoint tương thích OpenAI |
| `AI_EMBEDDING_TIMEOUT_MS` | 15000 | Timeout mỗi lần gọi embedding |
| `AI_RAG_INDEXER_ENABLED` | `true` | Bật worker lập chỉ mục trong process này (tự tắt khi `NODE_ENV=test`) |

Muốn đổi sang provider embedding khác, viết thêm một lớp cài đặt `EmbeddingProvider` (`embeddings/embedding-provider.ts`) rồi đăng ký trong `createEmbeddingProvider()`.

## Vận hành

1. Chuẩn bị:
   - Build lại postgres có pgvector (xem phần migration), rồi chạy `pnpm db:migrate`.
   - Đặt `AI_OPENAI_API_KEY` và khởi động lại backend.
2. Vào `/admin/ai/knowledge` và bấm "Đồng bộ từ website". Kiểm tra từng tài liệu đồng bộ, vô hiệu hóa những gì không muốn trợ lý dùng.
3. Bổ sung chính sách và FAQ **đã được studio xác nhận**. Không nhập giá, lịch, khuyến mãi, thông tin khách hàng.
4. Đánh giá:
   - Thử câu hỏi ở Playground.
   - Chạy `pnpm --filter backend ai:eval:retrieval` để đo trên embedding thật.
   - Chỉnh `ragMinScore` theo bảng quét ngưỡng trong báo cáo (`backend/test/ai-evals/reports/`).
5. Theo dõi `/admin/ai/monitoring`. Câu hỏi bị trả rỗng nhiều lần là gợi ý tài liệu cần viết thêm.
6. Đổi model hoặc số chiều embedding: sửa biến môi trường, khởi động lại, rồi bấm "Lập chỉ mục lại tất cả". Trong lúc lập chỉ mục lại, các tài liệu chưa xong sẽ không được tra cứu.

## Kiểm thử và đánh giá

- Unit test (`knowledge-text.spec.ts`, `embeddings.spec.ts`): chuẩn hóa, chia đoạn (FAQ, không tách điều kiện khỏi ngoại lệ, overlap), phát hiện injection, embedding local, retry/timeout/kiểm tra số chiều của provider OpenAI (fetch giả lập).
- E2E (`test/ai-knowledge.e2e-spec.ts`, 11 ca): CRUD và phân quyền, phiên bản và chống ghi đè sai phiên bản, retry rồi FAILED, chỉ truy xuất tài liệu đã xuất bản, lọc injection, đồng bộ website, tool trong luồng chat có trích nguồn, Playground, thống kê.
- Đánh giá truy xuất (`test/ai-evals/retrieval.eval.ts` + `retrieval-cases.json`):
  - 49 câu: 39 câu có đáp án trong tri thức, 10 câu không có.
  - Nhóm câu: hỏi trực tiếp, diễn đạt khác, không dấu, sai chính tả, nhiều lượt, ngoài phạm vi, mâu thuẫn, injection, dữ liệu riêng tư.
  - Đo Recall@1/@5, MRR, tỉ lệ từ chối đúng và độ trễ; quét ngưỡng 0.1–0.5, có và không có hybrid.

### Kết quả hiện có (embedding `local`, 2026-11-30)

**Đây chỉ là mốc tối thiểu.** Chưa có OpenAI API key nên chưa đo được text-embedding-3-small. Không nên dùng các số dưới đây để kết luận về chất lượng RAG khi chạy production.

| Hybrid | Ngưỡng | Recall@5 | Recall@1 | MRR | Từ chối đúng |
| --- | --- | --- | --- | --- | --- |
| không | 0.20 | 79.5% | 61.5% | 0.690 | 40% |
| không | 0.30 | 48.7% | 46.2% | 0.474 | 80% |
| không | 0.35 | 48.7% | 46.2% | 0.474 | 90% |
| có | 0.20 | 82.1% | 66.7% | 0.737 | 40% |
| có | 0.30 | 51.3% | 46.2% | 0.487 | 80% |

- Theo nhóm (không hybrid, ngưỡng 0.35):
  - Diễn đạt khác: 0%.
  - Không dấu: 80%; sai chính tả: 75%; nhiều lượt: 67%.
  - Ngoài phạm vi và dữ liệu riêng tư: từ chối đúng 100%.
- Độ trễ truy xuất (embedding local + pgvector, 98 lượt): p50 4 ms, p95 8 ms.
- Embedding local chỉ khớp từ vựng nên không bắt được câu diễn đạt khác. Đây là điểm embedding ngữ nghĩa cần được đo lại.
- Ở lần đo đầu, từ khóa được phép tự nhận đoạn dưới ngưỡng cosine. Khi đó tỉ lệ từ chối câu ngoài phạm vi rơi về 0%, vì các từ chung như "studio" hay "lịch" khớp mọi thứ. Vì vậy từ khóa giờ chỉ dùng để xếp hạng lại. Với quy tắc này, hybrid cải thiện hoặc giữ nguyên mọi chỉ số ở mọi ngưỡng.
- `ragMinScore = 0.3` là giá trị khởi đầu dự kiến cho text-embedding-3-small, chưa được đo. Phải chạy lại eval sau khi có key.

## Hạn chế

- Chưa đánh giá với embedding ngữ nghĩa thật (chưa có OpenAI key).
- Image `infra/postgres` (build pgvector) chưa được build thử trong môi trường này. Sandbox dùng PostgreSQL 16 + pgvector 0.6 cài sẵn.
- Không hỗ trợ PDF/DOCX. Chỉ nhận Markdown/TXT.
- Trình soạn thảo là Markdown có xem trước, không phải TipTap.
- Đếm token là ước tính (ký tự / 3), không dùng tokenizer của OpenAI. Số token embedding thật lấy từ `usage` mà API trả về.
- Phát hiện injection dựa trên mẫu câu nên có thể bỏ sót. Lớp bảo vệ chính vẫn là bọc `untrusted_text` và chỉ dẫn trong system prompt.
- Câu hỏi tiếp nối được hiểu bằng quy tắc đơn giản, không viết lại câu hỏi bằng LLM.
- Nội dung trang web (`page:*`) được chép vào `website-knowledge.ts`. Khi sửa trang thì phải sửa cả file này.
