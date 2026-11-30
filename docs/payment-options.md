# Hai cách thanh toán khi đặt lịch

Quyết định nghiệp vụ ngày 01/12/2026, thay cho [thanh toán sau buổi chụp](payment-after-shoot.md) (28/11) và toàn bộ luồng đặt cọc cũ. Không còn đặt cọc ở bất kỳ đâu trong hệ thống.

| | Thanh toán ngay (`PAY_NOW`) | Thanh toán sau buổi chụp (`PAY_LATER`, mặc định) |
| --- | --- | --- |
| Khi đặt | Đơn ở `PENDING_PAYMENT`, giữ khung giờ **30 phút** (`ResourceHold` + `holdExpiresAt`) | Đơn `CONFIRMED` ngay, chiếm slot |
| Số tiền | Toàn bộ giá snapshot, Payment `PREPAY` | Toàn bộ giá snapshot, Payment `FINAL` |
| Cách trả | QR (SePay/VietQR, hoặc sandbox ở local) ngay sau khi đặt | Sau `SHOT`: admin/nhiếp ảnh gia mở QR, hoặc admin ghi nhận tiền mặt/chuyển khoản |
| Xác nhận | Webhook đúng mã, đúng số tiền → `CONFIRMED`, nhả hold | Webhook/ghi nhận → Payment `SUCCEEDED` |
| Không trả | Quá 30 phút → `EXPIRED`, Payment `EXPIRED`, nhả slot. Tiền đến sau đó là `LATE_PAID`, admin hoàn lại | Ảnh không được chuyển sang chọn ảnh/hậu kỳ cho tới khi trả đủ |
| Khách hủy | Hoàn theo **mốc hủy của studio** trên số đã trả (snapshot `cancellationTiersSnapshot`); khách nhập tài khoản nhận hoàn | Trước giờ chụp: không phí |
| Studio hủy | Hoàn 100% | Không phát sinh tiền |
| Đổi lịch | Chỉ sau khi đã thanh toán (`CONFIRMED`) | Như cũ |

## API

- `POST /api/v1/bookings` nhận thêm `paymentOption: "PAY_NOW" | "PAY_LATER"` (mặc định `PAY_LATER`).
- `POST /api/v1/bookings/:id/payments/prepay` (khách): tạo hoặc trả lại QR thanh toán toàn bộ cho đơn `PENDING_PAYMENT` còn hạn giữ lịch. Thay cho `payments/deposit`.
- Webhook SePay/sandbox, QR sau buổi chụp, hoàn tiền và đối soát giữ nguyên.
- Admin cấu hình chính sách thanh toán, chính sách hủy và các mốc hoàn tiền tại **Thông tin studio → Thanh toán & hủy lịch** (`PATCH /admin/studio` với `paymentPolicy`, `cancellationPolicy`, `cancellationTiers`).

## Dữ liệu

Migration `20261201090000_payment_options`:

- **Xóa mọi đơn kiểu đặt cọc** cùng thanh toán, hoàn tiền, giao dịch ngân hàng và hóa đơn liên quan (đơn từng ở `PENDING_DEPOSIT`/`DEPOSIT_PAID`, có tiền cọc hoặc khoản `DEPOSIT`).
- `ShootStatus`: `PENDING_DEPOSIT` → `PENDING_PAYMENT`; bỏ `DEPOSIT_PAID`.
- `PaymentKind`: `DEPOSIT` → `PREPAY`.
- Thêm `ShootBooking.paymentOption`; bỏ `depositSnapshotVnd`, `depositPercentSnapshot`, `depositPolicySnapshot`, `ServicePackage.depositPercent`; đổi `StudioSettings.depositPolicy` thành `paymentPolicy`.

Áp dụng:

```bash
pnpm --filter backend exec prisma migrate deploy
pnpm db:generate
```

Kiểm thử: `test/customer-bookings.e2e-spec.ts` (giữ lịch 30 phút, thanh toán, hết hạn, nhả slot), `test/sepay-cancellation.e2e-spec.ts` (QR SePay, hoàn theo mốc, studio hủy, tiền đến muộn), `src/modules/bookings/cancellation-policy.spec.ts`.
