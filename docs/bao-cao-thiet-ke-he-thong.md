# BÁO CÁO THIẾT KẾ HỆ THỐNG LUMORA

**Phiên bản:** 2.0 · **Ngày:** 12/11/2026
**Phạm vi:** Một studio Lumora; kiến trúc, use case và lược đồ lớp cho **toàn bộ sản phẩm**
**Đặc tả yêu cầu:** [SRS Lumora](SRS-Lumora.md)

> Ba sơ đồ chính trong báo cáo là ba góc nhìn của **cùng một hệ thống hoàn chỉnh**. Không chia sơ đồ theo phase, vai trò hoặc trạng thái mã nguồn. Tài liệu là thiết kế để nhóm phát triển; việc một lớp xuất hiện trên sơ đồ không đồng nghĩa lớp đó đã có trong database hiện tại.

## 1. Phạm vi và tác nhân

Lumora quản lý dịch vụ chụp ảnh của một studio: khám phá dịch vụ, tư vấn AI, lịch trống, booking, thanh toán cọc, phân công nhiếp ảnh gia, album, đánh giá, hỗ trợ và báo cáo. Hệ thống không có marketplace, multi-tenant, ví điện tử nội bộ hay phân chia doanh thu nhiều studio.

| Tác nhân nghiệp vụ | Mục tiêu chính | Ranh giới quyền |
|---|---|---|
| **Khách hàng** (`CUSTOMER`) | Tìm dịch vụ, đặt lịch, thanh toán, chọn/nhận ảnh, đánh giá và được hỗ trợ. | Chỉ truy cập tài khoản, booking, payment và album của mình. Trước đăng nhập vẫn là cùng tác nhân. |
| **Nhiếp ảnh gia** (`PHOTOGRAPHER`) | Quản lý hồ sơ/lịch, thực hiện booking được giao và bàn giao ảnh. | Chỉ xem/sửa hồ sơ và lịch của mình, đơn/album được phân công. |
| **Admin** (`ADMIN`) | Điều hành studio, dịch vụ, nhân sự, đơn, tiền, nội dung và báo cáo. | Có quyền vận hành toàn studio nhưng vẫn phải qua xác thực, audit và quy tắc trạng thái. |

SMTP, API AI, cổng thanh toán và object storage là **hệ thống tích hợp kỹ thuật** trong sơ đồ kiến trúc, không phải tác nhân use case.

## 2. Kiến trúc hệ thống đầy đủ

![Kiến trúc Lumora đầy đủ](diagrams/architecture-full.svg)

*Hình 2.1. Luồng từ ba tác nhân qua giao diện, API, module nghiệp vụ, adapter đến dữ liệu/tích hợp.* [Nguồn dựng SVG](diagrams/render_architecture_full.py).

### 2.1. Các tầng và trách nhiệm

| Thành phần | Nhiệm vụ | Quy tắc thiết kế |
|---|---|---|
| Next.js public/customer | Landing, catalog/portfolio, tài khoản, đặt lịch, thanh toán, album và hỗ trợ. | Form validation, loading/empty/error; không tính tiền hoặc quyết định quyền ở frontend. |
| Next.js photographer | Hồ sơ, lịch làm việc, việc được giao, upload/điều phối ảnh. | Chỉ hiển thị tài nguyên được server cấp quyền. |
| Next.js admin | Dashboard, DataTable, studio, catalog, nhân sự, booking, thanh toán, album và báo cáo. | Query list qua URL, tác vụ nguy hiểm xác nhận, form dùng lại Create/Edit. |
| REST API/guard | DTO, phiên, RBAC, kiểm tra quyền theo bản ghi, lỗi chuẩn và OpenAPI. | Mọi request ghi qua guard và validation; lỗi có `requestId`. |
| Auth & phiên | Đăng ký, đăng nhập, refresh/logout, reset, mời NAG. | Token một lần và refresh được băm, phiên thu hồi được, rate limit. |
| Studio & Catalog | Thông tin một studio, danh mục, gói, addon, giá và public catalog. | Public chỉ trả dữ liệu đủ điều kiện; giá booking lưu snapshot. |
| Staff & Scheduling | Hồ sơ NAG, lịch tuần, nghỉ/bận, tính khả dụng. | Tách trạng thái tài khoản và khả năng nhận lịch; chống overlap ở backend/DB. |
| Booking | Tạo đơn, giữ slot, đổi/hủy, phân công, state transition. | Transaction và lịch sử trạng thái; không tin slot đã kiểm tra trên UI. |
| Payment | Yêu cầu cọc, callback, đối soát và ghi nhận khoản còn lại. | Xác minh chữ ký/số tiền, idempotency, audit; không coi mở QR là đã trả. |
| Album & Portfolio | Ảnh công khai đã duyệt và ảnh riêng theo booking. | File ở object storage; metadata ở DB; signed URL theo quyền. |
| Review & Support | Đánh giá sau hoàn tất, duyệt/phản hồi và ticket hỗ trợ. | Một đánh giá chính thức mỗi booking; ticket thuộc khách. |
| AI · Notification · Audit | Tư vấn gói/concept, phân tích ảnh, thông báo, nhật ký và báo cáo. | AI chỉ gợi ý; job gửi thông báo không quyết định trạng thái tiền/đơn. |
| PostgreSQL / Prisma | Nguồn dữ liệu bền vững và ràng buộc quan hệ. | FK, unique, index, migration và transaction; một `StudioSettings` duy nhất. |
| Redis / jobs | Rate limit, hold TTL, queue, retry. | Không dùng Redis làm nguồn sự thật cho booking hoặc payment. |
| Provider adapters | Payment API, AI API, SMTP và object storage. | Provider có thể thay; timeout, retry có giới hạn, log và fallback phù hợp. |

### 2.2. Luồng dữ liệu và ranh giới giao dịch

1. **Tạo booking:** frontend gửi gói, thời điểm, địa điểm và yêu cầu. Backend đọc gói công khai, tính giá/cọc, kiểm tra lịch theo tài nguyên, khóa hoặc transaction chống trùng, ghi `Booking` cùng snapshot và hold. Request lặp theo cùng idempotency key trả cùng kết quả.
2. **Thanh toán cọc:** backend tạo `Payment` từ `depositSnapshotVnd`. Callback kỹ thuật được xác minh chữ ký, mã sự kiện, số tiền và booking; `PaymentTransaction` cùng trạng thái payment/booking được ghi nhất quán. Callback lặp không nhân đôi tiền.
3. **Phân công:** Admin chọn NAG; backend kiểm tra tài khoản active, `isAvailable`, lịch tuần, ngày nghỉ, khoảng bận và đơn khác tại thời điểm chốt. `BookingAssignment` và `BookingStatusHistory` lưu trong giao dịch phù hợp.
4. **Bàn giao ảnh:** NAG/Admin nhận signed URL sau kiểm tra quyền, upload object, ghi metadata `Photo`, khách chọn ảnh trong hạn mức snapshot, sau đó tải thành phẩm bằng URL ngắn hạn.
5. **AI/thông báo:** backend chỉ gửi dữ liệu tối thiểu sang AI; đề xuất phải khớp catalog/lịch thật. Job gửi thông báo có retry, lỗi gửi không đảo ngược booking/payment đã commit.

### 2.3. Các quyết định chất lượng

- Backend là modular monolith, tránh chia microservices khi chưa có nhu cầu vận hành.
- Kiểm tra quyền theo vai trò **và** sở hữu tài nguyên để ngăn truy cập chéo booking/album.
- Booking, Payment và Album có trạng thái riêng; lịch sử/audit ghi mọi thay đổi quan trọng.
- Giá, cọc, số ảnh và chính sách được snapshot theo booking; sửa catalog không hồi tố.
- Ảnh riêng tư không được đưa vào URL public cố định; presigned URL có hạn và kiểm tra MIME/dung lượng.
- Chỉ ba tác nhân nghiệp vụ; provider ngoài thuộc kiến trúc kỹ thuật.

## 3. Lược đồ use case đầy đủ

![Use case Lumora đầy đủ](diagrams/usecase-full.svg)

*Hình 3.1. Một khung Lumora với 29 use case của ba tác nhân.* [Nguồn dựng SVG](diagrams/render_usecase_full.py).

### 3.1. Khách hàng

| Mã | Use case | Tiền điều kiện và kết quả chính | Ngoại lệ/ràng buộc |
|---|---|---|---|
| C01 | Đăng ký, đăng nhập, khôi phục | Email/mật khẩu hợp lệ; tạo hoặc khôi phục phiên của `CUSTOMER`. | Email trùng, tài khoản inactive, token hết hạn/dùng lại, rate limit. |
| C02 | Xem studio, dịch vụ, portfolio, đánh giá | Nội dung đã công khai; không bắt buộc đăng nhập. | Nội dung nháp/ẩn không trả về public. |
| C03 | Tìm/lọc và xem gói | Lọc danh mục, từ khóa, giá; mở chi tiết gói `PUBLISHED`. | Danh mục ẩn hoặc slug sai không lộ gói. |
| C04 | Nhận tư vấn AI | Nhập nhu cầu/ảnh tham khảo; nhận gợi ý gói/concept có thật. | AI lỗi thì fallback; không bịa giá, slot hay xác nhận đơn. |
| C05 | Kiểm tra lịch trống | Chọn gói/thời điểm; nhận slot khả dụng theo studio và NAG. | Slot chỉ là kết quả tạm, phải kiểm tra lại khi tạo đơn. |
| C06 | Tạo/theo dõi booking | Đăng nhập, gói hợp lệ; tạo đơn với snapshot, hold và mã đơn. | Slot bị chiếm, request lặp, hold hết hạn hoặc gói ngừng công khai. |
| C07 | Thanh toán cọc | Booking còn hiệu lực; tạo yêu cầu trả cọc từ số tiền server. | Mở QR không tự xác nhận; callback sai/lặp/đến muộn xử lý an toàn. |
| C08 | Yêu cầu đổi/hủy lịch | Đơn thuộc khách, trạng thái/chính sách cho phép. | Quá hạn hoặc slot mới không trống thì từ chối/đề xuất khác. |
| C09 | Xem/chọn ảnh và yêu cầu sửa | Album thuộc đơn của khách; chọn tối đa số ảnh theo snapshot. | Không chọn ảnh ngoài album, vượt hạn mức hoặc giai đoạn chưa mở. |
| C10 | Tải album thành phẩm | Album `DELIVERED`; cấp link tải có hạn. | Sai quyền hoặc link hết hạn thì không tải được. |
| C11 | Đánh giá/gửi hỗ trợ | Đánh giá chỉ sau `COMPLETED`; ticket có thể gắn đơn. | Một đánh giá/đơn; không gắn ticket vào đơn người khác. |

### 3.2. Nhiếp ảnh gia

| Mã | Use case | Tiền điều kiện và kết quả chính | Ngoại lệ/ràng buộc |
|---|---|---|---|
| P01 | Nhận lời mời, đăng nhập | Token mời hợp lệ; đặt mật khẩu, kích hoạt tài khoản NAG. | Token cũ/hết hạn hoặc tài khoản inactive bị từ chối. |
| P02 | Cập nhật hồ sơ/portfolio | Sửa hồ sơ của mình; portfolio cá nhân được duyệt mới công khai. | Không sửa hồ sơ/portfolio NAG khác. |
| P03 | Quản lý lịch làm việc | Lưu lịch tuần, ngày nghỉ và thời gian bận. | Khoảng sai/trùng hoặc ảnh hưởng phân công đã chốt cần xử lý xung đột. |
| P04 | Xem booking được phân công | Danh sách/chi tiết đúng các đơn có `BookingAssignment`. | Không đọc đơn NAG khác. |
| P05 | Cập nhật tiến độ chụp | Chuyển trạng thái được phép, ghi người và thời điểm. | Không nhảy trạng thái hoặc sửa đơn chưa được giao. |
| P06 | Tải ảnh preview/thành phẩm | Upload vào album đơn được giao qua signed URL. | File sai loại/dung lượng hoặc sai quyền bị từ chối. |
| P07 | Xử lý yêu cầu sửa ảnh | Xem ghi chú của khách, cập nhật ảnh thành phẩm. | Không sửa yêu cầu ngoài album được giao. |
| P08 | Xem gợi ý chất lượng ảnh | Nhận điểm/lý do từ AI theo batch ảnh được cấp quyền. | Kết quả chỉ tham khảo; AI lỗi không cản trở bàn giao thủ công. |

### 3.3. Admin

| Mã | Use case | Tiền điều kiện và kết quả chính | Ngoại lệ/ràng buộc |
|---|---|---|---|
| A01 | Quản lý studio/chính sách | Sửa hồ sơ, giờ mở cửa, vùng phục vụ, đặt cọc, đổi/hủy. | Đơn cũ giữ chính sách snapshot. |
| A02 | Quản lý danh mục/gói/addon/giá | CRUD mềm; công khai gói/danh mục hợp lệ. | Slug trùng, giá/thông số sai hoặc gói trong danh mục ẩn. |
| A03 | Quản lý portfolio | Tạo, duyệt, ẩn nội dung studio/NAG. | Ảnh chưa duyệt không ra public; xóa có tham chiếu bị kiểm soát. |
| A04 | Mời/quản lý NAG | Tạo hồ sơ, gửi/gửi lại lời mời, đổi trạng thái và khả năng nhận lịch. | Email trùng, token mời đã dùng, NAG inactive không phân công mới. |
| A05 | Xem/xác nhận/điều chỉnh booking | Lọc đơn, xét yêu cầu, đổi/hủy theo state machine. | Không bỏ qua cọc, lịch hoặc lịch sử trạng thái. |
| A06 | Phân công NAG/kiểm tra lịch | Chọn NAG active/khả dụng; ghi assignment. | Lịch trùng hoặc NAG inactive bị từ chối. |
| A07 | Đối soát/ghi nhận thanh toán | Xem giao dịch, khoản cọc và số còn lại; ghi nhận tiền mặt/chuyển khoản cuối. | Mọi thao tác có chứng từ/audit; không nhân đôi giao dịch. |
| A08 | Quản lý album/bàn giao | Kiểm soát preview, ảnh sửa, ảnh thành phẩm và quyền tải. | Không cấp ảnh riêng cho người ngoài đơn. |
| A09 | Xử lý đánh giá/hỗ trợ | Duyệt/phản hồi review, xử lý ticket/khiếu nại. | Ghi lịch sử; không xóa bằng cách làm mất dấu vết. |
| A10 | Xem báo cáo/thông báo/nhật ký | Báo cáo đơn, cọc, doanh thu thực, công nợ, hủy và hiệu suất NAG. | Phân biệt tổng giá trị booking với tiền thực nhận; không tạo số giả khi rỗng. |

**Quy tắc chung:** xác thực/ủy quyền ở backend. Hành vi công khai trước đăng nhập vẫn thuộc tác nhân Khách hàng. Callback thanh toán, gửi email và gọi AI là xử lý bên trong các use case tương ứng, không là tác nhân bổ sung. Luồng chính, ngoại lệ và tiêu chí nghiệm thu chi tiết được ghi ở [SRS mục 4–9](SRS-Lumora.md#4-đặc-tả-use-case-chi-tiết).

## 4. Lược đồ lớp đầy đủ

![Lược đồ lớp Lumora đầy đủ](diagrams/class-full.svg)

*Hình 4.1. 28 lớp miền dữ liệu trong một sơ đồ, nhóm theo sáu miền nhưng không tách thành các sơ đồ riêng.* [Nguồn PlantUML](diagrams/class-full.puml).

### 4.1. Từ điển lớp

| Lớp | Vai trò và thuộc tính quan trọng | Quan hệ/ràng buộc |
|---|---|---|
| `User` | Email, hash mật khẩu, `UserRole`, `UserStatus`. | Email unique; có nhiều phiên/token/booking; tối đa một hồ sơ NAG. |
| `AuthSession` | Refresh session, hash token, hạn dùng, thu hồi. | Thuộc một `User`; hash unique, có thể revoke. |
| `AuthToken` | Token một lần cho reset/mời, mục đích, hạn và `usedAt`. | Thuộc một `User`; không dùng lại. |
| `PhotographerProfile` | Tên hiển thị, chuyên môn, phong cách, khả năng nhận lịch. | `userId` unique; chỉ user role `PHOTOGRAPHER`; một NAG có nhiều lịch/assignment. |
| `StudioSettings` | Cấu hình tên, giờ, địa chỉ, liên hệ và chính sách. | Singleton khóa `lumora`; không có tenant. |
| `ServiceCategory` | Slug, tên, thứ tự và `isActive`. | Một danh mục có nhiều gói; ẩn danh mục ẩn gói khỏi public. |
| `ServicePackage` | Giá, thời lượng, cọc, số ảnh và `PackageStatus`. | Thuộc một danh mục; slug unique; `editedPhotoCount ≤ deliveredPhotoCount`. |
| `ServiceAddon` | Dịch vụ bổ sung, giá và trạng thái. | Liên kết nhiều gói qua `PackageAddon`; giá trong đơn lưu snapshot. |
| `PackageAddon` | Liên kết gói và addon có thể chọn. | Khóa duy nhất `(packageId, addonId)`. |
| `Portfolio` | Bộ ảnh studio hoặc NAG, tên và trạng thái duyệt. | `photographerId` có thể rỗng cho portfolio studio. |
| `PortfolioPhoto` | Metadata và thứ tự ảnh portfolio. | Thuộc một portfolio; chỉ ảnh được duyệt công khai. |
| `WorkingSchedule` | Lịch tuần với giờ bắt đầu/kết thúc. | Thuộc một NAG; khoảng hợp lệ, không trùng theo quy tắc. |
| `ScheduleException` | Ngày nghỉ hoặc khoảng bận đột xuất. | Thuộc một NAG; có `startAt < endAt`; kiểm tra xung đột assignment. |
| `Booking` | Khách, gói, giờ, trạng thái, hold, giá/cọc snapshot. | Thuộc một khách và gói; state transition có lịch sử; không trùng tài nguyên. |
| `BookingAddon` | Addon khách chọn, số lượng, giá snapshot. | Thuộc một booking; unique theo cặp booking/addon nếu một loại chỉ xuất hiện một dòng. |
| `BookingAssignment` | Phân công NAG và thời điểm. | Liên kết booking–NAG; không trùng lịch; NAG active/khả dụng. |
| `BookingStatusHistory` | Trạng thái cũ/mới, người đổi, thời điểm/lý do. | Bất biến theo sự kiện; không ghi đè lịch sử. |
| `Payment` | Khoản cần trả, trạng thái, tham chiếu provider. | Thuộc booking; trạng thái độc lập với booking. |
| `PaymentTransaction` | Mã sự kiện provider, số tiền, thời điểm xác minh. | Thuộc payment; `providerEventId` unique để chống xử lý lặp. |
| `Album` | Album riêng và `AlbumStatus`. | Tối đa một album chính mỗi booking. |
| `Photo` | Metadata, `objectKey`, loại ảnh preview/thành phẩm. | Thuộc một album; file ở object storage, không public mặc định. |
| `PhotoSelection` | Ảnh khách chọn, thời điểm, cờ cần sửa. | Một lựa chọn/ảnh; tổng ảnh và tập con cần sửa theo snapshot. |
| `PhotoRevisionRequest` | Ghi chú và trạng thái yêu cầu sửa. | Thuộc ảnh đã chọn của booking khách; có thể có nhiều vòng yêu cầu theo chính sách. |
| `Review` | Rating, nhận xét và trạng thái duyệt. | Tối đa một review chính thức/booking; booking phải `COMPLETED`. |
| `SupportTicket` | Yêu cầu hỗ trợ, trạng thái và booking tùy chọn. | Thuộc khách; booking liên kết phải thuộc chính khách đó. |
| `Notification` | Loại thông báo, nội dung/tham chiếu, `readAt`. | Thuộc một user; job gửi email tách khỏi trạng thái nghiệp vụ. |
| `AiAnalysis` | Loại phân tích, nguồn, kết quả JSON và chi phí. | Gắn user/tài nguyên nếu có; cache theo đầu vào/phiên bản. |
| `AuditLog` | Người thao tác, hành động, tài nguyên, thời điểm. | Ghi append-only cho thay đổi nhạy cảm; có thể do job hệ thống tạo. |

### 4.2. Quan hệ, bội số và toàn vẹn

- `ServiceCategory 1—0..* ServicePackage`; `ServicePackage n—n ServiceAddon` qua `PackageAddon`. Booking tham chiếu gói và chụp snapshot để không bị sửa giá hồi tố.
- `User(CUSTOMER) 1—0..* Booking`; `Booking 1—0..* BookingAssignment`; `PhotographerProfile 1—0..* BookingAssignment`. Availability kiểm tra cả studio và NAG ở thời điểm ghi.
- `Booking 1—0..* Payment`; `Payment 1—0..* PaymentTransaction`. Payment event unique và callback idempotent; không suy ra đã trả tiền từ UI.
- `Booking 1—0..1 Album`; `Album 1—0..* Photo`; `Photo 1—0..1 PhotoSelection` trong mô hình một khách sở hữu booking. Giới hạn ảnh lấy từ snapshot.
- `Booking 1—0..1 Review`; `User 1—0..* SupportTicket/Notification`; các bản ghi AI/audit tham chiếu user nếu có. Ràng buộc quyền truy cập kiểm tra theo bản ghi ở backend.
- Các trường `...Id` trong hộp lớp chỉ ra khóa ngoại ngay cả khi đường quan hệ không được vẽ để tránh chồng chéo trên sơ đồ lớn. Mọi FK, unique và chỉ mục phải được chốt trong migration.

### 4.3. Ranh giới ứng dụng

Controller nhận HTTP/DTO và gọi service; service sở hữu quy tắc nghiệp vụ và state machine; Prisma/repository truy cập dữ liệu; adapter bọc provider. Không để frontend hoặc provider callback sửa trạng thái booking/payment mà bỏ qua service. Quy tắc chuyển trạng thái và tiêu chí kiểm thử nằm ở [SRS mục 5](SRS-Lumora.md#5-quy-tắc-nghiệp-vụ-và-mô-hình-trạng-thái).

## 5. Liên kết thiết kế với yêu cầu

| Miền | Use case | Lớp chính | Điều kiện nghiệm thu quan trọng |
|---|---|---|---|
| Tài khoản | C01, P01, A04 | User, AuthSession, AuthToken, PhotographerProfile | Quyền theo role, token một lần, thu hồi phiên, lời mời an toàn. |
| Catalog & studio | C02–C03, P02, A01–A03 | StudioSettings, Category, Package, Addon, Portfolio | Public chỉ thấy dữ liệu đã công khai; giá snapshot. |
| Lịch & booking | C05–C06, C08, P03–P05, A05–A06 | Schedule, Exception, Booking, Assignment, History | Không đặt trùng/nhảy trạng thái; quyền theo đơn. |
| Thanh toán | C07, A07 | Payment, PaymentTransaction | Xác minh callback, idempotency, đối soát đúng tiền. |
| Ảnh & hậu mãi | C09–C11, P06–P07, A08–A09 | Album, Photo, Selection, Revision, Review, Ticket | Album riêng tư; giới hạn ảnh; chỉ đánh giá đơn hoàn tất. |
| AI & vận hành | C04, P08, A10 | AiAnalysis, Notification, AuditLog | AI có fallback; báo cáo phân biệt doanh thu thực/giá trị đơn. |

**Nguồn thiết kế chi tiết:** [SRS Lumora](SRS-Lumora.md) là tài liệu chuẩn cho yêu cầu FR, quy tắc BR, luồng UC, trạng thái và kiểm thử nghiệm thu. [Mã nguồn sơ đồ](diagrams/README.md) hướng dẫn sửa và dựng lại các hình khi yêu cầu thay đổi.
