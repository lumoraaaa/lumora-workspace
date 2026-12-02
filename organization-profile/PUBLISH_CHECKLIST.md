# Checklist đồng bộ GitHub

Trạng thái ngày 02/12/2026: đã cập nhật Description, Website và Topics của bốn repository; đã cập nhật Website của Organization. Repository public `.github` đã được chủ dự án tạo và profile đã push đến commit `b9807e7`. Chưa ghim repo, chưa đổi avatar và chưa phát hành `v1.0.0`.

## Trước khi đồng bộ

1. Họ tên/MSSV Nhóm 7 và mã học phần trong `profile/README.md` đã được cập nhật theo thông tin chủ dự án cung cấp.
2. Duyệt quyền sử dụng các ảnh hiển thị trong screenshot và đối chiếu nội dung với website triển khai.
3. Rà lại những thay đổi local chưa commit của workspace; chỉ stage file thuộc đợt tài liệu này. Không stage `.env`, ảnh chụp gốc, file báo cáo đang chỉnh sửa hoặc dữ liệu demo chứa thông tin khách hàng.
4. `lumora-be` và `lumora-fe` đã có commit tài liệu; cập nhật gitlink hai submodule trong `lumora-workspace`.
5. Xác minh CI của workspace trên các commit đã push.

## Organization Profile

1. Repository public `lumoraaaa/.github` và nội dung `profile/` đã được tạo và push.
2. Xem trang [GitHub Organization](https://github.com/lumoraaaa) ở chế độ public để kiểm tra logo, banner, Mermaid, ảnh và liên kết.
3. Người có quyền owner mở **Organization → Settings → Upload new picture** và chọn `profile/assets/lumora-avatar.png`.
4. Trên Organization chọn **View as: Public → pin repositories**, ghim `lumora-workspace`, `lumora-fe`, `lumora-be`.

## Release

Đối chiếu các điều kiện trong [bản nháp release notes](../docs/releases/v1.0.0-draft.md). Chỉ sau khi tất cả điều kiện nghiệm thu được đáp ứng mới tạo tag/release `v1.0.0` với tên **Lumora — Capstone Release**. Không đưa mật khẩu tài khoản demo, secret hoặc tài khoản Admin production vào release notes.
