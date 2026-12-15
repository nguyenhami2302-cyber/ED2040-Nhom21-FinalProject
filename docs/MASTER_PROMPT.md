# MASTER PROMPT & SPEC — Hệ thống quản lý kết quả học tập & cảnh báo học vụ sớm (Nhóm 21)

> Đặc tả khớp với *Kế hoạch triển khai dự án Nhóm 21* và với mã nguồn trong repo này. Dùng để: (1) giao việc cho Claude Code khi mở rộng tính năng, (2) đưa vào phụ lục báo cáo ("Sử dụng AI trong dự án").
> Cách dùng với Claude Code: mở thư mục dự án, dán phần **PROMPT** bên dưới kèm yêu cầu cụ thể (VD: "thêm chức năng xuất Excel theo đúng spec này").

---

## PROMPT

Bạn là kỹ sư Python. Xây dựng / bảo trì ứng dụng **Streamlit + pandas, lưu bằng CSV (không database)** theo đặc tả sau. Code modular; toàn bộ nhãn, thông báo, comment bằng **tiếng Việt**. Sau khi sửa phải chạy `python -m unittest discover -s tests` và mọi test phải pass; `streamlit run app.py` phải chạy được mọi chức năng.

### 1. Cấu trúc

```
app.py                 # CHỈ giao diện; không chứa công thức nghiệp vụ
data/students.csv      # 7 cột: ma_so,ho_ten,lop,diem_chuyen_can,diem_giua_ky,diem_cuoi_ky,so_buoi_vang
src/validators.py      # kiểm tra đầu vào
src/business_logic.py  # tính điểm, xếp loại, cảnh báo, thống kê (khối CẤU HÌNH # CUSTOMIZABLE ở đầu file)
src/data_manager.py    # đọc/ghi CSV, CRUD, tìm kiếm, nhập/xuất
src/sample_data.py     # 40 học sinh mẫu, dùng để tự tạo lại CSV
tests/                 # unittest + streamlit.testing (AppTest)
requirements.txt       # streamlit>=1.50, pandas>=2.0, numpy>=1.24, altair>=5.0
```

### 2. Quy tắc nghiệp vụ (theo kế hoạch; # CUSTOMIZABLE)

- **Điểm tổng kết** = Chuyên cần × 0.1 + Giữa kỳ × 0.3 + Cuối kỳ × 0.6. Tính bằng `Decimal`, làm tròn 2 chữ số kiểu 0.5 làm tròn lên (điểm trung bình lớp cũng vậy). Kiểm tra tổng trọng số = 1.0 ngay khi import.
- **Xếp loại 4 mức**: Giỏi ≥ 8.0 · Khá ≥ 6.5 · Trung bình ≥ 5.0 · Yếu < 5.0.
- **Cảnh báo học vụ** khi: điểm tổng kết < 4.0 **hoặc** số buổi vắng > 20% tổng số buổi.
- **Tổng số buổi** = 15 (kế hoạch chưa ghi; nhóm tự đặt) → vắng ≥ 4 buổi bị cảnh báo.
- **Điểm đạt** = 5.0 (kế hoạch chưa ghi; dùng cho "tỉ lệ đạt").
- Cột tính toán (điểm TK, xếp loại, đạt, tỉ lệ vắng, cảnh báo, lý do) **không lưu vào CSV**.

### 3. Validate (bắt buộc chặn, báo tất cả lỗi cùng lúc, không ghi file khi lỗi)

- `ma_so`: không rỗng, không trùng (không phân biệt hoa/thường), regex `^[A-Z0-9_-]{1,20}$` sau khi viết HOA.
- `ho_ten`, `lop`: không rỗng (họ tên không chứa chữ số).
- 3 cột điểm: bắt buộc, số thực 0 ≤ x ≤ 10 (nhận `8,5`); từ chối `bool`, NaN, inf.
- `so_buoi_vang`: bắt buộc, số nguyên 0 ≤ x ≤ TONG_SO_BUOI (nhận `3.0`, từ chối `2.5`).

### 4. Hàm bắt buộc

| Module | Hàm |
|---|---|
| validators | `validate_student_data(data, existing_ids=None) -> (bool, str)`, `check_student_data(data, existing_ids) -> (cleaned, {cột: lỗi})`, `validate_records(records) -> (valid, [lỗi theo dòng])` |
| business_logic | `calculate_final_score(cc, gk, ck)`, `classify_performance(score)`, `check_warning(row) -> list[str]` (rỗng = không cảnh báo), `so_buoi_vang_toi_da()`, `ti_le_vang(x)`, `get_statistics(df) -> dict` (tong_so, diem_trung_binh, so_luong_xep_loai, so_dat, ti_le_dat %, so_canh_bao, ti_le_canh_bao %, so_canh_bao_theo_ly_do), `enrich_dataframe(df)`, `get_class_statistics(df)`, `score_distribution(df)` |
| data_manager | `load_students(path)` (file thiếu/rỗng → tự tạo mẫu; sai cấu trúc → `DataFileError`), `save_students(df, path)` (ghi file tạm rồi `os.replace`, mã hóa utf-8-sig), `add_student`, `update_student(ma_so, data)`, `delete_student`, `search_students(keyword)` (mã hoặc họ tên, không phân biệt dấu), `parse_uploaded_csv`, `reset_to_sample` |

### 5. Giao diện — 2 vai trò theo kế hoạch

- Sidebar: chọn **Giáo viên / Nhà quản lý**, menu chức năng theo vai trò, expander "Quy tắc đang áp dụng" sinh từ cấu hình. Mật khẩu tùy chọn cho từng vai trò qua `st.secrets` (`teacher_password`, `manager_password`) hoặc biến môi trường cùng tên viết hoa.
- **Giáo viên** (nhập & cập nhật điểm):
  - **Danh sách**: lọc lớp / xếp loại / trạng thái, sắp xếp, xuất CSV; expander sao lưu, nhập CSV (sai 1 dòng là từ chối cả file), khôi phục mẫu (có ô xác nhận).
  - **Thêm / Sửa**: dùng `text_input` (để kiểm tra được điểm âm, ô trống); lỗi hiện dưới từng ô khi rời ô; xem trước điểm TK / xếp loại / cảnh báo; lưu qua callback `on_click`.
  - **Xóa**: trong `st.form`, có checkbox xác nhận.
  - **Tìm kiếm**: theo mã hoặc họ tên, không cần dấu.
- **Nhà quản lý** (chỉ xem):
  - **Báo cáo tổng hợp**: lọc theo lớp; 6 `st.metric`; 4 biểu đồ cột Altair (số HS theo xếp loại; phân bố điểm, đỏ = chưa đạt; điểm TB theo lớp với đường ngưỡng đạt; số HS cảnh báo theo lớp); bảng thống kê theo lớp.
  - **Danh sách cảnh báo**: số lượng theo từng lý do; bảng có tỉ lệ vắng và lý do dạng chip; xuất CSV.
- Dữ liệu đọc lại mỗi lần chạy lại script → sau CRUD giao diện cập nhật ngay.

### 6. Dữ liệu mẫu

40 học sinh, 4 lớp × 10; đủ 4 loại học lực; ≥ 8 học sinh bị cảnh báo, có em chỉ do điểm, chỉ do vắng, và do cả hai. Ca biên: điểm đúng 4.00 / 3.95; vắng 3 (= 20%) / 4; điểm đúng 8.00, 6.50, 5.00, 4.98.

### 7. Kiểm thử bắt buộc

- Điểm âm, > 10, để trống, không phải số; vắng âm / lẻ / trống / vượt tổng số buổi; mã trùng.
- Biên xếp loại (8.0/7.99, 6.5/6.49, 5.0/4.99) và biên cảnh báo (4.0/3.95, vắng 3/4).
- Thống kê với DataFrame rỗng (không chia cho 0).
- CRUD trên file tạm; tìm kiếm không dấu; nhập CSV sai.
- Mọi trang của 2 vai trò mở không lỗi.

### 8. Hướng phát triển (theo kế hoạch)

Đăng nhập & bảo mật đầy đủ; xuất Excel; cải thiện giao diện.
