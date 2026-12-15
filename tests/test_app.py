"""
Kiểm thử giao diện bằng streamlit.testing (mô phỏng người dùng bấm/nhập, không cần trình duyệt).

Chạy:  python -m unittest discover -s tests -v
File data/students.csv được sao lưu trước và khôi phục sau mỗi bài test.
"""

import shutil
import tempfile
import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "students.csv"
GIAO_VIEN = "👩‍🏫 Giáo viên"
QUAN_LY = "📈 Nhà quản lý"
TRANG = {
    GIAO_VIEN: ["📋 Danh sách học sinh", "➕ Thêm học sinh", "✏️ Sửa / Xóa học sinh", "🔍 Tìm kiếm"],
    QUAN_LY: ["📊 Báo cáo tổng hợp", "⚠️ Danh sách cảnh báo"],
}


class TestApp(unittest.TestCase):
    def setUp(self):
        self.backup = Path(tempfile.mkdtemp()) / "students.csv"
        if DATA.exists():
            shutil.copy(DATA, self.backup)
        self.at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()

    def tearDown(self):
        if self.backup.exists():
            shutil.copy(self.backup, DATA)
        shutil.rmtree(self.backup.parent, ignore_errors=True)

    def goto(self, role, page):
        self.at.sidebar.radio(key="role").set_value(role).run()
        self.at.sidebar.radio(key=f"page_{role}").set_value(page).run()
        self.assertFalse(self.at.exception, [e.message for e in self.at.exception])

    def fill(self, prefix, **values):
        for field, value in values.items():
            self.at.text_input(key=f"{prefix}_{field}").input(value)
        self.at.run()

    def test_moi_trang_deu_mo_duoc(self):
        for role, pages in TRANG.items():
            for page in pages:
                self.goto(role, page)

    def test_quan_ly_chi_xem_khong_sua(self):
        self.at.sidebar.radio(key="role").set_value(QUAN_LY).run()
        self.assertEqual(self.at.sidebar.radio(key=f"page_{QUAN_LY}").options, TRANG[QUAN_LY])

    def test_bao_cao_tong_hop(self):
        self.goto(QUAN_LY, "📊 Báo cáo tổng hợp")
        metrics = {m.label: m.value for m in self.at.metric}
        self.assertEqual(metrics["Tổng số học sinh"], "40")
        self.assertEqual(metrics["Tỉ lệ đạt"], "75.0%")
        self.assertEqual(metrics["Bị cảnh báo"], "11")

    def test_danh_sach_canh_bao(self):
        self.goto(QUAN_LY, "⚠️ Danh sách cảnh báo")
        self.assertEqual(len(self.at.dataframe[0].value), 11)

    def test_them_hoc_sinh_sai_roi_dung(self):
        self.goto(GIAO_VIEN, "➕ Thêm học sinh")
        self.fill("add", ma_so="SV001", ho_ten="", lop="CNTT01", diem_chuyen_can="-1",
                  diem_giua_ky="11", diem_cuoi_ky="abc", so_buoi_vang="16")
        errors = " ".join(e.value for e in self.at.error)
        for text in ["đã tồn tại", "không được âm", "lớn hơn 10", "phải là số", "tổng số buổi"]:
            self.assertIn(text, errors)
        self.at.button[0].click().run()  # Lưu -> bị chặn
        self.assertIn("Chưa lưu được", self.at.error[0].value)

        self.fill("add", ma_so="SV041", ho_ten="Nguyễn Thị Test", diem_chuyen_can="8,5",
                  diem_giua_ky="7", diem_cuoi_ky="8", so_buoi_vang="0")
        self.at.button[0].click().run()
        self.assertIn("Đã thêm học sinh SV041", self.at.success[0].value)
        self.assertIn("SV041", DATA.read_text(encoding="utf-8-sig"))

    def test_sua_va_xoa(self):
        self.goto(GIAO_VIEN, "✏️ Sửa / Xóa học sinh")
        self.at.selectbox(key="edit_selected").set_value("SV040").run()
        self.assertEqual(self.at.text_input(key="edit_ho_ten").value, "Hồ Thị Vân")
        self.fill("edit", so_buoi_vang="5")
        self.assertIn("sẽ bị cảnh báo", self.at.warning[0].value)  # xem trước: vắng 5/15 > 20%
        self.at.button[0].click().run()
        self.assertIn("Đã cập nhật", self.at.success[0].value)

        delete = lambda: next(b for b in self.at.button if "Xóa" in b.label)
        delete().click().run()
        self.assertIn("xác nhận", self.at.warning[0].value)  # chưa tích xác nhận
        self.at.checkbox(key="delete_confirm").check()
        delete().click().run()
        self.assertIn("Đã xóa học sinh SV040", self.at.success[0].value)
        self.assertNotIn("SV040", DATA.read_text(encoding="utf-8-sig"))

    def test_tim_kiem_khong_dau(self):
        self.goto(GIAO_VIEN, "🔍 Tìm kiếm")
        self.at.text_input(key="search_kw").input("nguyen").run()
        self.assertEqual(len(self.at.dataframe[0].value), 2)


if __name__ == "__main__":
    unittest.main()
