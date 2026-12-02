# Rà soát bảo mật trước khi công khai GitHub (02/12/2026)

Phạm vi: ba repository local `lumora-workspace`, `lumora-be`, `lumora-fe`; file đang được Git theo dõi, lịch sử commit hiện có, `.gitignore`, README và sáu ảnh chụp dự kiến dùng cho Organization Profile. Không kiểm tra nội dung GitHub Secrets, Dokploy hoặc dữ liệu production.

## Kết quả

| Hạng mục | Kết quả |
| --- | --- |
| File môi trường trong Git | Không thấy `.env`/`.env.local` được track hoặc xuất hiện trong lịch sử đã quét; cả hai submodule có quy tắc ignore |
| Token định dạng OpenAI/Anthropic, AWS, GitHub, private key | Không thấy token production khớp mẫu trong patch history đã quét. Hai chuỗi dạng OpenAI nằm trong unit test backend, đều là khóa giả có chữ `test` |
| Mật khẩu demo | README workspace từng công khai mật khẩu demo tại commit `3d04081`; README hiện tại đã bỏ giá trị. `backend/prisma/seed-demo.ts` vẫn có mật khẩu mặc định cho seed local; chế độ seed remote yêu cầu mật khẩu riêng tối thiểu 12 ký tự |
| Ảnh profile dự kiến | Sáu ảnh WebP lấy từ screenshot local, không thấy email/số điện thoại qua OCR và kiểm tra trực quan; chỉ chọn trang công khai và Website Builder |
| Ảnh chụp đầy đủ | Thư mục ảnh gốc đã được thêm vào `.gitignore`; chưa được chuẩn bị để công khai vì có thể chứa dữ liệu demo định danh |

Quét lịch sử dùng mẫu định dạng phổ biến trên các dòng được thêm trong patch. Đây không phải bằng chứng tuyệt đối rằng lịch sử không chứa bí mật ở định dạng khác hoặc trong file nhị phân. Trước release cần bật/kiểm tra GitHub Secret Scanning, rà soát Dokploy/GitHub Secrets và xác nhận các credentials production đã được cấp riêng.

## Việc cần làm trước release

1. Xác nhận tài khoản demo trên website triển khai không sử dụng mật khẩu mặc định đã từng công khai; đổi mật khẩu hoặc vô hiệu hóa nếu có.
2. Không công khai thông tin đăng nhập Admin production trong README, screenshot hoặc release notes.
3. Duyệt quyền sử dụng ảnh nguồn hiển thị trong screenshot và xác nhận không có thông tin khách thật.
4. Nếu phát hiện credential production từng được commit: thu hồi và cấp lại khóa trước; việc sửa lịch sử Git chỉ thực hiện sau khi đánh giá tác động và được chủ dự án duyệt. Không force push trong đợt chuẩn hóa này.
