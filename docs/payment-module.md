# PaymentModule — thanh toán, hoàn tiền và đối soát

Module triển khai FR-PAY-01–03 trong SRS v3.1. Có hai nhà cung cấp, chọn bằng `PAYMENT_PROVIDER`:

- `sepay` — **thanh toán thật**: khách chuyển khoản VietQR vào tài khoản ngân hàng của studio đã liên kết [SePay](https://sepay.vn); SePay gửi webhook khi có biến động số dư và hệ thống tự ghi nhận cọc (chốt OI-06). Production bắt buộc dùng `sepay`.
- `sandbox` — QR mở trang thanh toán thử, không chuyển tiền. Chỉ chạy ở development/test; production từ chối mọi endpoint sandbox.

## Luồng đặt cọc

1. Khách tạo đơn. Backend lưu `depositSnapshotVnd`, tổng tiền, chính sách hủy và thời hạn giữ chỗ 15 phút.
2. `POST /api/v1/bookings/:bookingId/payments/deposit` tạo hoặc trả lại Payment `PENDING`. Số tiền luôn lấy từ snapshot của đơn.
   - Với SePay, Payment có `providerReference` dạng `LMR` + 10 ký tự chữ/số in hoa (khó đoán, duy nhất). API trả `transfer`: ngân hàng, số tài khoản, tên chủ tài khoản, số tiền, nội dung chuyển khoản và `qrImageUrl` (`https://qr.sepay.vn/img?acc=…&bank=…&amount=…&des=…`). Trang chi tiết đơn hiển thị QR, nút sao chép và tự kiểm tra trạng thái mỗi 5 giây.
   - Với sandbox, API trả `checkoutUrl` và `qrDataUrl` như trước.
3. Tạo Payment hoặc mở QR **không** đổi trạng thái đơn (AT-04).
4. Webhook hợp lệ có đúng mã và đúng số tiền chuyển Payment sang `SUCCEEDED`, đơn sang `DEPOSIT_PAID`, nhả hold và ghi lịch sử. Admin vẫn xác nhận đơn như cũ.
5. `GET /api/v1/bookings/:bookingId/payments` chỉ trả khoản của đơn thuộc khách đăng nhập, kèm hướng dẫn chuyển khoản cho khoản đang chờ, các khoản hoàn và số còn lại (bằng 0 khi đơn đã hủy/hết hạn).

## Webhook SePay

`POST /api/v1/payment-webhooks/sepay` (public, không cần cookie). Xác thực theo cấu hình trên my.sepay.vn:

- `SEPAY_WEBHOOK_AUTH=hmac` (khuyên dùng): kiểm tra `X-SePay-Signature: sha256=<hex>` = HMAC-SHA256(`SEPAY_WEBHOOK_SECRET`, `${X-SePay-Timestamp}.${raw body}`) và timestamp lệch không quá 5 phút. API bật `rawBody` để ký trên đúng byte SePay gửi.
- `SEPAY_WEBHOOK_AUTH=apikey`: kiểm tra `Authorization: Apikey <SEPAY_API_KEY>`.

Sai xác thực → 401, SePay sẽ gửi lại. Hợp lệ → HTTP 200 `{"success": true, …}` theo yêu cầu của SePay.

Mỗi giao dịch được lưu đúng một lần trong `BankTransaction` (khóa duy nhất `provider + providerTxnId` = `id` của SePay), kèm payload gốc và kết quả:

| Kết quả           | Khi nào                                                                                                                |
| ----------------- | ---------------------------------------------------------------------------------------------------------------------- |
| `MATCHED_PAYMENT` | Tiền vào có mã `LMR…` của một khoản cọc đang chờ, đúng số tiền, đơn còn giữ chỗ.                                       |
| `MATCHED_REFUND`  | Tiền ra có mã `LMHT…` của một khoản hoàn đang chờ, đúng số tiền.                                                       |
| `NEEDS_REVIEW`    | Sai số tiền, chuyển hai lần, tiền đến sau khi đơn hết hạn/hủy (`LATE_PAID`), hoặc chuyển trùng một khoản hoàn đã xong. |
| `UNMATCHED`       | Có/không có mã nhưng không thuộc khoản nào.                                                                            |
| `IGNORED`         | Giao dịch của tài khoản khác `SEPAY_ACCOUNT_NUMBER`, hoặc tiền ra không mang mã hoàn.                                  |

Mã được tìm trong trường `code` rồi trong `content` (không phân biệt hoa thường, bỏ qua ký tự phân cách mà ngân hàng chèn thêm). Ghi Payment, PaymentTransaction và BankTransaction nằm trong cùng transaction có khóa hàng ShootBooking → Payment; gửi lặp hoặc gửi đồng thời chỉ ghi tiền một lần (AT-05). Tiền đến muộn **không chiếm lại slot**.

## Hoàn tiền qua SePay

SePay (gói ngân hàng) chỉ **báo** biến động số dư, không có API chi tiền, nên tiền được chuyển bằng app ngân hàng của studio nhưng đối soát vẫn tự động:

1. `/admin/payments` có hàng đợi **Hoàn tiền chờ chuyển**. Chi tiết khoản thanh toán hiển thị VietQR tới tài khoản của khách với đúng số tiền và nội dung `LMHT…`.
2. Kế toán quét QR bằng app của **tài khoản đã liên kết SePay**. SePay gửi webhook tiền ra → khoản hoàn `COMPLETED` (phương thức `SEPAY`, chứng từ = id giao dịch SePay/mã tham chiếu ngân hàng). Payment thành `REFUNDED` nếu đã hoàn hết, ngược lại về `SUCCEEDED` (phần phí được giữ lại).
3. Nếu chuyển từ tài khoản khác hoặc trả tiền mặt: nút **Xác nhận đã chuyển thủ công** (`POST /api/v1/admin/payments/refunds/:refundId/complete`, cần mã chứng từ).

## Admin khác

- `/admin/payments`: DataTable server-side tìm theo mã đơn/khách, lọc trạng thái, sắp xếp, phân trang; kèm hai hàng đợi đối soát ở trên.
- `/admin/payments/:id`: sự kiện thanh toán, giao dịch ngân hàng SePay, khoản hoàn và công nợ.
- `POST /api/v1/admin/payments/bookings/:bookingId/final`: ghi nhận khoản cuối bằng tiền mặt/chuyển khoản, không vượt công nợ, cần mã chứng từ.

## Cấu hình SePay

1. Đăng ký my.sepay.vn, liên kết tài khoản ngân hàng nhận cọc (dùng my.dev.sepay.vn hoặc chế độ Test để giả lập giao dịch khi phát triển).
2. **Cấu trúc mã thanh toán**: tiền tố `LMR`, hậu tố 10 ký tự chữ và số. Không bật "chỉ gửi khi có mã thanh toán" nếu muốn xác nhận hoàn tiền tự động (tiền ra mang tiền tố `LMHT`) — hoặc khai báo thêm tiền tố `LMHT`.
3. **Webhook**: URL `https://<api-domain>/api/v1/payment-webhooks/sepay`, loại giao dịch "Tất cả" (cần cả tiền vào và tiền ra), body JSON, xác thực HMAC-SHA256 (hoặc API Key), bật gửi lại khi lỗi.
4. Biến môi trường trong `backend/.env`:

```env
PAYMENT_PROVIDER=sepay
SEPAY_BANK_CODE=MBBank            # short_name trong https://qr.sepay.vn/banks.json
SEPAY_ACCOUNT_NUMBER=0123456789
SEPAY_ACCOUNT_NAME=LUMORA STUDIO
SEPAY_WEBHOOK_AUTH=hmac           # hoặc apikey
SEPAY_WEBHOOK_SECRET=<secret key của webhook>
# SEPAY_API_KEY=<api key> khi dùng apikey
# SEPAY_PAYMENT_CODE_PREFIX=LMR, SEPAY_REFUND_CODE_PREFIX=LMHT (mặc định)
```

Backend dừng khởi động nếu `PAYMENT_PROVIDER=sepay` mà thiếu cấu hình, nếu production không dùng SePay, hoặc nếu hai tiền tố chồng nhau. Môi trường local chỉ nhận webhook khi API được public (ví dụ qua tunnel); có thể tự gửi webhook ký HMAC giống `test/sepay-cancellation.e2e-spec.ts` để thử.

Sau khi pull code chạy `pnpm db:migrate`. Migration `20261123120000_sepay_and_cancellation_refunds` thêm `PaymentMethod.SEPAY`, `Payment.providerReference`, trạng thái/mã/tài khoản nhận cho `Refund`, các cột hủy trên `ShootBooking`, `StudioSettings.cancellationTiers` và bảng `BankTransaction`. Khoản hoàn cũ được giữ là `COMPLETED`.

## Kiểm thử

- E2E `test/customer-bookings.e2e-spec.ts` vẫn bao phủ sandbox: IDOR, callback sai chữ ký/số tiền/gửi lặp, khoản cuối không vượt công nợ, tiền đến muộn và hoàn tiền không vượt số thực nhận.

## Giới hạn còn lại

- Chuyển tiền hoàn vẫn do người bấm trên app ngân hàng (SePay không chi tiền thay studio); hệ thống tự đối soát khi tiền ra có mã `LMHT…`.
- Thanh toán thẻ/ví qua Cổng thanh toán SePay (pgapi) chưa tích hợp; luồng hiện tại là chuyển khoản VietQR.
- Chưa có job đối soát định kỳ qua API giao dịch SePay để bắt webhook bị mất; admin xem hàng đợi và lịch sử giao dịch trên my.sepay.vn.
