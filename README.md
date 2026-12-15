# Hệ thống quản lý kết quả học tập và cảnh báo học vụ sớm

Đồ án môn **Kỹ thuật lập trình ứng dụng Python** – **Nhóm 21**

🌐 **Dùng thử trực tuyến:** https://TEN-TAI-KHOAN.github.io/nhom21-canh-bao-hoc-vu/

> Thay `TEN-TAI-KHOAN` bằng tên tài khoản GitHub của nhóm sau khi bật GitHub Pages.

## Thành viên

| Họ tên | MSSV | Nhiệm vụ |
|---|---|---|
| Nguyễn Hà Mi (trưởng nhóm) | 202511921 | Quy tắc nghiệp vụ, lõi Python, xử lý CSV, tích hợp |
| Trịnh Tố Uyên |202511947 | Giao diện Streamlit, GitHub, triển khai |
| Phan Bùi Quỳnh Phương |202421146 | Dữ liệu mẫu, kiểm thử, báo cáo |

## Chức năng

**Giáo viên**
- Xem danh sách học sinh kèm điểm tổng kết, xếp loại, trạng thái đạt/không đạt
- Thêm, sửa, xóa học sinh (có kiểm tra dữ liệu đầu vào)
- Tìm kiếm theo mã số, họ tên (không cần gõ dấu) và lớp
- Nhập/xuất file CSV

**Nhà quản lý**
- Báo cáo tổng hợp: điểm trung bình, tỉ lệ đạt, phân bố xếp loại, so sánh giữa các lớp
- Danh sách học sinh bị cảnh báo học vụ kèm lý do

## Quy tắc nghiệp vụ

- **Điểm tổng kết** = 10% chuyên cần + 30% giữa kỳ + 60% cuối kỳ, làm tròn 2 chữ số (làm tròn nửa lên)
- **Xếp loại:** Giỏi ≥ 8.0 · Khá ≥ 6.5 · Trung bình ≥ 5.0 · Yếu < 5.0
- **Đạt** khi điểm tổng kết ≥ 5.0
- **Cảnh báo học vụ** khi điểm tổng kết < 4.0 **hoặc** vắng quá 20% số buổi (trên 3/15 buổi)

## Ghi chú

- Đây là bản web chạy hoàn toàn trên trình duyệt, gồm một file `index.html`, không cần cài đặt.
- Dữ liệu được lưu trong bộ nhớ của trình duyệt (localStorage): mỗi máy, mỗi trình duyệt có dữ liệu riêng. Dùng nút xuất CSV để sao lưu.
- Bản đầy đủ viết bằng Python + Streamlit được nộp kèm trong mã nguồn đồ án.
