# Ảnh demo Lumora

Các ảnh trong bộ demo chỉ minh họa giao diện và dữ liệu seed; chúng không phải tác phẩm thực tế của Lumora Studio. Trước khi ra mắt, thay bằng ảnh của studio và xác nhận quyền sử dụng với chủ thể trong ảnh.

## Bộ ảnh studio được tuyển chọn

Pipeline tại [tools/fetch_images/README.md](../tools/fetch_images/README.md) tìm ảnh qua Openverse và dùng thêm 11 ảnh bìa được chọn từ trang Pexels của nhiếp ảnh gia/studio Việt Nam. Tập ảnh đã tải gồm 296 ảnh qua kiểm tra tự động; 68 ảnh từ 4 album và 11 ảnh bìa được chọn thủ công cho demo. Bản WebP và kích thước mới giữ thông tin tác giả, nguồn, giấy phép tại `/photo-credits` và trong `frontend/lib/curated-photo-credits.json`.

| Bộ ảnh | Nguồn | Giấy phép | Ảnh chọn |
| --- | --- | --- | ---: |
| Ảnh cưới editorial ngoài trời | [Tài khoản đăng ảnh Carlos Montesdeoca Hair & Makeup Studio / We Wedding Photo](https://www.flickr.com/photos/113611314@N05/) | [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) | 21 |
| Mẹ bầu Céline + Cédric | [Tiomax80](https://www.flickr.com/photos/69062568@N02/) | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) | 19 |
| Gia đình trong công viên | [bzo](https://www.flickr.com/photos/19982376@N00/) | [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) | 22 |
| Editorial thời trang Samen Dos Santos | [Daniel Viero](https://www.flickr.com/photos/31762857@N03/) | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) | 6 |

68 file gốc chiếm 14,28 MB. Bản WebP medium dùng để hiển thị portfolio chiếm 7,29 MB; thumbnail 1,61 MB và bản large 7,84 MB. Cả ba kích thước đã được tải vào storage dưới namespace `portfolio/demo-imagery/`.

11 ảnh bìa mới (2,35 MB gốc, 1,78 MB cho ba bản WebP) đến từ [Pro5 vn](https://www.pexels.com/search/pro5%20vn/), Đỗ Tâm, Hòa Lê Đình, Baby MinhChou, Xuân Quỳnh Đào, Anh Lee, Luyên TC và Đậu Photograph. Mỗi ảnh có trang nguồn riêng trong `frontend/lib/curated-photo-credits.json`, theo [Pexels License](https://www.pexels.com/license/). Chúng dùng cho ảnh thẻ/CV, chân dung, sản phẩm, kỷ yếu, newborn và gia đình. Đây là ảnh minh họa, không phải tác phẩm của Lumora.

[Gạo Nâu](https://gaonauchupanh.vn/bo-suu-tap) được tham khảo về phong cách trình bày; không sao chép ảnh của họ vì [điều khoản sử dụng](https://gaonauchupanh.vn/dieu-khoan-su-dung) yêu cầu sự đồng ý bằng văn bản.

Nguồn [Sithy Photography](https://www.flickr.com/photos/sithyphotography/) có 185 ảnh qua bộ lọc kỹ thuật, nhưng không đưa vào website vì phong cách và độ phân giải chưa phù hợp. Một số nguồn khác bị loại do watermark; URL ảnh Wikimedia Commons bị crawler chặn, nên công cụ không tải qua đường vòng.

## Ảnh tạo bằng AI

Các file `ai-*.jpg` trong `backend/prisma/seed-assets/` được tạo cho dự án này: chân dung, gia đình, cặp đôi, mẹ bầu, thương hiệu, tiệc cưới, trẻ em và hậu trường.

## Ảnh tham khảo từ Unsplash

Các ảnh `web-*.jpg` được tải từ các trang ghi rõ “Free to use under the Unsplash License”. [Giấy phép Unsplash](https://unsplash.com/license) cho phép dùng ảnh trong website demo. Mỗi ảnh vẫn giữ liên kết nguồn để dễ đối chiếu và thay thế.

| File | Tác giả | Nguồn |
| --- | --- | --- |
| `web-portrait-monochrome.jpg` | Ionela Mat | https://unsplash.com/photos/a-black-and-white-studio-portrait-of-a-woman-dKy82cGE0Rw |
| `web-family-five.jpg` | Devin Santiago | https://unsplash.com/photos/family-of-five-posing-for-a-studio-portrait-gQiXRY2dgRs |
| `web-family-playful.jpg` | Ivan Andriavani | https://unsplash.com/photos/a-family-posing-for-a-picture-in-a-studio-vz5dmhzAyqQ |
| `web-couple-park.jpg` | Phuong Nguyen | https://unsplash.com/photos/couple-embracing-in-a-park-with-flowers-m6Jr1uy8YoU |
| `web-studio-review.jpg` | Vitaly Gariev | https://unsplash.com/photos/photographer-and-model-review-camera-in-studio-KqLXJuAfEJI |
| `web-studio-shoot.jpg` | Vitaly Gariev | https://unsplash.com/photos/photographer-taking-picture-of-model-in-studio-aHcQk7dqVrI |

Ba file K-BLACK tham khảo trước đây đã được bỏ khỏi `frontend/public/demo/` vì không có giấy phép tái sử dụng rõ ràng và không còn được giao diện sử dụng.
