# PaymentModule — thanh toán, hoàn tiền và đối soát

> **Cập nhật 01/12/2026:** luồng đặt cọc đã bị gỡ khỏi hệ thống cùng dữ liệu đơn cũ. Xem [hai cách thanh toán](payment-options.md); các mục về cọc bên dưới chỉ còn giá trị tham khảo.

> Quy trình đơn mới đã đổi: [thanh toán toàn bộ qua QR sau buổi chụp](payment-after-shoot.md). Mục “Luồng đặt cọc” và chính sách hoàn cọc bên dưới chỉ còn dành cho đơn cũ.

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

- `PAYMENT_SEPAY_WEBHOOK_AUTH=hmac` (khuyên dùng): kiểm tra `X-SePay-Signature: sha256=<hex>` = HMAC-SHA256(`PAYMENT_SEPAY_WEBHOOK_SECRET`, `${X-SePay-Timestamp}.${raw body}`) và timestamp lệch không quá 5 phút. API bật `rawBody` để ký trên đúng byte SePay gửi.
- `PAYMENT_SEPAY_WEBHOOK_AUTH=apikey`: kiểm tra `Authorization: Apikey <PAYMENT_SEPAY_API_KEY>`.

Sai xác thực → 401, SePay sẽ gửi lại. Hợp lệ → HTTP 200 `{"success": true, …}` theo yêu cầu của SePay.

Mỗi giao dịch được lưu đúng một lần trong `BankTransaction` (khóa duy nhất `provider + providerTxnId` = `id` của SePay), kèm payload gốc và kết quả:

| Kết quả           | Khi nào                                                                                                                |
| ----------------- | ---------------------------------------------------------------------------------------------------------------------- |
| `MATCHED_PAYMENT` | Tiền vào có mã `LMR…` của một khoản cọc đang chờ, đúng số tiền, đơn còn giữ chỗ.                                       |
| `MATCHED_REFUND`  | Tiền ra có mã `LMHT…` của một khoản hoàn đang chờ, đúng số tiền.                                                       |
| `NEEDS_REVIEW`    | Sai số tiền, chuyển hai lần, tiền đến sau khi đơn hết hạn/hủy (`LATE_PAID`), hoặc chuyển trùng một khoản hoàn đã xong. |
| `UNMATCHED`       | Có/không có mã nhưng không thuộc khoản nào.                                                                            |
| `IGNORED`         | Giao dịch của tài khoản khác `PAYMENT_SEPAY_ACCOUNT_NUMBER`, hoặc tiền ra không mang mã hoàn.                                  |

Mã được tìm trong trường `code` rồi trong `content` (không phân biệt hoa thường, bỏ qua ký tự phân cách mà ngân hàng chèn thêm). Ghi Payment, PaymentTransaction và BankTransaction nằm trong cùng transaction có khóa hàng ShootBooking → Payment; gửi lặp hoặc gửi đồng thời chỉ ghi tiền một lần (AT-05). Tiền đến muộn **không chiếm lại slot**.

## Hủy đơn và hoàn tiền tự động (chốt OI-01)

### Chính sách

Admin cấu hình các mốc tại `/admin/settings` (`StudioSettings.cancellationTiers`): hủy trước ít nhất N giờ thì hoàn X% tiền cọc. Mặc định:

| Thời điểm khách hủy | Hoàn tiền cọc | Phí hủy  |
| ------------------- | ------------- | -------- |
| Trước ≥ 72 giờ      | 100%          | 0%       |
| Trước 24–72 giờ     | 50%           | 50% cọc  |
| Trong vòng 24 giờ   | 0%            | 100% cọc |

Quy tắc: mốc không trùng nhau, mốc gần giờ chụp không được hoàn cao hơn mốc xa hơn, 1–6 mốc. Mỗi đơn lưu `cancellationTiersSnapshot` khi đặt; đổi chính sách không ảnh hưởng đơn cũ.

Công thức (`bookings/cancellation-policy.ts`, có unit test):

- `paid` = tiền đã nhận của đơn chưa hoàn/chưa yêu cầu hoàn (Payment `SUCCEEDED`, `REFUND_PENDING`, `REFUNDED`).
- `fee` = round(min(cọc, paid) × (100 − X) / 100). **Phí chỉ lấy từ phần cọc**; khoản khách trả thêm luôn được hoàn đủ.
- `refund` = paid − fee. **Studio hủy** thì X = 100%.

### API

| Method | Đường dẫn                                                                  | Vai trò                                                                                                                            |
| ------ | -------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| `GET`  | `/api/v1/bookings/:id/cancellation-quote`                                  | Khách xem trước phí/hoàn, mốc áp dụng, có cần tài khoản nhận hay không.                                                            |
| `POST` | `/api/v1/bookings/:id/cancel`                                              | Khách hủy: `reason`, `refundAccount { bankCode, accountNumber, accountName }` (bắt buộc khi có tiền hoàn).                         |
| `PUT`  | `/api/v1/bookings/:id/refund-account`                                      | Khách bổ sung/đổi tài khoản cho khoản hoàn đang chờ.                                                                               |
| `GET`  | `/api/v1/admin/bookings/:id/cancellation-quote?initiator=STUDIO\|CUSTOMER` | Admin xem trước.                                                                                                                   |
| `POST` | `/api/v1/admin/bookings/:id/cancel`                                        | Admin hủy: `reason`, `initiator`, `refundAccount?`. `PATCH …/status` với `CANCELLED` cũng đi qua luồng này với `initiator=STUDIO`. |
| `GET`  | `/api/v1/payments/banks`                                                   | Danh sách ngân hàng hợp lệ cho VietQR.                                                                                             |

Khách tự hủy được khi đơn ở `PENDING_DEPOSIT`, `DEPOSIT_PAID`, `CONFIRMED` (kể cả khi đang chờ đổi lịch từ các trạng thái này) và buổi chụp chưa bắt đầu. Admin hủy được mọi trạng thái trừ `CANCELLED`, `COMPLETED`, `EXPIRED`.

Khi hủy, trong một transaction: đơn chuyển `CANCELLED` kèm `cancelledAt`, `cancelledBy`, `cancellationReason`, `cancellationRefundPercent`, `cancellationFeeVnd`, `cancellationRefundVnd`; yêu cầu đổi lịch đang chờ bị hủy; Payment chờ hết hạn; hold được nhả; lịch sử ghi rõ số đã nhận, phí và số hoàn. Nếu có tiền hoàn, hệ thống tạo `Refund` trạng thái `PENDING` với mã `LMHT…` (hoàn các khoản FINAL trước, phần cọc sau) và Payment chuyển `REFUND_PENDING`. Tên chủ tài khoản được chuẩn hóa không dấu, in hoa.

### Chuyển tiền hoàn

SePay (gói ngân hàng) chỉ **báo** biến động số dư, không có API chi tiền, nên tiền được chuyển bằng app ngân hàng của studio nhưng đối soát vẫn tự động:

1. `/admin/payments` có hàng đợi **Hoàn tiền chờ chuyển**. Chi tiết khoản thanh toán hiển thị VietQR tới tài khoản của khách với đúng số tiền và nội dung `LMHT…`.
2. Kế toán quét QR bằng app của **tài khoản đã liên kết SePay**. SePay gửi webhook tiền ra → khoản hoàn `COMPLETED` (phương thức `SEPAY`, chứng từ = id giao dịch SePay/mã tham chiếu ngân hàng). Payment thành `REFUNDED` nếu đã hoàn hết, ngược lại về `SUCCEEDED` (phần phí được giữ lại).
3. Nếu chuyển từ tài khoản khác hoặc trả tiền mặt: nút **Xác nhận đã chuyển thủ công** (`POST /api/v1/admin/payments/refunds/:refundId/complete`, cần mã chứng từ).

Tiền đến muộn hoặc cần đối soát: admin dùng **Tạo yêu cầu hoàn tiền** (`POST /api/v1/admin/payments/:id/refund-requests`) để sinh mã/QR như trên, hoặc **Ghi nhận đã hoàn** (`POST /api/v1/admin/payments/:id/refunds`) nếu đã chuyển xong. Tổng hoàn (kể cả đang chờ) không vượt số thực nhận. Hàng đợi **Giao dịch ngân hàng cần xem** liệt kê `NEEDS_REVIEW`/`UNMATCHED` (`GET /api/v1/admin/payments/bank-transactions`).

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
PAYMENT_SEPAY_BANK_CODE=MBBank            # short_name trong https://qr.sepay.vn/banks.json
PAYMENT_SEPAY_ACCOUNT_NUMBER=0123456789
PAYMENT_SEPAY_ACCOUNT_NAME=LUMORA STUDIO
PAYMENT_SEPAY_WEBHOOK_AUTH=hmac           # hoặc apikey
PAYMENT_SEPAY_WEBHOOK_SECRET=<secret key của webhook>
# PAYMENT_SEPAY_API_KEY=<api key> khi dùng apikey
# PAYMENT_SEPAY_PAYMENT_CODE_PREFIX=LMR, PAYMENT_SEPAY_REFUND_CODE_PREFIX=LMHT (mặc định)
```

Backend dừng khởi động nếu `PAYMENT_PROVIDER=sepay` mà thiếu cấu hình, nếu production không dùng SePay, hoặc nếu hai tiền tố chồng nhau. Môi trường local chỉ nhận webhook khi API được public (ví dụ qua tunnel); có thể tự gửi webhook ký HMAC giống `test/sepay-cancellation.e2e-spec.ts` để thử.

Sau khi pull code chạy `pnpm db:migrate`. Migration `20261123120000_sepay_and_cancellation_refunds` thêm `PaymentMethod.SEPAY`, `Payment.providerReference`, trạng thái/mã/tài khoản nhận cho `Refund`, các cột hủy trên `ShootBooking`, `StudioSettings.cancellationTiers` và bảng `BankTransaction`. Khoản hoàn cũ được giữ là `COMPLETED`.

## Kiểm thử

- Unit: `bookings/cancellation-policy.spec.ts` — chọn mốc, phí chỉ tính trên cọc, studio hủy, kiểm tra mốc.
- E2E `test/sepay-cancellation.e2e-spec.ts`: QR/hướng dẫn chuyển khoản, chữ ký sai/hết hạn, webhook gửi lặp, chuyển hai lần, giao dịch không khớp/tài khoản khác, hủy 100% với tài khoản nhận, đổi tài khoản, hoàn sai số tiền rồi đúng số tiền, phí 60% cọc kèm khoản FINAL hoàn đủ, studio hủy hoàn 100%, tiền đến sau khi hủy (`LATE_PAID`) → yêu cầu hoàn → SePay xác nhận, xác thực API Key, kiểm tra mốc chính sách.
- E2E `test/customer-bookings.e2e-spec.ts` vẫn bao phủ sandbox: IDOR, callback sai chữ ký/số tiền/gửi lặp, khoản cuối không vượt công nợ, tiền đến muộn và hoàn tiền không vượt số thực nhận.

## Giới hạn còn lại

- Chuyển tiền hoàn vẫn do người bấm trên app ngân hàng (SePay không chi tiền thay studio); hệ thống tự đối soát khi tiền ra có mã `LMHT…`.
- Thanh toán thẻ/ví qua Cổng thanh toán SePay (pgapi) chưa tích hợp; luồng hiện tại là chuyển khoản VietQR.
- Chưa có job đối soát định kỳ qua API giao dịch SePay để bắt webhook bị mất; admin xem hàng đợi và lịch sử giao dịch trên my.sepay.vn.
