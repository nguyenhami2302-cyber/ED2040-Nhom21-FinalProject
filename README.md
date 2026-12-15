# Hệ thống quản lý kết quả học tập và cảnh báo học vụ sớm

Đồ án môn **Kỹ thuật lập trình ứng dụng Python** – **Nhóm 21**

🌐 **Dùng thử trực tuyến:** (https://nguyenhami2302-cyber.github.io/ED2040-Nhom21-FinalProject/)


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
## Phân công công việc Nhóm 21
- **Thành viên 1 (Nguyễn Hà Mi):** Lõi tính toán điểm `Decimal`, kiểm tra hợp lệ và lưu trữ dữ liệu an toàn (`src/`, `data/`).
- **Thành viên 2:** Thiết kế giao diện Streamlit, tìm kiếm không dấu Unicode NFD và biểu đồ thống kê (`app.py`, `.streamlit/`).
- **Thành viên 3:** Xây dựng bộ 43 kiểm thử tự động Unit Tests, tài liệu hướng dẫn và triển khai GitHub Pages (`tests/`, `docs/`, `web/`).
- ## Minh chứng đóng góp cá nhân (Nhóm 21)

| Thành viên (MSSV) | Nhiệm vụ (Issue) | Sản phẩm thực hiện (PR đã Merge) | File mã nguồn phụ trách giải thích | Minh chứng Review chéo |
| :--- | :--- | :--- | :--- | :--- |
| **1. Nguyễn Hà Mi** (202511921) |https://github.com/nguyenhami2302-cyber/ED2040-Nhom21-FinalProject/issues/1| #4 (https://github.com/nguyenhami2302-cyber/ED2040-Nhom21-FinalProject/pull/4) | `src/data_manager.py`, `src/business_logic.py`, `src/validators.py` | Review tại #6 (https://github.com/nguyenhami2302-cyber/ED2040-Nhom21-FinalProject/pull/6#pullrequestreview-6355360023) |
| **2. Trịnh Tố Uyên** (202511947) |https://github.com/nguyenhami2302-cyber/ED2040-Nhom21-FinalProject/issues/2| #5 (https://github.com/nguyenhami2302-cyber/ED2040-Nhom21-FinalProject/pull/5) | `app.py`, `.streamlit/config.toml` | Review tại #4 (https://github.com/nguyenhami2302-cyber/ED2040-Nhom21-FinalProject/pull/4) |
| **3. Phan Bùi Quỳnh Phương** (202421146) |https://github.com/nguyenhami2302-cyber/ED2040-Nhom21-FinalProject/issues/3| #6 (https://github.com/nguyenhami2302-cyber/ED2040-Nhom21-FinalProject/pull/6) | `tests/`, `requirements.txt`, `README.md`, `web/` | Review tại #5 (https://github.com/nguyenhami2302-cyber/ED2040-Nhom21-FinalProject/pull/5)|
