# Bộ ảnh demo Lumora

Công cụ này thu thập ảnh có giấy phép tái sử dụng từ Openverse, những trang album đã được cấp phép rõ ràng và danh sách ảnh Pexels đã duyệt thủ công. Ảnh tải về chỉ dùng cho môi trường local/demo. Không vượt `robots.txt`, không xóa watermark, không thu thập từ trang cần đăng nhập.

## Cài đặt và chạy

```bash
python3 -m venv tools/fetch_images/.venv
tools/fetch_images/.venv/bin/pip install -r tools/fetch_images/requirements.txt
tools/fetch_images/.venv/bin/python tools/fetch_images/fetch.py --discover
tools/fetch_images/.venv/bin/python tools/fetch_images/fetch.py --category wedding --limit 30
tools/fetch_images/.venv/bin/python tools/fetch_images/fetch.py --all
tools/fetch_images/.venv/bin/python tools/fetch_images/fetch.py --selected # tải đúng 79 ảnh đã duyệt
tools/fetch_images/.venv/bin/python tools/fetch_images/verify.py
tools/fetch_images/.venv/bin/python tools/fetch_images/preview.py
```

Mở `tools/fetch_images/data/preview.html` để lọc theo album, xem ảnh lớn, xem nguồn/điểm chất lượng và xuất `exclusions.json` cùng `replenish.json` (số ảnh cần tìm bù theo danh mục). Đặt file loại vào `tools/fetch_images/data/exclusions.json` trước khi tải tiếp; lệnh fetch sẽ bỏ ảnh đã loại khỏi manifest. `selection.json` là danh sách ảnh đã duyệt thủ công để đưa vào demo, không phải toàn bộ ảnh đã tải. Nhóm `pexels-vietnam-package-covers` gồm ảnh từ các nhiếp ảnh gia/studio tại Việt Nam, được chọn riêng cho những gói còn thiếu cover.

`fetch.py` hỗ trợ `--source ID`, `--category NAME`, `--limit N`, `--workers 1..4`, `--dry-run`, `--refresh`. Dữ liệu tải dở được tiếp tục qua cache và manifest. Trên máy mới, dùng `--selected` trước seed: `curated-manifest.json` giữ URL và SHA-256 của chính xác 79 ảnh đã duyệt, nên kết quả không phụ thuộc thứ hạng tìm kiếm hiện tại. Nếu nguồn gốc thay đổi nội dung, công cụ sẽ báo lỗi hash thay vì âm thầm dùng ảnh khác. Cấu hình nguồn ở `sources.json`; với nguồn HTML, chỉ thêm trang khi có URL chứng minh quyền sử dụng. Tất cả nguồn vẫn phải cho phép crawler theo `robots.txt`.

## Tích hợp local

Backend phải có `NODE_ENV=development` hoặc `test`, `DATABASE_URL` trỏ đến database `lumora` trên máy local, và `STORAGE_S3_*` trỏ tới S3 local hoặc Cloudflare R2 có quyền với bucket đã cấu hình. Script chỉ tạo object dưới `portfolio/demo-imagery/` và `shoots/demo-imagery/`, không xóa object, không ghi đè album đã có và không sửa cover gói đã được Admin đặt. Ba booking trong `selection.json` chỉ nhận ảnh nếu là booking demo đã hoàn tất và chưa có ảnh.

```bash
cd backend
pnpm exec tsx prisma/seed-imagery.ts                    # dry-run
pnpm seed:imagery                                       # upload + seed
pnpm seed:imagery:verify                                # DB + HEAD từng ảnh
```

Nếu R2 chưa cấp quyền, có thể chạy `pnpm exec tsx prisma/seed-imagery.ts --apply --public-only` để tạo các ảnh tĩnh, credits và thay ảnh mặc định của trang chủ/gói cưới. Chạy `pnpm seed:imagery` sau khi R2 hoạt động để thêm portfolio. Lệnh `--public-only` không tạo portfolio với URL ảnh hỏng.

Ảnh đã tải và xử lý nằm trong `data/` (bị gitignore). `selection.json` và `frontend/lib/curated-photo-credits.json` giữ thông tin nguồn của ảnh được dùng. Ảnh cover nhỏ nằm trong `frontend/public/demo/curated/`; ảnh portfolio và album khách demo được tải lên R2. Với bộ ảnh CC BY-SA, bản WebP được dùng cùng giấy phép; trang `/photo-credits` liên kết từng ảnh gốc và giấy phép. Album khách demo hiển thị thông báo đây là ảnh minh họa, không phải ảnh của buổi chụp thật.

## Giới hạn hiện tại

- Kiểm tra độ nét, độ sáng, pHash và OCR chỉ là bộ lọc đầu; vẫn cần duyệt bằng mắt từng album.
- Nguồn Flickr qua Openverse hiện chỉ cung cấp ảnh khoảng 1024 px; phù hợp ảnh portfolio/card, không đủ cho hero toàn màn hình. Hero hiện dùng ảnh 1600 px đã có trong repo.
- Wikimedia Commons trả về URL hợp lệ nhưng máy chủ ảnh chặn crawler bằng `robots.txt`, vì vậy các nguồn đó được bỏ qua.
- Không seed ảnh người thật thành avatar nhân viên Lumora hoặc gán tác phẩm của nguồn cho nhiếp ảnh gia demo.
