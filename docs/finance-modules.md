# Doanh thu và hóa đơn nội bộ

## Phạm vi

- Admin xem `/admin/revenue` và `/admin/invoices`; NAG và khách không có quyền truy cập API tài chính.
- Doanh thu là **dòng tiền thuần thực nhận theo ngày phát sinh**: khoản Payment đã xác nhận trừ Refund đã hoàn tất. Khoản đang chờ, cần đối soát, tiền đến muộn và yêu cầu hoàn đang chờ không được cộng/trừ. Tiền cọc của đơn cũ được tách riêng; hệ thống hiện không tạo cọc mới.
- Hóa đơn ở đây là **chứng từ thanh toán nội bộ** để studio tra cứu/in/lưu PDF từ trình duyệt. Nó không phải hóa đơn điện tử hay chứng từ thuế. Không có API gửi đến cơ quan thuế.

## API

| Method | Path | Mục đích |
| --- | --- | --- |
| GET | `/api/v1/admin/revenue` | KPI, xu hướng ngày, doanh thu theo danh mục và sổ bút toán phân trang; `period=7d\|30d\|90d`, `q`, `status=DEPOSIT\|FINAL\|REFUND`, `sort`, `order`, `page`, `perPage` |
| GET | `/api/v1/admin/invoices` | Danh sách tìm kiếm, lọc, sắp xếp, phân trang |
| GET | `/api/v1/admin/invoices/eligible` | Booking chưa có hóa đơn, không hủy/hết hạn và đã nhận đủ tiền |
| POST | `/api/v1/admin/invoices/bookings/:bookingId` | Lập chứng từ một lần cho booking đủ điều kiện; gọi lặp trả lại chứng từ cũ |
| GET | `/api/v1/admin/invoices/:id` | Snapshot chứng từ và số tiền ròng hiện tại |
| PATCH | `/api/v1/admin/invoices/:id/void` | Đánh dấu hủy với lý do; không đụng Payment/Refund |

Chứng từ lưu số thứ tự duy nhất, thông tin khách, studio, dòng dịch vụ và giá snapshot tại thời điểm lập. Không sửa bản ghi đã lập. Sau khi hoàn tiền, trang chi tiết cảnh báo số tiền hiện tại khác với lúc lập. Không thể lập lại hóa đơn đã hủy cho cùng một booking; xử lý điều chỉnh chứng từ cần thiết kế riêng trước khi áp dụng trong môi trường có yêu cầu kế toán chính thức.

Migration: `20261129150000_admin_invoices`. Các endpoint đều yêu cầu phiên `ADMIN` theo guard hiện có.
