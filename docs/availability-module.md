# Khung giờ trống cho gói chụp

Theo FR-SCH-02 của SRS v3.1, API công khai `GET /api/v1/availability?packageId=<uuid>&date=YYYY-MM-DD` trả các khung giờ theo múi giờ `Asia/Ho_Chi_Minh`. Gói phải đang `PUBLISHED` và danh mục còn hoạt động. Mỗi khung giờ dài đúng `durationMinutes` của gói; giờ bắt đầu cách nhau 30 phút.

Kết quả được tính từ giờ mở cửa của studio, ca làm việc tuần, trạng thái nhận lịch của nhiếp ảnh gia, khoảng bận, các buổi chụp đang chiếm lịch và `bookingBufferMinutes` do admin cấu hình trong `/admin/settings`. API chỉ trả số nhiếp ảnh gia còn trống, không công khai thông tin nhân sự. Ngày đóng cửa hoặc không có nhân sự phù hợp trả danh sách rỗng. Thời gian gửi về theo ISO 8601 UTC để client hiển thị theo múi giờ nghiệp vụ.

Khung giờ hiển thị là **tham khảo**, không phải lượt giữ chỗ. SRS v3.1 chỉ xem FR-SCH-02 hoàn tất khi BookingModule tạo `ResourceHold` 15 phút, trừ các hold đang hiệu lực khỏi kết quả và kiểm tra lại khả dụng trong giao tác ghi đơn. Chưa có mô hình phòng chụp/địa điểm nên API hiện tính khả dụng theo nhiếp ảnh gia và giờ studio; quyết định OI-05/OI-07 của SRS cần được chốt trước khi thêm tài nguyên phòng và cơ chế chọn nhiếp ảnh gia ứng viên.
