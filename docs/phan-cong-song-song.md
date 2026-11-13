# Phân công song song: Scheduling và Portfolio

**Cơ sở:** [SRS Lumora](SRS-Lumora.md) · **Ngày:** 13/11/2026
**Mục tiêu:** Hai người có thể phát triển đồng thời trên mã nguồn hiện tại, mỗi người sở hữu một module và một nhóm route riêng.

## Nhiệm vụ 1 — Lịch làm việc nhiếp ảnh gia (`SchedulingModule`)

**Người phụ trách A.** Hoàn thành phần quản lý lịch của FR-SCH-01 và chuẩn bị nguồn dữ liệu cho FR-SCH-02.

| Hạng mục | Phạm vi bàn giao |
|---|---|
| Dữ liệu | `WorkingSchedule` (lịch tuần) và `ScheduleException` (ngày nghỉ/khoảng bận), liên kết `PhotographerProfile`; index theo NAG và thời gian. |
| Backend | Module riêng `backend/src/modules/scheduling/`; DTO/validation; API NAG xem/sửa **lịch của mình**, Admin xem/sửa lịch NAG; kiểm tra khoảng hợp lệ và trùng lặp. |
| Frontend | Trang riêng `/staff/schedule` và `/admin/schedule`; lịch tuần, ngoại lệ, trạng thái tải/rỗng/lỗi, thông báo lưu thành công/thất bại. |
| Quyền | `PHOTOGRAPHER` chỉ thao tác lịch của chính mình; `ADMIN` thao tác toàn studio; `CUSTOMER` không đọc lịch bận chi tiết của NAG. |
| Kết quả | Có thể lưu và đọc lịch thật từ API/DB, từ chối khoảng không hợp lệ/trùng và truy cập chéo. |

**Ranh giới:** Không tạo `Booking` hoặc giả lập đơn đặt lịch. Module này cung cấp dữ liệu lịch và một service tính khoảng làm việc có thể tái sử dụng; việc trừ các booking đã chiếm slot và chống hai khách đặt trùng sẽ được kết nối khi triển khai `BookingModule`.

**Kiểm thử nghiệm thu:** NAG A không sửa được lịch NAG B; ngoại lệ ngày nghỉ che đúng lịch tuần; khoảng `startAt >= endAt` và khoảng trùng bị từ chối; Admin xem được lịch theo NAG; dữ liệu còn nguyên sau tải lại trang.

## Nhiệm vụ 2 — Portfolio studio và nhiếp ảnh gia (`PortfolioModule`)

**Người phụ trách B.** Hoàn thành FR-PORT-01 và phần portfolio của C02/P02/A03.

| Hạng mục | Phạm vi bàn giao |
|---|---|
| Dữ liệu | `Portfolio` và `PortfolioPhoto`, liên kết NAG tùy chọn; trạng thái nháp/duyệt/ẩn, thứ tự ảnh và metadata object storage. |
| Backend | Module riêng `backend/src/modules/portfolio/`; Admin tạo/sửa/duyệt/ẩn portfolio studio và NAG; NAG chỉ quản lý portfolio cá nhân; public API chỉ trả nội dung đã duyệt. |
| Ảnh | Adapter object storage tương thích S3; upload theo quyền bằng signed URL; kiểm tra MIME/dung lượng, không tin URL do frontend tự gửi. |
| Frontend | Trang public `/portfolio`, trang riêng `/staff/portfolio` và `/admin/portfolio`; danh sách, form, upload, duyệt/ẩn và trạng thái tải/rỗng/lỗi. |
| Kết quả | Ảnh/metadata thật được lưu và hiển thị đúng quyền; nội dung chưa duyệt không lộ ở public. |

**Ranh giới:** Không dùng `Album`, `Photo` hoặc ảnh của booking cho portfolio. Portfolio là nội dung giới thiệu công khai; album khách hàng là tài nguyên riêng tư sẽ có module khác.

**Kiểm thử nghiệm thu:** Public không thấy portfolio nháp/ẩn; NAG A không sửa được portfolio NAG B; file sai loại/dung lượng bị từ chối; ảnh chỉ được gắn vào portfolio sau khi xác nhận object hợp lệ; Admin duyệt thì public mới thấy.

## Phối hợp để ít xung đột

| Tệp/vùng | Quy tắc phối hợp |
|---|---|
| `backend/prisma/schema.prisma` và migration | Mỗi người thêm model của mình trong branch riêng, migration đặt tên riêng. Khi hợp nhất, merge schema rồi kiểm tra thứ tự migration trên database sạch; không sửa model cũ nếu không cần. |
| `backend/src/app.module.ts` | Mỗi module chỉ thêm một import/registration; giải quyết xung đột tại bước tích hợp. |
| `frontend/components/admin-navigation.tsx` | Mỗi người xây route thật trước; thêm hai mục menu trong một thay đổi tích hợp cuối cùng, không tạo route placeholder. |
| Auth/RBAC, `StaffModule`, `CatalogModule` | Dùng guard và model hiện có qua API/service rõ ràng; không sửa luồng xác thực hoặc CRUD gói/NAG trong hai nhiệm vụ này. |
| API client/frontend | Mỗi người đặt client/types trong phạm vi module của mình, tránh cùng sửa một file API chung. |

**Thứ tự hợp nhất:** chạy migration của một branch trước, rebase branch còn lại, kiểm tra migration từ database sạch và từ database đã có dữ liệu, rồi build/lint/test API và kiểm thử quyền của cả hai module. Hai nhiệm vụ có thể code song song; chỉ bước hợp nhất schema, đăng ký module và navigation cần phối hợp.
