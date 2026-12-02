# Tài liệu kỹ thuật Lumora

Đây là chỉ mục tài liệu của [lumora-workspace](../README.md). Các hướng dẫn dưới đây mô tả mã nguồn hiện tại; khi tài liệu kế hoạch và code khác nhau, kiểm tra implementation trong `backend/src` và `frontend/` trước khi trình bày đồ án.

Phiên bản bảo vệ đồ án: [Release notes `v1.0.0`](releases/v1.0.0.md).

| Nhóm | Tài liệu |
| --- | --- |
| Yêu cầu & kiến trúc hệ thống | [SRS](SRS-Lumora.md) · [Báo cáo thiết kế](bao-cao-thiet-ke-he-thong.md) · [Sơ đồ tổng thể và nguồn chỉnh sửa](diagrams/README.md) |
| Database design | [Prisma schema](https://github.com/lumoraaaa/lumora-be/blob/main/prisma/schema.prisma) · [Migrations](https://github.com/lumoraaaa/lumora-be/tree/main/prisma/migrations) · [Quy trình đặt lịch](booking-module.md) |
| UML diagrams | [Kiến trúc](diagrams/architecture-full.svg) · [Use case](diagrams/usecase-full.svg) · [Lớp](diagrams/class-full.svg) · [Trạng thái booking](diagrams/state-booking.svg) |
| Business workflows | [Đặt lịch](booking-module.md) · [Lịch trống](availability-module.md) · [Thanh toán](payment-options.md) · [Album khách hàng](customer-albums.md) · [Đánh giá và hỗ trợ](reviews-support.md) |
| API documentation | [Swagger khi chạy local](http://localhost:3101/api/docs) · API theo module trong [booking](booking-module.md), [portfolio](portfolio-module.md), [website builder](website-builder.md), [AI](ai-assistant-module.md) |
| AI & RAG architecture | [Trợ lý AI](ai-assistant-module.md) · [Kho tri thức và RAG](ai-knowledge-base.md) · [Kiểm soát phạm vi](ai-scope-strictness.md) |
| Testing | [Test backend](https://github.com/lumoraaaa/lumora-be/tree/main/test) · [Kịch bản nghiệm thu trong SRS](SRS-Lumora.md) · [CI workflow](../.github/workflows/ci.yml) · [Rà soát bảo mật](security-review-2026-12-02.md) |
| Deployment | [Dokploy](deploy-dokploy.md) · [Môi trường](configuration.md) · [Website Builder migration](website-builder.md) |
| User guide | [Tài khoản khách hàng](customer-account.md) · [Nhiếp ảnh gia](photographer-workspace.md) · [Thành viên và phân quyền](members-module.md) · [Website Builder](website-builder.md) |

Các tài liệu tên `*-plan.md` và `AI_ASSISTANT_PLAN.md` ghi lại kế hoạch/phạm vi, không phải bằng chứng rằng mọi ý tưởng đã được triển khai. Báo cáo Word trong `report/` là bản phục vụ đồ án; thông tin nhóm, giảng viên và một số ảnh trong báo cáo còn cần xác nhận.
