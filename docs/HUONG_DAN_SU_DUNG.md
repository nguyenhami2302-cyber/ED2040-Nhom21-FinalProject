# Hướng dẫn sử dụng — Hệ thống cảnh báo học vụ sớm (Nhóm 21)

Mở ứng dụng theo đường link nhóm gửi, hoặc chạy `streamlit run app.py` trên máy. Ở thanh bên trái, chọn **Vai trò** rồi chọn **Chức năng**. Mục **📐 Quy tắc đang áp dụng** cho biết công thức tính điểm và các ngưỡng cảnh báo.

> Nếu ứng dụng hỏi mật khẩu, hãy nhập mật khẩu của vai trò đó (nhóm cung cấp).

---

## A. Dành cho Giáo viên — nhập và cập nhật điểm

### 1. Xem danh sách học sinh
**📋 Danh sách học sinh**: bảng hiển thị điểm thành phần, điểm tổng kết, xếp loại và trạng thái (✅ Bình thường / ⚠️ Cảnh báo).
- Lọc theo **lớp**, **xếp loại**, **trạng thái**; chọn cách **sắp xếp** (mã số, điểm tăng/giảm, họ tên).
- **⬇️ Xuất bảng đang xem** để tải file CSV mở bằng Excel.

### 2. Thêm học sinh
**➕ Thêm học sinh** → điền đủ 7 ô có dấu `*`:
- Điểm là số từ **0 đến 10**; gõ `8,5` hoặc `8.5` đều được.
- Số buổi vắng là số nguyên từ **0 đến 15**.
- Sau khi rời mỗi ô (bấm Tab hoặc Enter), nếu nhập sai, ô đó báo lỗi màu đỏ ngay bên dưới. Ví dụ: điểm âm, điểm lớn hơn 10, để trống, mã số trùng.
- Khung **Xem trước kết quả** cho biết điểm tổng kết, xếp loại và học sinh có bị cảnh báo không.
- Bấm **💾 Lưu học sinh**. Còn lỗi thì dữ liệu **không được lưu**; sửa lại rồi bấm Lưu lần nữa.

### 3. Sửa hoặc xóa
**✏️ Sửa / Xóa học sinh** → chọn học sinh trong ô đầu trang (gõ mã hoặc tên để lọc nhanh).
- **Sửa:** đổi thông tin trong các ô rồi bấm **💾 Cập nhật**.
- **Xóa:** tích ô *"Tôi xác nhận muốn xóa…"* rồi bấm **🗑️ Xóa học sinh**. Thao tác này không hoàn tác được.

### 4. Tìm kiếm
**🔍 Tìm kiếm** → gõ mã số hoặc họ tên rồi nhấn Enter. Có thể gõ **không dấu** và chỉ cần một phần tên, ví dụ `nguyen`, `binh`, `SV01`.

### 5. Sao lưu dữ liệu (quan trọng khi dùng bản online)
**📋 Danh sách học sinh → 🗂️ Sao lưu / Nhập / Khôi phục dữ liệu**
- **Tải students.csv** sau mỗi buổi nhập điểm, vì bản online có thể mất dữ liệu khi khởi động lại.
- **Nhập từ file CSV**: chọn file đúng 7 cột. Nếu có dòng sai, ứng dụng liệt kê lỗi và **không nhập gì**.
- **Khôi phục dữ liệu mẫu**: đưa về 40 học sinh mẫu (tích ô xác nhận trước).

---

## B. Dành cho Nhà quản lý — xem báo cáo và cảnh báo

### 1. Báo cáo tổng hợp
**📊 Báo cáo tổng hợp** → chọn **Phạm vi báo cáo** (tất cả lớp hoặc một lớp).
- **6 chỉ số**: tổng số học sinh, điểm trung bình, số đạt, tỉ lệ đạt, số bị cảnh báo, tỉ lệ cảnh báo.
- **Biểu đồ cột**:
  - Số học sinh theo xếp loại.
  - Phân bố điểm tổng kết, trong đó cột đỏ là *chưa đạt*.
  - Điểm trung bình theo lớp, có đường nét đứt là ngưỡng đạt.
  - Số học sinh bị cảnh báo theo lớp.
- **Bảng thống kê theo lớp**: sĩ số, điểm TB, tỉ lệ đạt, số cảnh báo.
- Rê chuột lên cột biểu đồ để xem số liệu.

### 2. Danh sách cảnh báo
**⚠️ Danh sách cảnh báo**: chỉ hiện học sinh bị cảnh báo. Học sinh vi phạm cả hai điều kiện nằm đầu danh sách.
- Học sinh bị cảnh báo khi **điểm tổng kết < 4.0** *hoặc* **vắng quá 20% số buổi** (từ 4/15 buổi trở lên).
- Cột **Lý do cảnh báo** ghi rõ học sinh vi phạm điều kiện nào.
- Lọc theo lớp; **⬇️ Xuất danh sách cảnh báo** để gửi giáo viên chủ nhiệm hoặc cố vấn học tập.

---

## C. Câu hỏi thường gặp

| Câu hỏi | Trả lời |
|---|---|
| Học sinh xếp loại Yếu sao không bị cảnh báo? | Yếu là điểm < 5.0, còn cảnh báo khi điểm < 4.0. Học sinh từ 4.0 đến 4.99 là *chưa đạt* nhưng chưa tới mức cảnh báo. |
| Vắng 3 buổi có bị cảnh báo không? | Không. 3/15 = đúng 20%; phải **vượt** 20% (từ 4 buổi) mới bị cảnh báo. |
| Sửa điểm xong mà bảng chưa đổi? | Bảng cập nhật ngay sau khi bấm Cập nhật. Nếu vẫn chưa đổi, nhấn phím R để tải lại trang. |
| Báo "File dữ liệu có dòng không hợp lệ"? | File CSV bị sửa tay sai quy tắc. Bấm vào thông báo để xem dòng lỗi, rồi sửa lại trong trang Sửa / Xóa. |
