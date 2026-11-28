# Album riêng của khách hàng

Module P1 cho phép khách mở `/account/albums` để tìm và xem các bộ ảnh thuộc booking của mình. Album xuất hiện từ trạng thái `SHOT`; trước khi studio gửi preview, trang hiển thị trạng thái chờ. Đường `/account/albums/:id` dùng API workspace hiện có cho xem preview, chọn ảnh hậu kỳ, gửi ghi chú, yêu cầu chỉnh sửa và duyệt ảnh thành phẩm. Từ chi tiết đơn và các hành động trên tổng quan tài khoản đều có lối vào album.

## API và quyền

| Phương thức | Đường dẫn | Quy tắc |
| --- | --- | --- |
| `GET` | `/api/v1/me/albums?page=1&perPage=12&q=` | Chỉ role `CUSTOMER`; lọc theo `customerId`, tìm mã đơn/tên gói, phân trang phía server. Chỉ trả ảnh bìa đã đến giai đoạn khách được xem. |
| `GET` | `/api/v1/shoots/:id` | Tổng quan, hạn mức chọn, trạng thái và quyền trên album; kiểm tra sở hữu booking. |
| `GET` | `/api/v1/shoots/:id/photos` | Chỉ ảnh preview đã công bố và ảnh thành phẩm đã bàn giao; URL xem ký ngắn hạn. |
| `PUT` | `/api/v1/shoots/:id/selection` | Chọn preview trong hạn mức ảnh hậu kỳ snapshot của gói; lưu ghi chú. |
| `POST` | `/api/v1/shoots/:id/photos/:photoId/revision` | Yêu cầu sửa ảnh thành phẩm sau bàn giao. |
| `POST` | `/api/v1/shoots/:id/approve` | Duyệt khi đã bàn giao và không còn yêu cầu sửa mở. |
| `GET` | `/api/v1/shoots/:id/photos/:photoId/download` | Chỉ khách sở hữu đơn; chỉ ảnh `FINAL` đang hiển thị sau bàn giao. Trả URL S3 có chữ ký, hết hạn sau 15 phút và header tải tệp. |

Album dùng bảng `ShootBooking` và `ShootPhoto` hiện có; không thêm schema hay dữ liệu mẫu. Ảnh mới tải trong vòng chỉnh sửa vẫn bị ẩn cho đến khi bàn giao lại. Link tải không chứa object key công khai; server kiểm tra quyền và trạng thái trước khi ký URL.

## Kiểm tra

`backend/test/workspace.e2e-spec.ts` kiểm tra danh sách theo chủ sở hữu, trạng thái ảnh bìa, lựa chọn ảnh, ảnh chưa bàn giao không thể tải, ảnh bàn giao tải được với header attachment và ảnh mới trong vòng sửa vẫn bị ẩn.
