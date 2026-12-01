# Phạm vi hội thoại của trợ lý AI (Scope Strictness)

Admin chọn mức trợ lý được phép trả lời ngoài nghiệp vụ studio tại **Admin → Trợ lý AI → Cài đặt**, thẻ "Phạm vi hội thoại". Giá trị lưu ở `AiSettings.scopeStrictness` và được đọc lại ở mỗi lượt chat, nên có hiệu lực từ tin nhắn tiếp theo mà không cần deploy lại.

| Mức | Được trả lời | Từ chối |
| --- | --- | --- |
| Tự do (`FREE`) | mọi nhóm | không |
| Linh hoạt (`FLEXIBLE`) | nghiệp vụ, xã giao, nhiếp ảnh, kiến thức phổ thông đơn giản | việc ngoài nghiệp vụ phức tạp |
| Cân bằng (`BALANCED`, mặc định) | nghiệp vụ, xã giao, nhiếp ảnh và chủ đề liên quan buổi chụp | phổ thông, phức tạp |
| Nghiêm ngặt (`STRICT`) | nghiệp vụ, xã giao cơ bản | mọi thứ còn lại |

Quy tắc dữ liệu, an toàn, bảo mật và phân quyền công cụ giữ nguyên ở mọi mức; mức chỉ quyết định chủ đề được trả lời.

## Cách hoạt động

Không có thêm lời gọi mô hình để phân loại. Code nằm ở `backend/src/modules/ai/orchestrator/scope.ts` và `chat-orchestrator.service.ts`.

1. System prompt (phần ổn định) có mục **PHẠM VI HỘI THOẠI**: định nghĩa 5 nhóm (`STUDIO`, `SOCIAL`, `PHOTOGRAPHY`, `GENERAL`, `COMPLEX`) và luật của mức đang chọn. Mô hình phải mở đầu câu trả lời bằng thẻ `[[scope:NHÓM]]`, phân loại theo ý định của tin nhắn mới nhất trong ngữ cảnh cả cuộc trò chuyện, không theo từ khóa.
2. Orchestrator giữ luồng stream cho tới khi đọc xong thẻ (`ScopeTagParser`). Chưa có chữ nào được gửi cho khách và chưa công cụ nào chạy.
3. Backend tra bảng mức → nhóm. Nếu ngoài phạm vi:
   - hủy stream ngay (không chạy RAG/tool, không stream nội dung của mô hình), tính chi phí ước lượng cho phần đã sinh;
   - trả câu từ chối cố định, nhắc lại gói/ngày khách đang chọn và gợi ý nút bấm để quay lại việc đặt lịch;
   - lưu câu trả lời với `finishReason = scope_refused`, cờ `SCOPE_REFUSED:<NHÓM>`, không lưu transcript cho mô hình; tin nhắn của khách được gắn cờ `SCOPE_REFUSED`. Vì vậy lượt bị từ chối không lọt vào ngữ cảnh các lượt sau, còn trạng thái đặt lịch (gói, ngày, dịch vụ thêm) giữ nguyên.
4. Nếu trong phạm vi: bỏ thẻ khỏi nội dung hiển thị và tiếp tục như cũ. Thẻ vẫn nằm trong transcript lưu cho mô hình để các lượt sau giữ đúng định dạng.

Trường hợp đặc biệt:

- Mô hình gọi công cụ ngay mà không viết thẻ: coi là `STUDIO` (mọi công cụ đều là công cụ của studio).
- Thiếu thẻ hoặc thẻ lạ: cho qua (fail-open); luật của mức vẫn nằm trong prompt.
- Câu hỏi chính sách/quy trình: trước đây lời gọi đầu bị ép gọi `search_studio_knowledge`, nên mô hình không viết được thẻ. Nay prompt động chỉ *yêu cầu* tìm kiếm sau thẻ. Nếu câu thuộc `STUDIO`/`PHOTOGRAPHY` mà mô hình trả lời luôn không tra cứu, câu trả lời đó bị bỏ và hỏi lại với công cụ bị ép; chỉ trường hợp này phát sinh thêm một request. Câu ngoài phạm vi bị từ chối ngay ở thẻ, không tra cứu.

## Kiểm thử

- `src/modules/ai/orchestrator/scope.spec.ts`: bảng mức → nhóm, parser thẻ, câu từ chối.
- `test/ai-scope.e2e-spec.ts`: phân quyền và lưu cấu hình, ma trận 4 mức × 5 nhóm, từ chối trước khi chạy công cụ, giữ ngữ cảnh và trạng thái đặt lịch, thiếu thẻ, tra cứu tri thức có kiểm tra phạm vi, quy tắc an toàn ở mức Tự do.

## Migration

`20261201150000_ai_scope_strictness` thêm enum `AiScopeStrictness` và cột `scopeStrictness` (mặc định `BALANCED`).
