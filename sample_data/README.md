# Dữ liệu mẫu (giả lập – không phải dữ liệu cá nhân thật)

Toàn bộ họ tên, mã số, điểm đều do nhóm tự tạo để kiểm thử.

| File | Loại | Kết quả mong đợi khi chạy `python main.py check -i <file>` |
|---|---|---|
| `hop_le_40_hoc_sinh.csv` | Hợp lệ | ✅ 40 học sinh (4 lớp, có sẵn các ca biên 4.00/3.95, vắng 3/4 buổi) |
| `loi_gia_tri_10_dong.csv` | Bất thường | ❌ 10 dòng lỗi: điểm âm, điểm > 10, ô trống, vắng âm, vắng lẻ, chữ thay số, thiếu mã/tên/lớp, trùng mã |
| `loi_thieu_cot.csv` | Bất thường | ❌ Thiếu trường `diem_cuoi_ky`, `so_buoi_vang` |
| `loi_file_rong.csv` | Bất thường | ❌ File rỗng (0 byte) |
| `loi_chi_co_tieu_de.csv` | Bất thường | ❌ Không có dòng dữ liệu nào |
| `loi_sai_ma_hoa.csv` | Bất thường | ❌ Không phải UTF-8 |
| `loi_sai_dinh_dang.csv` | Bất thường | ❌ Sai định dạng CSV (thiếu dấu ngoặc kép đóng) |
| *(file không tồn tại)* | Bất thường | ❌ `python main.py check -i khong_co.csv` → "Không tìm thấy file" |
