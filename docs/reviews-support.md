# P1 — Đánh giá và hỗ trợ

## Đánh giá

- Khách gửi một đánh giá (1–5 sao, tiêu đề tùy chọn, nội dung 10–2.000 ký tự) tại `/account/bookings/:id` khi booking ở `COMPLETED`.
- API xác minh booking thuộc khách và có trạng thái `COMPLETED`. Ràng buộc unique `BookingReview.bookingId` ngăn đánh giá thứ hai ngay cả khi hai yêu cầu gửi đồng thời.
- Đánh giá mới ở `PENDING`. Admin xem/lọc tại `/admin/reviews`, duyệt hoặc từ chối và phản hồi ở trang chi tiết. Từ chối bắt buộc có lý do. Mỗi thay đổi ghi `BookingReviewEvent` với tác giả và thời gian; khách nhận thông báo.
- `GET /api/v1/reviews` chỉ trả đánh giá `APPROVED` cho trang chủ. Không trả ID/email khách; tên công khai chỉ là tên gọi cuối cùng. Đánh giá từ chối biến mất ngay khỏi API công khai.

## Hỗ trợ

- Khách tạo ticket tại `/account/support/new`, có thể gắn booking thuộc chính mình hoặc gửi yêu cầu chung. Ticket có mã, chủ đề, phân loại, trạng thái và chuỗi tin nhắn.
- Khách chỉ thấy ticket của mình. Admin xem/lọc tại `/admin/support`, phân loại, chuyển `OPEN → IN_PROGRESS → RESOLVED → CLOSED`, phản hồi khách hoặc ghi chú nội bộ. Ghi chú nội bộ không xuất hiện ở API khách.
- Khách phản hồi ticket `RESOLVED` sẽ mở lại thành `OPEN`; ticket `CLOSED` không nhận tin mới, admin có thể đổi trạng thái để tiếp tục xử lý. `SupportTicketEvent` lưu mọi thay đổi phân loại/trạng thái. Thông báo trong ứng dụng được gửi sau khi giao dịch dữ liệu hoàn tất.

## API chính

| Vai trò | Endpoint |
| --- | --- |
| Khách | `GET/POST /api/v1/me/reviews`, `GET/POST /api/v1/me/support`, `GET /api/v1/me/support/:id`, `POST /api/v1/me/support/:id/messages` |
| Admin | `GET /api/v1/admin/reviews`, `GET/PATCH /api/v1/admin/reviews/:id`, `GET /api/v1/admin/support`, `GET/PATCH /api/v1/admin/support/:id`, `POST /api/v1/admin/support/:id/messages` |
| Công khai | `GET /api/v1/reviews` (chỉ đánh giá đã duyệt) |

Danh sách phân trang phía server. Schema/migration nằm trong `backend/prisma/migrations/20261128150000_reviews_support`. `backend/test/aftercare.e2e-spec.ts` kiểm tra quyền sở hữu, đánh giá trùng/trước hoàn tất, kiểm duyệt, ẩn ghi chú nội bộ, lịch sử ticket và mở lại sau phản hồi.
