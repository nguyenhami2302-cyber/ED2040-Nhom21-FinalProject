"""
Dữ liệu mẫu 40 học sinh (4 lớp) — nguồn duy nhất để tạo data/students.csv.

Dùng khi:
  - File CSV chưa tồn tại / bị rỗng  -> data_manager tự tạo lại từ đây.
  - Người dùng bấm "Khôi phục dữ liệu mẫu" trên giao diện.

Tính theo kế hoạch nhóm: điểm TK = CC×0.1 + GK×0.3 + CK×0.6; tổng 15 buổi học;
cảnh báo khi điểm TK < 4.0 hoặc vắng > 20% (tức vắng từ 4 buổi trở lên).

Bộ dữ liệu được thiết kế có chủ đích để kiểm thử:
  - Đủ 4 loại học lực: Giỏi 13 · Khá 11 · Trung bình 6 · Yếu 10.
  - 11 học sinh bị cảnh báo (5 do cả hai lý do, 2 chỉ do điểm, 4 chỉ do vắng).
  - Các ca BIÊN (ghi chú bên phải), ví dụ đúng 4.00 điểm, vắng đúng 3 buổi (= 20%).
"""

COLUMNS = [
    "ma_so",
    "ho_ten",
    "lop",
    "diem_chuyen_can",
    "diem_giua_ky",
    "diem_cuoi_ky",
    "so_buoi_vang",
]

# (mã số, họ tên, lớp, chuyên cần, giữa kỳ, cuối kỳ, số buổi vắng)
SAMPLE_STUDENTS = [
    ("SV001", "Nguyễn Văn An", "CNTT01", 8.5, 7.0, 8.0, 1),      # 7.75 Khá
    ("SV002", "Trần Thị Bình", "CNTT01", 9.0, 8.5, 9.2, 0),      # 8.97 Giỏi
    ("SV003", "Lê Hoàng Cường", "CNTT02", 4.5, 5.0, 3.0, 6),     # 3.75 Yếu — cảnh báo: điểm thấp + vắng nhiều
    ("SV004", "Phạm Minh Đức", "CNTT01", 10.0, 9.5, 9.5, 0),     # 9.55 Giỏi
    ("SV005", "Hoàng Thị Lan", "CNTT02", 9.5, 9.0, 9.0, 0),      # 9.05 Giỏi
    ("SV006", "Vũ Quốc Huy", "KTPM01", 7.0, 6.5, 7.0, 2),        # 6.85 Khá
    ("SV007", "Đặng Thu Hà", "KTPM01", 8.0, 8.0, 8.0, 1),        # 8.00 Giỏi (đúng ngưỡng Giỏi)
    ("SV008", "Bùi Văn Hùng", "KTPM02", 3.0, 2.5, 2.0, 9),       # 2.25 Yếu — cảnh báo: điểm thấp + vắng nhiều
    ("SV009", "Đỗ Thị Mai", "KTPM02", 6.0, 5.5, 6.0, 3),         # 5.85 Trung bình — vắng 3 = đúng 20%: KHÔNG cảnh báo
    ("SV010", "Ngô Thanh Tùng", "CNTT01", 8.0, 5.0, 2.5, 1),     # 3.80 Yếu — cảnh báo: chỉ do điểm thấp
    ("SV011", "Dương Ngọc Ánh", "CNTT02", 8.0, 8.5, 9.0, 4),     # 8.75 Giỏi — cảnh báo: vắng 4 > 20% (học giỏi vẫn bị)
    ("SV012", "Lý Gia Bảo", "KTPM01", 5.0, 5.0, 5.0, 3),         # 5.00 Trung bình (đúng ngưỡng đạt) — không cảnh báo
    ("SV013", "Trịnh Văn Khoa", "KTPM01", 4.0, 4.0, 4.0, 2),     # 4.00 Yếu — đúng ngưỡng 4.0: KHÔNG cảnh báo
    ("SV014", "Mai Phương Linh", "CNTT02", 9.0, 9.5, 9.5, 0),    # 9.45 Giỏi
    ("SV015", "Hồ Đức Nam", "KTPM02", 6.5, 4.0, 4.5, 2),         # 4.55 Yếu, chưa đạt — nhưng KHÔNG cảnh báo
    ("SV016", "Phan Thị Ngọc", "CNTT01", 7.5, 7.0, 7.5, 1),      # 7.35 Khá
    ("SV017", "Tô Minh Quân", "CNTT02", 8.0, 6.0, 6.5, 2),       # 6.50 Khá (đúng ngưỡng Khá)
    ("SV018", "Lâm Thị Quyên", "KTPM01", 8.5, 8.0, 7.5, 0),      # 7.75 Khá
    ("SV019", "Cao Văn Sơn", "KTPM02", 5.5, 4.5, 3.0, 7),        # 3.70 Yếu — cảnh báo: điểm thấp + vắng nhiều
    ("SV020", "Đinh Thị Thảo", "CNTT01", 9.5, 8.5, 8.0, 0),      # 8.30 Giỏi
    ("SV021", "Kiều Văn Thắng", "CNTT02", 6.0, 6.5, 7.0, 3),     # 6.75 Khá
    ("SV022", "Lương Thị Thu", "KTPM01", 7.0, 7.5, 8.0, 1),      # 7.75 Khá
    ("SV023", "Tạ Quang Vinh", "KTPM02", 2.0, 3.0, 4.5, 10),     # 3.80 Yếu — cảnh báo: điểm thấp + vắng nhiều
    ("SV024", "Châu Ngọc Xuân", "CNTT01", 8.0, 7.5, 6.5, 2),     # 6.95 Khá
    ("SV025", "Hà Minh Tuấn", "CNTT02", 5.0, 4.0, 3.75, 2),      # 3.95 Yếu — sát ngưỡng: cảnh báo do điểm thấp
    ("SV026", "Nguyễn Thị Yến", "KTPM01", 10.0, 10.0, 10.0, 0),  # 10.00 Giỏi (điểm tối đa)
    ("SV027", "Trần Đức Anh", "KTPM02", 7.5, 6.0, 5.5, 3),       # 5.85 Trung bình
    ("SV028", "Lê Thị Diệu", "CNTT01", 6.0, 5.0, 4.8, 2),        # 4.98 Yếu (sát ngưỡng Trung bình), chưa đạt
    ("SV029", "Phạm Văn Giang", "CNTT02", 8.5, 9.0, 8.5, 1),     # 8.65 Giỏi
    ("SV030", "Hoàng Văn Hiếu", "KTPM01", 7.0, 8.0, 8.0, 6),     # 7.90 Khá — cảnh báo: chỉ do vắng nhiều
    ("SV031", "Vũ Thị Kim", "KTPM02", 9.0, 8.0, 8.0, 0),         # 8.10 Giỏi
    ("SV032", "Đặng Văn Lộc", "CNTT01", 4.5, 6.0, 6.5, 5),       # 6.15 Trung bình — cảnh báo: chỉ do vắng nhiều
    ("SV033", "Bùi Thị Minh", "CNTT02", 7.5, 7.0, 7.0, 2),       # 7.05 Khá
    ("SV034", "Đỗ Hữu Nghĩa", "KTPM01", 6.5, 5.5, 5.0, 4),       # 5.30 Trung bình — cảnh báo: vắng 4 buổi (biên trên 20%)
    ("SV035", "Ngô Thị Oanh", "KTPM02", 8.0, 8.5, 8.0, 1),       # 8.15 Giỏi
    ("SV036", "Dương Văn Phúc", "CNTT01", 3.5, 3.0, 3.0, 12),    # 3.05 Yếu — cảnh báo: điểm thấp + vắng nhiều
    ("SV037", "Lý Thị Quỳnh", "CNTT02", 9.0, 9.0, 8.5, 0),       # 8.70 Giỏi
    ("SV038", "Trịnh Minh Tâm", "KTPM01", 5.5, 6.0, 6.0, 2),     # 5.95 Trung bình
    ("SV039", "Mai Văn Toàn", "KTPM02", 6.0, 7.0, 7.5, 3),       # 7.20 Khá
    ("SV040", "Hồ Thị Vân", "KTPM02", 8.5, 7.5, 9.0, 0),         # 8.50 Giỏi
]


def sample_records() -> list[dict]:
    """Trả về dữ liệu mẫu dạng list[dict] để tạo DataFrame."""
    return [dict(zip(COLUMNS, row)) for row in SAMPLE_STUDENTS]
