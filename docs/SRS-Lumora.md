# ĐẶC TẢ YÊU CẦU PHẦN MỀM (SRS) — LUMORA

**Phiên bản:** 2.1 · **Cập nhật:** 28/11/2026 · **Trạng thái:** Đặc tả đầy đủ để nhóm phát triển

**Sản phẩm:** Nền tảng đặt lịch và quản lý dịch vụ chụp ảnh trực tuyến cho **một studio Lumora**

## Cập nhật nghiệp vụ 28/11/2026

Luồng thanh toán của **đơn mới** được thay bằng [Quy trình đặt lịch và thanh toán sau buổi chụp](payment-after-shoot.md). Các đoạn bên dưới về đặt cọc/hold/callback cọc là yêu cầu lịch sử của phiên bản trước, chỉ còn áp dụng khi đọc và xử lý đơn cũ. Quy trình mới: đặt lịch xác nhận ngay; sau trạng thái `SHOT`, admin hoặc nhiếp ảnh gia được giao mở QR chuyển khoản **toàn bộ**; webhook xác minh đủ tiền trước khi tiếp tục xử lý ảnh. Ngoại lệ đặt lịch tại quầy: admin có thể mở QR thu toàn bộ ngay khi đơn `CONFIRMED`, không thu cọc. Ba tác nhân nghiệp vụ vẫn là Admin, Khách hàng và Nhiếp ảnh gia.

**Tài liệu liên quan:** [Báo cáo kiến trúc và UML](bao-cao-thiet-ke-he-thong.md), [kế hoạch dự án](../PLANS.md)

> Tài liệu này đặc tả **một hệ thống Lumora hoàn chỉnh**. Kiến trúc, use case và lược đồ lớp đều là sơ đồ toàn hệ thống; không chia sơ đồ theo giai đoạn triển khai.

## 1. Mục đích, phạm vi và thuật ngữ

### 1.1. Mục tiêu

Lumora giúp khách hàng khám phá gói chụp, nhận tư vấn, đặt lịch, thanh toán toàn bộ qua QR sau buổi chụp, theo dõi tiến độ, chọn và nhận ảnh. Nhiếp ảnh gia quản lý lịch và thực hiện công việc được giao. Admin vận hành một studio: quản lý dịch vụ, nhân sự, booking, thanh toán, album, đánh giá và báo cáo.

### 1.2. Ngoài phạm vi

Không có multi-tenant/marketplace, tài khoản chủ studio độc lập, ví nội bộ, rút tiền, chia doanh thu, trình chỉnh sửa ảnh chuyên nghiệp trên web hoặc AI tự quyết định giá, lịch, thanh toán. Không tạo vai trò thứ tư chỉ để biểu diễn một hệ thống tích hợp.

### 1.3. Đúng ba tác nhân nghiệp vụ

| Tác nhân | Mô tả | Phạm vi quyền |
|---|---|---|
| **Khách hàng** (`CUSTOMER`) | Người có nhu cầu chụp ảnh; có thể truy cập nội dung công khai trước khi đăng nhập. | Đăng ký, xem dịch vụ, tạo và theo dõi booking của mình, thanh toán, chọn/nhận ảnh, đánh giá, gửi hỗ trợ. |
| **Nhiếp ảnh gia** (`PHOTOGRAPHER`) | Nhân sự chụp ảnh do admin mời hoặc quản lý. | Sửa hồ sơ của mình, quản lý lịch, xem booking được phân công, cập nhật tiến độ và ảnh trong phạm vi được giao. |
| **Quản trị viên** (`ADMIN`) | Người điều hành studio Lumora. | Quản lý studio, dịch vụ, nhân sự, lịch, booking, tiền, album, hỗ trợ và báo cáo. |

Các hệ thống SMTP, cổng thanh toán, object storage và API AI là **phụ thuộc/tích hợp kỹ thuật**, được mô tả ở kiến trúc và giao diện ngoài. Chúng **không phải tác nhân use case**. “Khách vãng lai” là trạng thái chưa đăng nhập của tác nhân Khách hàng, không là tác nhân thứ tư. Phân quyền nghiệp vụ chỉ gồm ba vai trò trong bảng trên.

### 1.4. Thuật ngữ

| Thuật ngữ | Nghĩa |
|---|---|
| Gói chụp | Sản phẩm dịch vụ có giá, thời lượng, số ảnh và trạng thái công khai. |
| Booking | Đơn đặt dịch vụ gắn với khách, gói và thời gian chụp; lưu giá tại thời điểm đặt. |
| Slot | Khoảng thời gian có thể nhận lịch sau khi tính giờ studio, lịch NAG, thời lượng và buffer. |
| Hold | Dữ liệu lịch sử của đơn cũ chờ cọc; đơn mới không tạo hold. |
| Album | Tập ảnh riêng của một booking, có ảnh preview, ảnh được chọn và ảnh bàn giao. |
| Snapshot | Bản sao giá, thông số gói và chính sách tại thời điểm đặt. |
| Idempotency | Xử lý lặp cùng một yêu cầu/sự kiện nhưng chỉ tạo một hiệu ứng nghiệp vụ. |

## 2. Bối cảnh và kiến trúc hệ thống

### 2.1. Kiến trúc toàn hệ thống

Frontend Next.js cung cấp ba khu vực public/customer, photographer và admin; backend NestJS là **modular monolith** với REST API; PostgreSQL là nguồn dữ liệu nghiệp vụ; Redis phục vụ rate limit, queue và dữ liệu tạm. Ảnh riêng tư lưu ở object storage. Các tích hợp thanh toán, AI và email được che sau adapter để thay nhà cung cấp mà không sửa quy tắc nghiệp vụ.

![Kiến trúc Lumora đầy đủ](diagrams/architecture-full.svg)

*Hình 2.1. Kiến trúc đầy đủ; cột bên phải là hạ tầng và tích hợp kỹ thuật, không phải tác nhân use case.* [Nguồn dựng SVG](diagrams/render_architecture_full.py).

| Lớp/ranh giới | Thành phần | Trách nhiệm và nguyên tắc phụ thuộc |
|---|---|---|
| Presentation | Next.js, shadcn/ui, form, DataTable | Gửi request có phiên; hiển thị trạng thái tải/rỗng/lỗi; kiểm tra form để cải thiện UX. Không quyết định quyền hoặc trạng thái booking. |
| API/Application | NestJS controller, DTO, guard, service | Xác thực/ủy quyền, validation, orchestration và quy tắc chuyển trạng thái. Controller không truy cập storage/provider trực tiếp. |
| Domain/Persistence | Prisma, PostgreSQL | Lưu nguồn sự thật cho user, catalog, lịch, booking, payment, album, review và audit. Transaction tại ranh giới thay đổi nhiều bản ghi. |
| Async/Cache | Redis + job queue | Rate limit, thông báo và phân tích ảnh nền; Redis không thay thế PostgreSQL cho trạng thái đơn/tiền. |
| Integration | Payment, AI, SMTP, object storage | Adapter có timeout, log và hợp đồng dữ liệu; callback payment phải xác minh. File riêng tư cấp quyền bằng URL ngắn hạn. |

### 2.2. Quyết định kiến trúc bắt buộc

1. Một studio duy nhất; `StudioSettings` singleton, không thêm `tenantId`.
2. Xác thực và phân quyền ở backend; kiểm tra quyền theo bản ghi đối với booking và album, không chỉ theo vai trò.
3. Booking, payment và album có vòng đời riêng; không dồn vào một enum.
4. Tránh lịch trùng bằng transaction/ràng buộc DB hoặc khóa phù hợp; chỉ kiểm tra slot ở frontend là không đủ.
5. Giá và chính sách được chụp vào booking; thay gói chụp không làm đổi đơn cũ.
6. Sự kiện bên ngoài như webhook là luồng kỹ thuật; người dùng nhìn thấy kết quả qua use case Thanh toán/Đối soát.
7. Mỗi module có API/DTO/test riêng; không triển khai hàng loạt route placeholder cho module chưa xây.

### 2.3. Giao diện ngoài

| Giao diện | Hợp đồng cần có |
|---|---|
| Trình duyệt ↔ API | REST JSON phiên bản `/api/v1`, cookie HttpOnly, lỗi chuẩn `code/message/requestId`, phân trang/lọc/sort bằng query; OpenAPI được cập nhật theo endpoint thực. |
| Backend ↔ PostgreSQL | Prisma migration có kiểm soát; unique/index/FK và transaction cho thao tác nhiều bước. |
| Backend ↔ cổng thanh toán | Tạo QR chuyển khoản toàn bộ sau buổi chụp từ giá snapshot; callback xác minh chữ ký, mã sự kiện unique, đối chiếu số tiền/đơn, chịu được sự kiện lặp/trễ. |
| Backend ↔ object storage | Presigned upload/download ngắn hạn sau khi kiểm tra quyền; metadata, loại tệp, dung lượng và trạng thái xử lý lưu DB. |
| Backend ↔ AI API | Chỉ gửi dữ liệu tối thiểu; timeout, giới hạn chi phí, fallback; kết quả là gợi ý và phải đối chiếu catalog/lịch thật. |
| Backend ↔ SMTP | Gửi thư mời, reset và thông báo; retry/job cho thông báo nghiệp vụ; không dùng email làm nguồn sự thật cho trạng thái đơn. |

## 3. Lược đồ use case và danh mục yêu cầu

### 3.1. Lược đồ use case toàn hệ thống

![Use case Lumora đầy đủ](diagrams/usecase-full.svg)

*Hình 3.1. Một khung hệ thống với đúng ba tác nhân và 29 use case.* [Nguồn dựng SVG](diagrams/render_usecase_full.py).

Mã `Cxx`, `Pxx`, `Axx` trong hình định danh từng use case theo tác nhân. Các luồng đặc tả ở mục 4 gom thao tác liên quan thành `UC-01`–`UC-10`; bảng dưới đây nối mã trong sơ đồ với yêu cầu và luồng chi tiết.

| Mã trong sơ đồ | Luồng đặc tả liên quan | Nhóm yêu cầu |
|---|---|---|
| C01, P01 | UC-01, UC-03 | FR-AUTH |
| C02–C03, P02, A01–A03 | UC-02, UC-03 | FR-STUDIO, FR-CAT, FR-PORT, FR-STAFF |
| C04, P08 | UC-09 | FR-AI |
| C05–C06, C08, P03–P05, A05–A06 | UC-04, UC-06 | FR-SCH, FR-BOOK |
| C07, A07 | UC-05 | FR-PAY |
| C09–C10, P06–P07, A08 | UC-07 | FR-ALBUM |
| C11, A09 | UC-08 | FR-REVIEW |
| A04 | UC-03 | FR-STAFF |
| A10 | UC-10 | FR-ADMIN, FR-NOTIF, FR-AUDIT |

### 3.2. Ma trận yêu cầu chức năng

**Mức ưu tiên:** P0 = phải có để vận hành luồng đặt lịch; P1 = hoàn thiện quy trình sản phẩm; P2 = tăng giá trị. Mỗi dòng là tiêu chí nghiệm thu ở cấp tính năng; quy tắc chi tiết nằm ở mục 4–6.

| ID | Tác nhân | Yêu cầu và kết quả kiểm chứng | Ưu tiên |
|---|---|---|---|
| FR-AUTH-01 | Khách hàng | Đăng ký bằng email hợp lệ, mật khẩu đạt chính sách; email trùng bị từ chối; tạo `CUSTOMER`. | P0 |
| FR-AUTH-02 | Cả ba | Đăng nhập, refresh, đăng xuất; tài khoản khóa/inactive không tạo phiên; truy cập sai quyền bị 403. | P0 |
| FR-AUTH-03 | Cả ba | Quên/reset mật khẩu bằng token một lần có hạn; reset thu hồi phiên cũ. | P0 |
| FR-AUTH-04 | Admin, NAG | Admin mời NAG; NAG chấp nhận lời mời, đặt mật khẩu; gửi lại lời mời vô hiệu token trước. | P0 |
| FR-STUDIO-01 | Admin | Sửa thông tin, giờ mở cửa và chính sách của studio duy nhất; public đọc bản công khai. | P0 |
| FR-CAT-01 | Admin | CRUD mềm danh mục; chỉ danh mục hoạt động xuất hiện công khai; không xóa cứng khi có gói tham chiếu. | P0 |
| FR-CAT-02 | Admin | Tạo/sửa/công khai/lưu trữ gói; giá, thời lượng và số ảnh hợp lệ; không công khai trong danh mục ẩn. | P0 |
| FR-CAT-03 | Khách hàng | Xem/tìm/lọc gói công khai, mở chi tiết bằng slug; kết quả không lộ gói nháp/lưu trữ. | P0 |
| FR-CAT-04 | Admin | Quản lý addon áp dụng cho gói; giá addon được lưu snapshot trong booking khi khách chọn. | P1 |
| FR-PORT-01 | Admin, NAG | Admin quản lý portfolio studio/NAG; NAG chỉ sửa portfolio cá nhân được cấp quyền; public chỉ xem ảnh đã duyệt. | P1 |
| FR-STAFF-01 | Admin | Tạo/sửa/vô hiệu NAG, quản lý hồ sơ và trạng thái nhận lịch; danh sách tìm/lọc/phân trang. | P0 |
| FR-STAFF-02 | NAG | Xem/sửa hồ sơ của mình; không sửa hồ sơ NAG khác. | P0 |
| FR-SCH-01 | NAG | Cập nhật lịch tuần, ngày nghỉ và khoảng bận; khoảng trùng/không hợp lệ bị từ chối. | P0 |
| FR-SCH-02 | Khách hàng, Admin | Tính slot từ giờ studio, lịch NAG, thời lượng/buffer và booking hiện có; kết quả được kiểm tra lại tại lúc ghi đơn. | P0 |
| FR-BOOK-01 | Khách hàng | Tạo booking từ gói, slot, địa điểm và yêu cầu; lưu snapshot, xác nhận lịch và phân công NAG ngay, trả mã đơn. | P0 |
| FR-BOOK-02 | Khách hàng | Chỉ xem booking của mình và lịch sử trạng thái; yêu cầu đổi/hủy theo chính sách. | P0 |
| FR-BOOK-03 | Admin | Xem/lọc đơn, tạo lịch tại quầy với gói/giá/khách hiện có hoặc khách vãng lai, chọn slot và NAG khả dụng, đổi lịch và phân công; mọi transition ghi lịch sử. | P0 |
| FR-BOOK-04 | NAG | Xem đơn được phân công, cập nhật tiến độ cho phép; không xem đơn ngoài phân công. | P0 |
| FR-PAY-01 | Khách hàng, Admin, NAG | Sau `SHOT`, admin hoặc NAG được giao mở QR chuyển khoản toàn bộ từ giá snapshot; riêng lịch tại quầy, admin được mở QR khi `CONFIRMED`. Khách xem QR/trạng thái; mở QR không làm đơn thành đã thanh toán. | P0 |
| FR-PAY-02 | Admin | Mở QR, xem giao dịch và đối soát khoản sai số tiền, trùng hoặc muộn với audit. | P0 |
| FR-PAY-03 | — (xử lý kỹ thuật) | Hệ thống chỉ ghi nhận callback hợp lệ một lần; callback sai chữ ký/số tiền/đơn bị từ chối và ghi log. Đây không là use case hoặc tác nhân thứ tư. | P0 |
| FR-ALBUM-01 | NAG, Admin | Tạo album theo booking, upload preview/thành phẩm, quản lý trạng thái và quyền truy cập file. | P1 |
| FR-ALBUM-02 | Khách hàng | Xem album của mình, chọn ảnh trong hạn mức gói, ghi chú chỉnh sửa, tải ảnh bàn giao được cấp quyền. | P1 |
| FR-REVIEW-01 | Khách hàng | Chỉ đánh giá booking hoàn tất, mỗi booking tối đa một đánh giá chính thức. | P1 |
| FR-REVIEW-02 | Admin | Duyệt/phản hồi đánh giá, xử lý yêu cầu hỗ trợ hoặc khiếu nại và lưu lịch sử. | P1 |
| FR-NOTIF-01 | Cả ba | Nhận thông báo trong ứng dụng ở các mốc đơn/tiền/album; email gửi nền, lỗi gửi không đảo ngược giao dịch. | P1 |
| FR-ADMIN-01 | Admin | Dashboard hiển thị số đơn, doanh thu thực nhận, công nợ sau chụp, hủy, hiệu suất và việc sắp tới; phân biệt số thực và giá trị đơn. | P1 |
| FR-AI-01 | Khách hàng | Gợi ý gói và concept từ nhu cầu, chỉ tham chiếu gói đang có; thông báo khi AI không khả dụng. | P2 |
| FR-AI-02 | NAG, Admin | Phân tích chất lượng ảnh theo batch; kết quả có lý do, là gợi ý, có cache/giới hạn chi phí. | P2 |
| FR-AUDIT-01 | Admin | Tra cứu lịch sử thay đổi booking, payment, album, nhân sự và cấu hình với người thực hiện/thời điểm. | P1 |

### 3.3. Quyền theo tài nguyên

| Tài nguyên | Khách hàng | Nhiếp ảnh gia | Admin |
|---|---|---|---|
| Gói/danh mục công khai | Đọc | Đọc | Đọc/ghi mọi trạng thái |
| Booking | Tạo, đọc và yêu cầu đổi/hủy **của mình** | Đọc/cập nhật tiến độ **được phân công** | Đọc/điều phối toàn studio |
| Thanh toán | Xem QR và trạng thái **của mình** | Mở/xem QR **đơn được phân công** sau chụp | Mở QR/đối soát toàn studio |
| Album/ảnh | Chọn/tải **theo booking của mình** | Upload/xem **theo phân công** | Quản lý theo quyền vận hành |
| Lịch NAG | Xem slot công khai | Sửa **lịch của mình** | Xem/điều chỉnh theo vận hành |
| Hồ sơ NAG | Xem phần công khai | Sửa **của mình** | Tạo/sửa/vô hiệu |
| Studio/báo cáo/audit | Đọc thông tin công khai | Đọc thông tin cần cho công việc | Quản lý/xem toàn bộ |

## 4. Đặc tả use case chi tiết

### UC-01 — Đăng ký, đăng nhập và khôi phục tài khoản

**Tác nhân:** Khách hàng (đăng ký); cả ba vai trò (đăng nhập/khôi phục). **Tiền điều kiện:** Email hợp lệ; khi đăng nhập tài khoản đang hoạt động. **Hậu điều kiện:** Có phiên hợp lệ hoặc mật khẩu mới; token một lần đã tiêu thụ.

1. Người dùng gửi email/mật khẩu; hệ thống kiểm tra định dạng, độ dài và email duy nhất.
2. Đăng ký tạo `User(CUSTOMER)`; đăng nhập so khớp mật khẩu, tạo session và cookie HttpOnly.
3. Quên mật khẩu nhận email; nếu tồn tại tài khoản, hệ thống tạo token ngắn hạn và gửi link, phản hồi không tiết lộ email có tồn tại hay không.
4. Reset xác minh token còn hạn/chưa dùng, đổi hash mật khẩu, dùng token một lần và thu hồi phiên cũ.
5. Sai thông tin, token hết hạn, tài khoản inactive hoặc vượt rate limit: trả lỗi an toàn, không tạo phiên.

### UC-02 — Quản lý catalog, addon và portfolio

**Tác nhân:** Admin; NAG chỉ với portfolio cá nhân được cấp quyền. **Tiền điều kiện:** Phiên hợp lệ; Admin có quyền ghi catalog. **Hậu điều kiện:** Dữ liệu catalog/portfolio hợp lệ và truy vấn public phản ánh trạng thái duyệt.

1. Admin tìm/lọc/phân trang danh mục hoặc gói, mở Dialog danh mục hoặc trang Create/Edit gói.
2. Hệ thống kiểm tra slug duy nhất, giá/thời lượng/số ảnh hợp lệ; `editedPhotoCount ≤ deliveredPhotoCount`.
3. Admin lưu bản nháp, công khai, ẩn danh mục hoặc lưu trữ gói; server kiểm tra gói công khai phải ở danh mục hoạt động.
4. Public API chỉ trả gói `PUBLISHED` trong danh mục hoạt động. Gói đã nằm trong booking vẫn được giữ snapshot dù catalog đổi.
5. Admin cấu hình addon và giá áp dụng; giá addon được chụp vào booking lúc khách chọn. Admin duyệt/ẩn portfolio studio và portfolio NAG; NAG chỉ sửa nội dung cá nhân được cấp quyền.
6. Xung đột slug, dữ liệu sai, thiếu quyền: không ghi thay đổi; UI giữ form và nêu lỗi trường. Xóa cứng dữ liệu có tham chiếu bị chặn. Ảnh portfolio chưa duyệt không xuất hiện public.

### UC-03 — Quản lý nhiếp ảnh gia

**Tác nhân:** Admin; NAG tham gia chấp nhận lời mời và sửa hồ sơ riêng. **Tiền điều kiện:** Admin đăng nhập; email mời chưa dùng. **Hậu điều kiện:** Tài khoản/hồ sơ NAG nhất quán.

1. Admin tạo hồ sơ và gửi lời mời; hệ thống tạo user trạng thái `INVITED` và hồ sơ trong một transaction.
2. NAG mở liên kết còn hạn, đặt mật khẩu, tài khoản chuyển `ACTIVE`; sau đó chỉnh sửa hồ sơ của mình.
3. Admin đổi trạng thái hoạt động/khả năng nhận lịch; NAG inactive không được phân công mới.
4. Nếu email gửi lỗi sau khi tạo tài khoản, admin được gửi lại lời mời; token cũ bị vô hiệu. Tài khoản `INVITED` không được kích hoạt chỉ bằng thao tác đổi trạng thái.

### UC-04 — Kiểm tra lịch và tạo booking

**Tác nhân:** Khách hàng. **Tiền điều kiện:** Đăng nhập, gói đang công khai, slot hợp lệ. **Hậu điều kiện:** Tạo đúng một booking `CONFIRMED` với giá snapshot, hoặc không tạo gì.

1. Khách chọn gói, ngày/giờ, địa điểm và yêu cầu; hệ thống trả các slot dựa trên giờ studio, lịch NAG, ngày nghỉ, buffer và đơn đã chiếm chỗ.
2. Khách xác nhận; backend kiểm tra lại gói, giá, chính sách, slot và quyền trong giao dịch có khóa theo NAG.
3. Backend tạo booking `CONFIRMED`, phân công NAG, snapshot giá/thông số/chính sách và chiếm slot ngay. Không tạo hold hay Payment; không thu cọc.
4. Nếu hai khách chọn cùng slot, chỉ một giao dịch thành công; người còn lại nhận lỗi xung đột. Request lặp cùng idempotency key không tạo đơn thứ hai.

### UC-05 — Mở QR và đối soát thanh toán sau buổi chụp

**Tác nhân:** Admin, NAG được phân công (mở/xem QR); Khách hàng (xem QR và trạng thái); Admin (đối soát). **Tiền điều kiện:** Booking ở `SHOT` và có giá snapshot hợp lệ; admin có thể mở sớm ở `CONFIRMED` khi khách chuyển khoản toàn bộ tại quầy. **Hậu điều kiện:** Payment `FINAL` được xác minh đủ tiền; buổi chụp được phép chuyển tiếp.

1. Sau khi đánh dấu chụp xong, admin hoặc NAG được giao bấm mở QR. Với khách thanh toán ngay tại quầy, chỉ admin mở QR lúc `CONFIRMED`. Backend tính toàn bộ số tiền phải thu từ giá snapshot, tạo hoặc trả lại một Payment `FINAL/PENDING` với mã duy nhất.
2. Khách quét VietQR chứa tài khoản, số tiền và nội dung chuyển khoản. Việc hiển thị QR không ghi nhận doanh thu.
3. Webhook SePay hợp lệ, đúng mã và số tiền mới ghi `SUCCEEDED` vào Payment và `PaymentTransaction` trong giao dịch có khóa. Callback lặp không ghi tiền lần hai.
4. Sai chữ ký bị từ chối; sai số tiền, chuyển trùng hoặc tiền đến sau khi hủy được đánh dấu cần đối soát. Admin xử lý ở module Thanh toán.
5. Trước khi Payment đủ tiền, server từ chối `SHOT → PHOTO_SELECTION/EDITING`. Sau khi đã đủ, NAG tiếp tục luồng ảnh. Không xây ví hoặc số dư khách.

### UC-06 — Phân công và thực hiện lịch chụp

**Tác nhân:** Khách hàng, Admin, NAG. **Tiền điều kiện:** Slot hợp lệ và NAG active/khả dụng. **Hậu điều kiện:** Booking có phân công, trạng thái và lịch sử.

1. Khi khách đặt lịch, backend kiểm tra và phân công NAG ngay trong giao dịch tạo đơn; admin có thể đổi người phụ trách theo quy tắc kiểm tra xung đột.
2. NAG thấy đúng đơn được giao, bắt đầu chụp trong cửa sổ cho phép và đánh dấu `SHOT` khi hoàn tất. Mọi bước lưu lịch sử.
3. Khách có thể yêu cầu đổi/hủy trước giờ chụp; hủy đơn mới không phát sinh phí/cọc/hoàn tiền. Đơn cũ đã cọc dùng snapshot chính sách lịch sử.
4. Không sửa trực tiếp thời gian, giá hay phân công mà bỏ qua lịch sử và kiểm tra quyền.

### UC-07 — Album, chọn ảnh và bàn giao

**Tác nhân:** NAG, Khách hàng, Admin. **Tiền điều kiện:** Booking đủ điều kiện tạo album; người thao tác có quyền trên booking. **Hậu điều kiện:** Album và lựa chọn ảnh nhất quán, file chỉ được cấp quyền cho người phù hợp.

1. NAG được phân công hoặc admin tạo album, tải ảnh preview qua URL có hạn; metadata lưu DB, object storage giữ file.
2. Khách xem album riêng, chọn tối đa `deliveredPhotoCount` ảnh để nhận; trong số đó đánh dấu tối đa `editedPhotoCount` ảnh cần chỉnh sửa và gửi ghi chú.
3. NAG/admin nhận yêu cầu, tải ảnh thành phẩm, chuyển album `DELIVERED`; khách được cấp link tải ngắn hạn.
4. Nếu tệp sai loại/dung lượng, quyền sai, chọn vượt hạn mức hoặc album chưa đến bước tương ứng, hệ thống từ chối. Ảnh riêng tư không có URL public cố định.

### UC-08 — Đánh giá và hỗ trợ

**Tác nhân:** Khách hàng, Admin. **Tiền điều kiện:** Đánh giá chỉ khi booking `COMPLETED`; yêu cầu hỗ trợ có thể được mở theo booking của khách. **Hậu điều kiện:** Một đánh giá chính thức hoặc ticket có lịch sử xử lý.

1. Khách gửi một đánh giá chính thức cho mỗi booking hoàn tất; hệ thống kiểm tra sở hữu đơn và unique theo booking.
2. Admin kiểm duyệt/phản hồi; quyết định hiển thị công khai theo chính sách, mọi thay đổi có dấu vết.
3. Khách mở yêu cầu hỗ trợ; hệ thống liên kết booking nếu có; admin phân loại, phản hồi và đóng.
4. Đơn chưa hoàn tất, đánh giá trùng hoặc ticket trỏ booking của người khác bị từ chối.

### UC-09 — Tư vấn và phân tích ảnh bằng AI

**Tác nhân:** Khách hàng (tư vấn); NAG/Admin (xem phân tích ảnh). **Tiền điều kiện:** Catalog có dữ liệu gói thực; ảnh phân tích thuộc tài nguyên được cấp quyền. **Hậu điều kiện:** Có gợi ý kèm nguồn và giới hạn, không có quyết định nghiệp vụ tự động.

1. Khách nhập nhu cầu hoặc ảnh tham khảo; backend lọc gói có thật theo ngân sách, phong cách và điều kiện công khai, rồi yêu cầu AI diễn giải/gợi ý concept.
2. Nếu nêu giá hoặc slot, backend đối chiếu bảng giá/lịch thật trước khi trả; giao diện luôn yêu cầu khách tự xác nhận đặt lịch.
3. NAG/Admin gửi batch ảnh được cấp quyền để phân tích độ sắc nét/ánh sáng/bố cục; kết quả có lý do, cache theo nội dung/phiên bản phân tích.
4. Khi AI timeout, vượt chi phí hoặc trả gói không tồn tại, hệ thống dùng fallback tìm kiếm/gợi ý theo quy tắc; không tạo giá/booking/thanh toán giả.

### UC-10 — Theo dõi vận hành và báo cáo

**Tác nhân:** Admin. **Tiền điều kiện:** Phiên `ADMIN`. **Hậu điều kiện:** Chỉ số và lịch sử thay đổi có thể kiểm chứng từ dữ liệu giao dịch.

1. Admin lọc khoảng thời gian; hệ thống tính booking theo trạng thái, tiền đã nhận, công nợ sau chụp, doanh thu thực nhận, hủy và hiệu suất NAG từ DB.
2. Admin mở một chỉ số để xem bản ghi nguồn; tổng giá trị booking được trình bày riêng với tiền đã nhận.
3. Admin tra audit của các thay đổi quan trọng và tình trạng thông báo; lỗi gửi email không bị diễn giải thành lỗi thanh toán/booking.
4. Nếu chưa có dữ liệu, dashboard hiển thị trạng thái rỗng, không tạo số giả.

## 5. Quy tắc nghiệp vụ và mô hình trạng thái

| ID | Quy tắc bất biến |
|---|---|
| BR-01 | Mọi booking thuộc đúng một khách và một gói; `priceSnapshotVnd`, thời lượng, ảnh và chính sách không bị cập nhật ngầm khi sửa catalog. |
| BR-02 | Một slot không thể có hai booking/assignment chiếm dụng cùng tài nguyên tại cùng thời điểm, kể cả hai request đồng thời. Đơn mới chiếm slot ngay khi xác nhận. |
| BR-03 | Booking chỉ chuyển trạng thái theo bảng transition; mỗi lần đổi ghi người thực hiện, thời điểm, lý do và trạng thái cũ/mới. |
| BR-04 | Trạng thái payment không suy ra từ frontend; chỉ callback xác minh hoặc thao tác admin có audit mới làm thay đổi khoản đã nhận. |
| BR-05 | `providerEventId` và idempotency key phải unique trong phạm vi phù hợp; callback lặp không nhân đôi tiền/đơn. |
| BR-06 | Khách chỉ truy cập đơn/album của mình; NAG chỉ truy cập đơn/album được giao; admin thao tác toàn studio. Kiểm tra theo ID ở backend. |
| BR-07 | Một booking tối đa một đánh giá chính thức; chỉ sau `COMPLETED`. |
| BR-08 | Số ảnh được chọn để nhận không vượt `deliveredPhotoCount` snapshot; tập con cần chỉnh sửa không vượt `editedPhotoCount` snapshot; yêu cầu chỉnh sửa chỉ thuộc ảnh đã chọn trong album của booking tương ứng. |
| BR-09 | NAG `INVITED`/inactive hoặc `isAvailable=false` không được nhận phân công mới. |
| BR-10 | AI không tự tạo gói/giá/slot, không ra quyết định nghiệp vụ; kết quả không chắc chắn phải được đánh dấu gợi ý. |

**Tham số vận hành để nhóm triển khai thống nhất:** Đơn mới được xác nhận và phân công ngay; không giữ chỗ chờ cọc. Server khóa theo NAG và kiểm tra xung đột trong giao dịch tạo booking. Giá gói và dịch vụ thêm được lưu snapshot; Payment `FINAL` chỉ tạo sau `SHOT`, đúng toàn bộ số tiền còn phải thu. Admin cấu hình giờ studio, vùng phục vụ, buffer chuẩn bị và chính sách đổi/hủy; booking cũ vẫn dùng snapshot lịch sử. Khả dụng được xét theo tài nguyên cụ thể, không mặc định toàn studio chỉ nhận một đơn tại mọi thời điểm.

### 5.1. State machine booking mục tiêu

| Từ trạng thái | Sang trạng thái | Người kích hoạt hoặc điều kiện | Kiểm tra bắt buộc |
|---|---|---|---|
| Mới tạo | `CONFIRMED` | Khách đặt lịch | Slot/giá snapshot/NAG hợp lệ; không có cọc hoặc hold. |
| `CONFIRMED` | `IN_PROGRESS` | NAG bắt đầu | Có phân công, đến thời điểm hợp lệ. |
| `IN_PROGRESS` | `SHOT` | NAG kết thúc chụp | Buổi chụp đang diễn ra. |
| `SHOT` | `PHOTO_SELECTION` | NAG gửi preview | Payment `FINAL` đã đủ tiền; có ảnh preview hợp lệ. |
| `SHOT` | `EDITING` | NAG bỏ qua bước chọn ảnh | Payment `FINAL` đã đủ tiền. |
| `PHOTO_SELECTION` | `EDITING` | Khách chốt ảnh | Đúng hạn mức và không thiếu ảnh cần chọn. |
| `EDITING` | `DELIVERED` | NAG bàn giao | File thành phẩm và quyền tải hợp lệ. |
| `DELIVERED` | `COMPLETED` | Admin xác nhận | Lưu thời điểm hoàn tất. |
| Trạng thái cho phép | `RESCHEDULE_REQUESTED` | Khách yêu cầu đổi | Theo chính sách snapshot; admin duyệt và kiểm tra slot mới. |
| Trạng thái cho phép | `CANCELLED` | Khách/Admin theo chính sách | Lý do và giải phóng lịch được ghi rõ; đơn mới trước chụp không có phí cọc. |

`PENDING_DEPOSIT`, `DEPOSIT_PAID`, `EXPIRED` và hold vẫn được backend đọc cho **đơn lịch sử**; đơn mới không đi qua các trạng thái này.

### 5.2. Ràng buộc dữ liệu chính

`User.email`, slug danh mục/gói, hash token/phiên và mã sự kiện payment cần unique. Mỗi `PhotoSelection` unique theo `photoId` trong mô hình một khách sở hữu booking. FK áp dụng cho booking → user/package, assignment → booking/NAG, album → booking, photo → album và payment → booking. Đặt index theo `Booking(customerId, createdAt)`, `Booking(status, startAt)`, `BookingAssignment(photographerId, startAt)`, `Payment(bookingId, status)` và bảng lịch theo NAG/thời gian. Ràng buộc chống overlap cần được thiết kế cụ thể ở migration (ví dụ khóa theo tài nguyên kết hợp transaction hoặc exclusion constraint PostgreSQL), không dựa vào index thường.

## 6. Kiến trúc dữ liệu và lược đồ lớp

### 6.1. Một lược đồ lớp cho toàn bộ miền nghiệp vụ

![Lược đồ lớp Lumora đầy đủ](diagrams/class-full.svg)

*Hình 6.1. Toàn bộ 28 lớp trong một sơ đồ: tài khoản, studio, catalog, lịch, booking, tiền, ảnh, hỗ trợ, AI và audit.* [Nguồn PlantUML](diagrams/class-full.puml).

| Cụm lớp | Lớp và quan hệ cần chốt khi triển khai |
|---|---|
| Tài khoản & studio | `User` có vai trò/trạng thái; `AuthSession`, `AuthToken`; tối đa một `PhotographerProfile`; `StudioSettings` singleton. |
| Catalog & portfolio | `ServiceCategory 1—n ServicePackage`; `ServicePackage n—n ServiceAddon` qua `PackageAddon`; `BookingAddon` lưu giá snapshot; `Portfolio 1—n PortfolioPhoto`, portfolio có thể thuộc studio hoặc NAG. |
| Lịch & đơn | `PhotographerProfile 1—n WorkingSchedule/ScheduleException`; `User(CUSTOMER) 1—n Booking`; `Booking 1—n BookingAssignment/BookingStatusHistory`. |
| Tiền | `Booking 1—n Payment`; `Payment 1—n PaymentTransaction`; event provider unique; hoàn tiền là giao dịch riêng có audit. |
| Ảnh | `Booking 1—0..1 Album`; `Album 1—n Photo`; `Photo 1—n PhotoSelection/PhotoRevisionRequest`; chỉ metadata nằm DB. |
| Hậu mãi & vận hành | `Booking 1—0..1 Review`; `SupportTicket` liên kết khách và có thể liên kết booking; `Notification`, `AiAnalysis`, `AuditLog` theo nguồn phát sinh. |

Đây là **mô hình lớp thống nhất của sản phẩm**. Thuộc tính khóa ngoại trong lớp bổ sung cho các quan hệ được vẽ; bảng chi tiết từng lớp, lực lượng quan hệ và ràng buộc nằm trong [báo cáo thiết kế hệ thống](bao-cao-thiet-ke-he-thong.md). Khi hiện thực, migration phải giữ tương thích dữ liệu sẵn có và chốt index, unique, cascade/restrict theo quy tắc nghiệp vụ.

### 6.2. Lớp ứng dụng và ranh giới module

Backend gồm `AuthModule`, `StudioModule`, `CatalogModule`, `StaffModule`, `SchedulingModule`, `BookingModule`, `PaymentModule`, `AlbumModule`, `ReviewSupportModule`, `AiModule`, `NotificationModule` và `AuditModule`. API gọi service; service sở hữu state transition; repository/Prisma truy cập DB; provider adapter chỉ giao tiếp hệ thống ngoài. Không cho frontend tự ghi payment hoặc chuyển trạng thái booking.

## 7. Yêu cầu phi chức năng và tiêu chí nghiệm thu

Các ngưỡng dưới đây là **mục tiêu nghiệm thu đề xuất** cho môi trường thử nghiệm của đồ án, cần chốt cấu hình tải trước khi đo; không phải cam kết production hiện tại.

| ID | Nhóm | Tiêu chí nghiệm thu |
|---|---|---|
| NFR-01 | Bảo mật | Tất cả API ghi yêu cầu phiên và quyền; kiểm thử chéo `customerId`, `photographerId`, `bookingId`, `albumId` phải trả 403/404, không rò dữ liệu. |
| NFR-02 | Phiên | Cookie HttpOnly/Secure ở production, refresh rotation, thu hồi khi logout/reset; rate limit login/reset; mật khẩu chỉ lưu hash. |
| NFR-03 | Dữ liệu tiền | Callback giả chữ ký/sai số tiền/lặp ít nhất 3 lần không làm tăng số tiền ghi nhận; audit đầy đủ. |
| NFR-04 | Đồng thời | 20 request cùng đặt một slot trên cùng tài nguyên có sức chứa một chỉ tối đa một booking chiếm chỗ thành công trong bài kiểm thử đồng thời. |
| NFR-05 | Hiệu năng | Với dữ liệu kiểm thử 10.000 gói/100.000 booking, p95 API catalog/table < 800 ms và p95 kiểm tra slot < 1,5 s, không tính độ trễ provider ngoài. |
| NFR-06 | Khả dụng UX | Giao diện responsive từ 360 px; form có nhãn, lỗi theo trường; keyboard focus và loading/empty/error/success state ở luồng chính. |
| NFR-07 | Ảnh riêng tư | Không có ảnh album qua URL public cố định; signed URL hết hạn; sai quyền không cấp URL; kiểm tra MIME/dung lượng. |
| NFR-08 | Quan sát | Mỗi request có `requestId`; sự kiện đổi trạng thái/tiền có audit; health live/ready phản ánh DB/Redis; log không chứa mật khẩu/token thô. |
| NFR-09 | Khả năng phục hồi | Job gửi thông báo retry có giới hạn; lỗi SMTP/AI không rollback booking/payment đã commit; có đường xử lý thủ công. |
| NFR-10 | Bảo trì | OpenAPI cập nhật cùng API; migration có kiểm tra; test tích hợp cho quyền, lịch trùng, state transition, callback và album. |
| NFR-11 | Sao lưu | Có lịch sao lưu PostgreSQL và metadata ảnh; kiểm tra khôi phục trên môi trường thử nghiệm ít nhất mỗi lần phát hành lớn; mục tiêu RPO ≤ 24 giờ, RTO ≤ 4 giờ cho môi trường triển khai của đồ án. |
| NFR-12 | Quyền riêng tư | Chỉ gửi dữ liệu cần thiết sang AI; ảnh tham khảo/album riêng tư cần thông báo mục đích xử lý, giới hạn thời gian lưu và cơ chế xóa theo chính sách studio; log không lưu ảnh hay token. |

## 8. Kiểm thử nghiệm thu theo luồng

| Kịch bản | Bước tối thiểu | Kết quả mong đợi |
|---|---|---|
| AT-01 | Khách xem gói nháp và gói trong danh mục ẩn | Cả hai không xuất hiện ở API public; admin vẫn thấy. |
| AT-02 | Admin mời NAG, dùng link, dùng lại link, gửi lại lời mời | Lần đầu kích hoạt; link cũ/dùng lại bị từ chối; link mới hợp lệ. |
| AT-03 | Hai khách cùng chốt một slot trên cùng tài nguyên sức chứa một | Một thành công, một nhận xung đột; không có hai đơn chiếm chỗ. |
| AT-04 | Khách tạo đơn, NAG chụp xong và mở QR, chưa chuyển tiền | Booking ở `SHOT`, Payment `PENDING`; không ghi doanh thu, không chuyển sang xử lý ảnh. |
| AT-05 | Callback hợp lệ gửi lặp, callback giả và callback sai số tiền | Chỉ giao dịch hợp lệ đầu tiên ghi tiền; các sự kiện khác bị từ chối/đánh dấu xử lý. |
| AT-06 | Admin phân công NAG bận/inactive | Server từ chối, đơn giữ trạng thái cũ. |
| AT-07 | NAG A truy cập album của đơn NAG B; khách A truy cập đơn khách B | API từ chối, không trả metadata hoặc signed URL. |
| AT-08 | Khách chọn quá số ảnh, đánh giá trước hoàn tất hoặc đánh giá lần hai | Tất cả bị từ chối; dữ liệu hợp lệ trước đó giữ nguyên. |
| AT-09 | AI lỗi hoặc đề xuất gói không có thật | UI có fallback, không tạo giá/booking giả. |
| AT-10 | Admin sửa giá sau khi có booking | Booking cũ giữ snapshot; booking mới dùng giá mới. |

## 9. Truy vết yêu cầu → use case → lớp/module → kiểm thử

| Nhóm yêu cầu | Use case | Lớp/module chính | Kiểm thử |
|---|---|---|---|
| FR-AUTH | UC-01 | User, AuthSession, AuthToken, AuthModule | AT-02; test RBAC/refresh/reset. |
| FR-CAT, FR-STUDIO, FR-PORT | UC-02 | StudioSettings, ServiceCategory, ServicePackage, ServiceAddon, Portfolio; Catalog/Studio | AT-01, AT-10; portfolio access. |
| FR-STAFF, FR-SCH | UC-03, UC-04, UC-06 | PhotographerProfile, WorkingSchedule, ScheduleException | AT-02, AT-03, AT-06. |
| FR-BOOK | UC-04, UC-06 | Booking, Assignment, StatusHistory; BookingModule | AT-03, AT-06, AT-10. |
| FR-PAY | UC-05 | Payment, PaymentTransaction; PaymentModule | AT-04, AT-05. |
| FR-ALBUM | UC-07 | Album, Photo, PhotoSelection, PhotoRevisionRequest | AT-07, AT-08. |
| FR-REVIEW | UC-08 | Review, SupportTicket | AT-08. |
| FR-AI | UC-09 | AiAnalysis, AiModule | AT-09. |
| FR-NOTIF, FR-AUDIT, FR-ADMIN | UC-10 | Notification, AuditLog, AnalyticsModule | Notification retry; audit/report tests. |

## 10. Tiêu chí bàn giao và quản lý thay đổi

Một chức năng chỉ được nghiệm thu khi có đủ giao diện, API, phân quyền, dữ liệu lưu bền vững, xử lý lỗi và các kiểm thử liên quan ở mục 8. Những thay đổi về quy tắc đặt lịch, tiền, quyền album hoặc chuyển trạng thái phải cập nhật đồng thời: yêu cầu FR/BR, bảng chuyển trạng thái, lược đồ lớp, OpenAPI và kiểm thử. Không dùng giao diện demo hoặc dữ liệu mẫu để kết luận một nghiệp vụ đã hoàn tất.

Ba sơ đồ chính trong tài liệu luôn biểu diễn **toàn bộ hệ thống**, không tách thành các sơ đồ theo thời điểm phát triển: [kiến trúc](diagrams/architecture-full.svg), [use case](diagrams/usecase-full.svg) và [lớp](diagrams/class-full.svg).
