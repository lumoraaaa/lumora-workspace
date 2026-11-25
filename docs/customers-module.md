# Quản lý khách hàng (admin)

## Trang

| Trang | Chức năng |
|---|---|
| `/admin/customers` (`/admin/customer` chuyển hướng về đây) | Chỉ số tổng quan, tìm theo tên/email/SĐT, lọc trạng thái, nhóm khách, nhãn; sắp xếp theo số đơn, lịch sắp tới, lần chụp gần nhất, thực thu, ngày đăng ký; xuất CSV |
| `/admin/customers/[id]` | Hồ sơ, nhãn, chỉ số mua hàng, lịch sử đặt chụp, thanh toán & hoàn tiền, ghi chú nội bộ, khóa/mở khóa tài khoản |

## API (`ADMIN`)

| API | Ghi chú |
|---|---|
| `GET /admin/customers?q&status&segment&tag&sort&order&page&perPage` | `segment`: `new` (đăng ký 30 ngày), `upcoming` (có lịch đã cọc/xác nhận sắp tới), `repeat` (≥ 2 đơn hoàn tất), `inactive` (không có lịch sắp tới và hơn 180 ngày chưa chụp). Trả `rows`, `total`, `summary`, `tags` |
| `GET /admin/customers/export` | CSV UTF-8 có BOM (mở được bằng Excel), cùng bộ lọc, tối đa 5.000 dòng; ô bắt đầu bằng `= + - @` được vô hiệu hóa công thức |
| `GET /admin/customers/:id` | Hồ sơ, chỉ số, tối đa 100 đơn, 50 thanh toán gần nhất, ghi chú |
| `PATCH /admin/customers/:id` | Họ tên, số điện thoại, nhãn (tối đa 10). Email là thông tin đăng nhập nên admin không sửa |
| `PATCH /admin/customers/:id/status` | Khóa cần lý do; bị từ chối (409) khi khách còn đơn đang xử lý. Khóa sẽ thu hồi mọi phiên đăng nhập; lý do được ghi vào ghi chú nội bộ |
| `POST/PATCH/DELETE /admin/customers/:id/notes[/:noteId]` | Ghi chú nội bộ, có ghim; khách không bao giờ thấy |

## Cách tính

- **Thực thu** = tổng `receivedVnd` của mọi thanh toán thuộc đơn của khách − tổng hoàn tiền `COMPLETED`, cùng cách tính với module thanh toán.
- **Giá trị đơn trung bình** tính trên đơn `COMPLETED`.
- **Tỉ lệ quay lại** = khách có ≥ 2 đơn hoàn tất / khách có ≥ 1 đơn hoàn tất.
- Danh sách tính chỉ số bằng một truy vấn SQL (CTE) nên sắp xếp và phân trang theo chỉ số vẫn đúng; mọi giá trị lọc đều là tham số ràng buộc.

## Dữ liệu demo

```bash
pnpm db:migrate             # gồm 20261125150000_admin_customers
pnpm db:seed:customers      # 5 khách demo có lịch sử đơn và thanh toán; chỉ chạy ở môi trường dev
```
