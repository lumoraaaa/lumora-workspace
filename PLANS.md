# LUMORA — MASTER IMPLEMENTATION PLAN

## 1. Vai trò

Bạn là Senior Software Architect, Tech Lead và Full-stack Engineer có kinh nghiệm xây dựng hệ thống đặt lịch dịch vụ, xử lý thanh toán, quản lý tài nguyên và tích hợp AI.

Hãy lập kế hoạch xây dựng dự án **Lumora — Nền tảng đặt lịch và quản lý dịch vụ chụp ảnh trực tuyến tích hợp trí tuệ nhân tạo (AI)** từ con số 0.

**Trạng thái hiện tại:**
- Dự án chưa có source code.
- Chưa có cấu trúc frontend/backend.
- Chưa có cơ sở dữ liệu.
- Chưa có API.
- Chưa có hệ thống xác thực.
- Chưa có giao diện.
- Chưa có bất kỳ module nghiệp vụ nào.

Không giả định rằng hệ thống đã tồn tại.

**Quan trọng:** Hiện tại chỉ lập kế hoạch chi tiết. Không tự ý tạo file, viết code, cài dependency hoặc thực hiện migration nếu chưa được yêu cầu.

## 2. Phạm vi và mô hình kinh doanh

Lumora là nền tảng đặt lịch và quản lý dịch vụ chụp ảnh dành cho **một doanh nghiệp/studio chụp ảnh duy nhất**.

Không triển khai hệ thống SaaS, multi-tenant hoặc marketplace cho nhiều studio độc lập.

Không xây dựng:
- Đăng ký tài khoản chủ studio độc lập.
- Onboarding nhiều doanh nghiệp.
- Quản lý tenant hoặc tenant_id.
- Admin tổng quản lý nhiều studio.
- Subscription SaaS và billing theo gói.
- Hoa hồng nền tảng giữa nhiều studio.
- Ví điện tử nội bộ.
- Hệ thống rút tiền hoặc chia doanh thu.
- Cơ chế phân tách dữ liệu theo doanh nghiệp.

Toàn bộ nhân viên, nhiếp ảnh gia, dịch vụ, lịch chụp, album và đơn đặt dịch vụ đều thuộc Lumora.

Hệ thống có 3 vai trò:

**CUSTOMER**
- Đăng ký, đăng nhập và quản lý tài khoản.
- Khám phá dịch vụ và portfolio.
- Nhận tư vấn AI.
- Đặt lịch và thanh toán tiền cọc.
- Theo dõi đơn, chọn ảnh và nhận album.
- Đánh giá sau khi hoàn thành.

**PHOTOGRAPHER**
- Đăng nhập bằng tài khoản nhân sự do admin quản lý.
- Quản lý hồ sơ cá nhân và portfolio được phân quyền.
- Thiết lập lịch làm việc, ngày nghỉ và thời gian bận.
- Xem các lịch chụp được phân công.
- Cập nhật tiến độ thực hiện.
- Upload ảnh, quản lý album và xử lý yêu cầu chỉnh sửa.

**ADMIN**
- Quản lý toàn bộ hoạt động studio.
- Quản lý nhân sự và phân công nhiếp ảnh gia.
- Quản lý dịch vụ, bảng giá và portfolio.
- Quản lý lịch đặt, đơn hàng và thanh toán.
- Kiểm soát album, khiếu nại và đánh giá.
- Quản lý thông tin doanh nghiệp.
- Theo dõi thống kê và cấu hình hệ thống.

Không xây dựng giao diện quản lý nhiều studio.

## 3. Công nghệ dự kiến

Frontend:
- Next.js với App Router.
- React, TypeScript.
- Tailwind CSS.
- shadcn/ui.
- React Hook Form + Zod.
- TanStack Query khi phù hợp.

Backend:
- NestJS.
- TypeScript.
- Prisma ORM.
- PostgreSQL.
- Redis + BullMQ cho background jobs.
- REST API với OpenAPI/Swagger.

Storage:
- Object Storage tương thích S3.
- Presigned URL cho upload/download.
- Hỗ trợ lưu ảnh gốc, thumbnail và ảnh thành phẩm.
- Có thể sử dụng Cloudflare R2.

AI:
- Tích hợp các mô hình AI thông qua API.
- Không yêu cầu tự huấn luyện model.
- Tách AI provider bằng abstraction.
- Có cơ chế xử lý lỗi, timeout và giới hạn chi phí.
- AI chỉ đề xuất, không tự quyết định những nghiệp vụ quan trọng.

Thanh toán:
- Tích hợp một cổng thanh toán có môi trường Sandbox.
- Thanh toán tiền cọc bằng QR.
- Xác nhận bằng webhook hợp lệ.
- Không tự xây dựng hệ thống ví điện tử.

Kiến trúc:
- Ưu tiên modular monolith.
- Không triển khai microservices nếu không thực sự cần thiết.
- Tách frontend và backend rõ ràng.
- Có thể sử dụng monorepo pnpm workspace.

Hãy đánh giá và đề xuất những thay đổi công nghệ nếu có lý do kỹ thuật cụ thể.

## 4. Các phân hệ chức năng

### Module 1 — Authentication & Authorization

- Đăng ký và đăng nhập.
- Xác thực email nếu phù hợp.
- Quên và đặt lại mật khẩu.
- Refresh token và quản lý phiên.
- Role-based access control.
- Quản lý tài khoản và trạng thái.
- Admin tạo hoặc mời tài khoản nhiếp ảnh gia.

Thiết kế authorization ở backend, không chỉ ẩn nút trên frontend.

### Module 2 — Studio Configuration

Chỉ tồn tại một hồ sơ doanh nghiệp Lumora.

Thông tin:
- Tên studio.
- Logo và banner.
- Giới thiệu.
- Địa chỉ và khu vực phục vụ.
- Thông tin liên hệ.
- Giờ hoạt động.
- Chính sách đặt cọc, đổi lịch và hủy lịch.

Không tạo bảng studios cho mô hình multi-tenant nếu không có nhu cầu thực tế.

### Module 3 — Photographer Management

- Admin tạo và quản lý nhiếp ảnh gia.
- Hồ sơ chuyên môn, kinh nghiệm và thông tin liên hệ.
- Phong cách chụp.
- Portfolio cá nhân.
- Trạng thái hoạt động.
- Phân công lịch chụp.
- Lịch làm việc và ngày nghỉ.

Phân biệt tài khoản người dùng với hồ sơ nhân sự.

### Module 4 — Services & Packages

- Danh mục dịch vụ.
- Gói chụp và bảng giá.
- Thời lượng.
- Số lượng ảnh bàn giao.
- Số ảnh được chỉnh sửa.
- Phụ phí và dịch vụ bổ sung.
- Chính sách đặt cọc.
- Trạng thái hiển thị.

Ví dụ:
- Chân dung.
- Kỷ yếu.
- Ảnh cưới.
- Gia đình.
- Sự kiện.
- Sản phẩm.

Dữ liệu giá tại thời điểm đặt phải được lưu snapshot trong đơn hàng, tránh thay đổi đơn cũ khi admin sửa bảng giá.

### Module 5 — Discovery & Portfolio

- Trang chủ giới thiệu Lumora.
- Danh sách dịch vụ.
- Tìm kiếm theo loại hình, mức giá và phong cách.
- Bộ lọc và sắp xếp.
- Chi tiết gói dịch vụ.
- Portfolio.
- Đánh giá khách hàng.
- Gợi ý các dịch vụ tương tự.

Do chỉ có một studio, không xây tính năng tìm kiếm nhiều studio theo địa điểm.

### Module 6 — Availability & Scheduling

Đây là một trong những module nghiệp vụ quan trọng nhất.

- Cấu hình giờ làm việc.
- Lịch làm việc theo nhiếp ảnh gia.
- Ngày nghỉ.
- Khung giờ bận.
- Thời lượng chụp.
- Thời gian chuẩn bị và khoảng nghỉ giữa các lịch.
- Kiểm tra khả dụng theo dịch vụ và nhân sự.
- Ngăn đặt trùng lịch.
- Đổi lịch.
- Hủy lịch.
- Xử lý lịch đang chờ xác nhận.

Yêu cầu thiết kế cơ chế chống race condition.

Không được chỉ kiểm tra lịch trống ở frontend.

Cần phân tích:
- Transaction.
- Database constraints.
- Reservation hold có thời hạn.
- Xử lý khi khách chưa thanh toán.
- Giải phóng lịch khi hết hạn.
- Kiểm tra lại khả dụng khi phân công nhân sự.

Phải phân biệt khả dụng của studio và khả dụng của nhiếp ảnh gia.

### Module 7 — Booking & Order Management

Khách hàng:
1. Chọn gói dịch vụ.
2. Chọn ngày và giờ.
3. Chọn địa điểm chụp.
4. Nhập yêu cầu.
5. Xem tổng chi phí.
6. Gửi yêu cầu đặt lịch.
7. Thanh toán tiền cọc.
8. Theo dõi quá trình thực hiện.

Admin:
- Xác nhận hoặc từ chối.
- Phân công nhiếp ảnh gia.
- Điều chỉnh lịch.
- Quản lý yêu cầu phát sinh.
- Theo dõi tiến độ.

Thiết kế state machine có trạng thái rõ ràng.

Luồng chính dự kiến:

PENDING_DEPOSIT → DEPOSIT_PAID → CONFIRMED → IN_PROGRESS → PHOTO_SELECTION → EDITING → DELIVERED → COMPLETED

Luồng phụ:
- CANCELLED.
- EXPIRED.
- RESCHEDULE_REQUESTED.
- REFUND_PENDING nếu thực sự cần.

Không cho phép chuyển trạng thái tùy tiện.

Phân biệt trạng thái booking, trạng thái thanh toán và trạng thái xử lý album nếu cần, tránh một enum khổng lồ.

Xác định rõ ai được phép thực hiện từng transition.

### Module 8 — Payment & Deposit

- Tính tổng chi phí.
- Tính tiền cọc.
- Tạo yêu cầu thanh toán.
- QR thanh toán.
- Nhận webhook.
- Xác minh giao dịch.
- Ghi nhận tiền cọc.
- Ghi nhận số tiền còn lại.
- Hỗ trợ admin xác nhận phần thanh toán cuối bằng tiền mặt hoặc chuyển khoản.
- Lịch sử giao dịch.
- Đối soát trạng thái thanh toán.

Yêu cầu bắt buộc:
- Verify chữ ký webhook theo provider.
- Idempotency.
- Chống xử lý thanh toán lặp.
- Không tin dữ liệu thanh toán từ frontend.
- Không tự xác nhận thanh toán chỉ dựa vào việc khách mở QR.
- Lưu mã giao dịch và audit log.
- Xử lý callback đến trễ hoặc sai thứ tự.
- Có mô phỏng Sandbox phục vụ demo.

Không xây ví trung gian, số dư nội bộ hoặc tính năng rút tiền.

### Module 9 — Album & Photo Delivery

Quy trình:

Studio upload ảnh gốc → Tạo album chọn ảnh → Khách chọn ảnh → Gửi yêu cầu chỉnh sửa → Studio hoàn thiện → Bàn giao album → Khách xác nhận hoàn thành.

Chức năng:
- Album riêng theo đơn.
- Upload nhiều ảnh.
- Thumbnail.
- Preview ảnh.
- Chọn ảnh yêu thích.
- Giới hạn số ảnh theo gói.
- Ghi chú chỉnh sửa.
- Quản lý ảnh đang chỉnh sửa.
- Upload ảnh thành phẩm.
- Download file được cấp quyền.

Cần thiết kế:
- Quyền truy cập album riêng tư.
- Presigned URL.
- Upload trực tiếp lên object storage.
- Validation file.
- Giới hạn dung lượng.
- Không public ảnh riêng tư.
- Watermark cho ảnh preview nếu phù hợp.

Không xây trình chỉnh sửa ảnh chuyên nghiệp trên web.

### Module 10 — Review & Support

- Chỉ khách có đơn COMPLETED mới được đánh giá.
- Một đơn chỉ có một đánh giá chính thức.
- Rating và nhận xét.
- Phản hồi từ studio.
- Kiểm duyệt nội dung.
- Gửi yêu cầu hỗ trợ.
- Admin xử lý khiếu nại.

### Module 11 — AI Integration

Triển khai ba nhóm chức năng.

**AI Service Recommendation**

Gợi ý các gói chụp phù hợp dựa trên:
- Loại hình chụp.
- Ngân sách.
- Phong cách mong muốn.
- Khu vực phục vụ.
- Thời lượng.
- Những gói khách đang xem.

Sử dụng hybrid recommendation nếu phù hợp:
- Filtering/rule-based.
- Scoring/ranking.
- AI diễn giải lý do đề xuất.

Không để LLM tự tạo giá hoặc dịch vụ không tồn tại.

**AI Photo Quality Assistant**

Phân tích ảnh để hỗ trợ studio hoặc khách lựa chọn:
- Độ sắc nét.
- Ánh sáng.
- Bố cục.
- Các vấn đề chất lượng rõ ràng.

Trả về điểm chất lượng hoặc mức ưu tiên kèm lý do.

Không khẳng định AI đánh giá chất lượng nghệ thuật hoàn toàn chính xác.

Thiết kế batch processing, cache kết quả và background jobs để tránh phân tích lặp lại.

**AI Booking & Styling Assistant**

Trợ lý tư vấn:
- Tiếp nhận mô tả bằng văn bản.
- Tiếp nhận ảnh tham khảo.
- Đề xuất concept.
- Đề xuất gói dịch vụ.
- Dự trù chi phí dựa trên bảng giá thực.
- Kiểm tra khung giờ khả dụng qua API.
- Hỗ trợ chuyển người dùng đến bước đặt lịch.

AI không được tự ý xác nhận booking hoặc thanh toán.

Thiết kế tool calling với backend và validation dữ liệu trước khi trả kết quả.

### Module 12 — Notifications

- Thông báo đặt lịch.
- Thanh toán thành công.
- Xác nhận lịch.
- Đổi lịch.
- Nhắc lịch.
- Yêu cầu chọn ảnh.
- Album hoàn thành.
- Đơn hoàn tất.

Ưu tiên in-app notification và email.

Dùng background jobs cho tác vụ gửi thông báo.

### Module 13 — Administration & Analytics

Dashboard quản trị một studio:
- Tổng số booking.
- Booking theo trạng thái.
- Doanh thu ghi nhận.
- Tiền cọc đã nhận.
- Công nợ chưa thanh toán.
- Tỷ lệ hủy.
- Dịch vụ phổ biến.
- Hiệu suất nhiếp ảnh gia.
- Lịch chụp sắp tới.
- Tình trạng bàn giao album.

Phân biệt doanh thu thực nhận và tổng giá trị booking.

Không xây báo cáo doanh thu cho nhiều tenant.

## 5. Thiết kế cơ sở dữ liệu

Lập kế hoạch database PostgreSQL với Prisma.

Đề xuất các entity và quan hệ tối thiểu cho:
- User.
- AuthSession.
- PhotographerProfile.
- StudioSettings.
- ServiceCategory.
- ServicePackage.
- ServiceAddon.
- Portfolio.
- PortfolioPhoto.
- WorkingSchedule.
- ScheduleException.
- Booking.
- BookingAssignment.
- BookingStatusHistory.
- BookingAddon.
- Payment.
- PaymentTransaction.
- Album.
- Photo.
- PhotoSelection.
- PhotoRevisionRequest.
- Review.
- SupportTicket.
- Notification.
- AiAnalysis.
- AuditLog.

Đây là danh sách gợi ý, không bắt buộc tạo tất cả bảng nếu có giải pháp đơn giản hơn.

Với từng entity, trình bày:
- Mục đích.
- Các trường chính.
- Quan hệ.
- Index.
- Unique constraints.
- Trạng thái.
- Quy tắc toàn vẹn dữ liệu.

Tránh overengineering.

## 6. Kiến trúc frontend

Đề xuất route structure cho ba khu vực:

**Public**
- Trang chủ.
- Giới thiệu.
- Danh sách dịch vụ.
- Chi tiết dịch vụ.
- Portfolio.
- Booking flow.
- AI consultation.

**Customer**
- Dashboard.
- Lịch đã đặt.
- Chi tiết đơn.
- Thanh toán.
- Album.
- Đánh giá.
- Hồ sơ.
- Thông báo.

**Admin/Photographer**
- Dashboard theo quyền.
- Lịch làm việc.
- Quản lý booking.
- Quản lý dịch vụ.
- Quản lý nhân sự.
- Portfolio.
- Album.
- Thanh toán.
- Thống kê.
- Cấu hình.

Photographer chỉ nhìn thấy dữ liệu được phân quyền.

Thiết kế UI:
- Modern photography platform.
- Premium, tối giản, có tính thẩm mỹ.
- Responsive.
- Ưu tiên trải nghiệm đặt lịch.
- Hình ảnh là yếu tố trung tâm.
- Có loading, empty, error và success states.
- Không triển khai dashboard kiểu SaaS phức tạp không cần thiết.

## 7. Kiến trúc backend

Đề xuất NestJS modular monolith.

Cần:
- Module boundaries.
- Controller/Service/Repository khi cần.
- DTO validation.
- Authentication guards.
- Role/permission guards.
- Error handling chuẩn hóa.
- Pagination và filtering.
- Transaction boundaries.
- Background job.
- File storage abstraction.
- Payment provider abstraction.
- AI provider abstraction.
- Logging.
- Audit trail.
- Environment validation.
- Swagger API documentation.

Không tách microservices.

Không tạo generic framework phức tạp chỉ để phục vụ các chức năng đơn giản.

## 8. Security & Data Integrity

Phân tích các rủi ro:
- Broken access control.
- IDOR đối với album và booking.
- Race condition khi đặt lịch.
- Double payment/webhook replay.
- Upload file độc hại.
- Lộ thông tin khách hàng.
- Lộ ảnh riêng tư.
- AI prompt injection.
- LLM hallucination.
- Lạm dụng API AI.
- Rò rỉ signed URL.

Đề xuất biện pháp khả thi trong phạm vi đồ án.

## 9. Testing

Lập kế hoạch kiểm thử:
- Unit tests.
- Integration tests.
- API tests.
- E2E tests.

Ưu tiên test:
- Booking conflict.
- Concurrent booking.
- Booking state transitions.
- Payment webhook idempotency.
- Authorization.
- Album access.
- Photo selection limits.
- AI fallback.

Không cần đạt 100% test coverage; tập trung vào nghiệp vụ quan trọng.

## 10. Kế hoạch triển khai theo giai đoạn

Dự án có thời gian dự kiến 12–16 tuần, đội ngũ 1–2 lập trình viên.

Chia thành các phase có thể triển khai độc lập:

**Phase 0 — Foundation**
- Khởi tạo repository.
- Cấu hình monorepo.
- Khởi tạo Next.js/NestJS.
- PostgreSQL/Prisma.
- Docker Compose cho local development.
- Environment.
- Lint, format, TypeScript.
- Swagger.
- Cấu trúc module.

**Phase 1 — Authentication & Core Data**
- Authentication.
- Authorization.
- Studio settings.
- Photographer profiles.
- Service categories/packages.

**Phase 2 — Discovery & Scheduling**
- Public website.
- Portfolio.
- Service discovery.
- Working schedules.
- Availability engine.
- Booking flow.
- Conflict prevention.

**Phase 3 — Booking & Payment**
- Booking lifecycle.
- Admin order management.
- Photographer assignment.
- Sandbox QR payment.
- Webhook.
- Payment reconciliation.

**Phase 4 — Album Workflow**
- Object storage.
- Photo upload.
- Private albums.
- Photo selection.
- Revision requests.
- Final delivery.

**Phase 5 — AI**
- Service recommendation.
- AI consultation.
- AI photo quality assessment.
- API tools và tích hợp AI vào booking flow.

**Phase 6 — Operations**
- Notification.
- Review.
- Support.
- Dashboard và analytics.
- Audit log.

**Phase 7 — Testing & Deployment**
- Automated testing.
- Security review.
- Performance optimization.
- Seed demo data.
- Deployment.
- Documentation.
- Demo scenarios.

Với mỗi phase cần có:
- Mục tiêu.
- Phạm vi.
- Backend tasks.
- Frontend tasks.
- Database changes.
- Dependencies.
- Acceptance criteria.
- Deliverables.
- Mức độ ưu tiên.
- Những rủi ro kỹ thuật.

Ưu tiên một workflow hoàn chỉnh, hoạt động tốt trước khi bổ sung chức năng phụ.

## 11. Kịch bản demo tốt nghiệp

Thiết kế kịch bản demo end-to-end:

1. Khách truy cập Lumora.
2. Nhập nhu cầu chụp ảnh vào AI Assistant.
3. AI đề xuất concept và gói dịch vụ thực tế.
4. Khách xem portfolio.
5. Chọn lịch trống.
6. Đặt dịch vụ.
7. Thanh toán cọc Sandbox.
8. Webhook cập nhật thanh toán.
9. Admin xác nhận và phân công nhiếp ảnh gia.
10. Nhiếp ảnh gia xem lịch được giao.
11. Studio upload ảnh sau buổi chụp.
12. Khách chọn ảnh và yêu cầu chỉnh sửa.
13. AI hỗ trợ đánh giá chất lượng ảnh.
14. Studio bàn giao ảnh thành phẩm.
15. Khách xác nhận hoàn thành.
16. Khách đánh giá dịch vụ.
17. Admin xem báo cáo.

Dữ liệu phải nhất quán xuyên suốt quy trình.

## 12. Định dạng kết quả yêu cầu

Hãy trả về bản kế hoạch có cấu trúc:

1. Executive Summary.
2. Scope & Non-goals.
3. System Architecture.
4. Technology Decisions.
5. Repository Structure.
6. Backend Module Design.
7. Frontend Route Design.
8. Database ERD (Mermaid).
9. Booking State Machine (Mermaid).
10. Payment Flow & Webhook Sequence Diagram.
11. Scheduling & Concurrency Strategy.
12. AI Architecture.
13. Security Strategy.
14. Testing Strategy.
15. Implementation Roadmap.
16. Phase Dependencies.
17. MVP Scope vs Advanced Features.
18. Risks & Mitigations.
19. Definition of Done.
20. First Implementation Tasks.

Yêu cầu:
- Viết kế hoạch bằng tiếng Việt.
- Tên file, class, interface, API và database bằng tiếng Anh.
- Giải thích các quyết định kiến trúc quan trọng.
- Không chỉ liệt kê tính năng; phải phân tích cách triển khai.
- Không tự ý thêm nghiệp vụ SaaS hoặc multi-tenant.
- Không thay thế các quy trình nghiệp vụ bằng CRUD đơn giản.
- Không đưa ra mô hình quá phức tạp so với đồ án 1–2 sinh viên.
- Chỉ đề xuất những chức năng có thể triển khai và demo thực tế.

**Quan trọng nhất: Đây là bước PLAN ONLY. Tuyệt đối chưa viết code. Sau khi hoàn thành kế hoạch, đề xuất thứ tự triển khai và xác định phần việc đầu tiên của Phase 0 để chờ yêu cầu tiếp theo.**