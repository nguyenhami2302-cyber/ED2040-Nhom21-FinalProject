"""
Kiểm thử tự động phần xử lý cốt lõi (người phụ trách: Quỳnh Phương).

Chạy từ thư mục gốc dự án:
    python -m unittest discover -s tests -v
"""

import math
import shutil
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src import business_logic as bl
from src import data_manager as dm
from src import validators as vd

VALID = {
    "ma_so": "SV900",
    "ho_ten": "Nguyễn Văn Kiểm Thử",
    "lop": "CNTT01",
    "diem_chuyen_can": "8",
    "diem_giua_ky": "7.5",
    "diem_cuoi_ky": "9",
    "so_buoi_vang": "1",
}


def with_(**changes):
    data = dict(VALID)
    data.update(changes)
    return data


class TestValidators(unittest.TestCase):
    """Dữ liệu đúng / sai theo mục 2.4 của đặc tả."""

    def assert_invalid(self, data, field, contains):
        _, errors = vd.check_student_data(data)
        self.assertIn(field, errors, f"Phải báo lỗi ở cột {field}")
        self.assertIn(contains, errors[field])
        ok, msg = vd.validate_student_data(data)
        self.assertFalse(ok)
        self.assertTrue(msg)

    def test_du_lieu_hop_le(self):
        self.assertEqual(vd.validate_student_data(VALID), (True, ""))

    def test_diem_am(self):
        self.assert_invalid(with_(diem_chuyen_can="-0.5"), "diem_chuyen_can", "không được âm")

    def test_diem_lon_hon_10(self):
        self.assert_invalid(with_(diem_giua_ky="10.01"), "diem_giua_ky", "lớn hơn 10")

    def test_diem_de_trong(self):
        for blank in ["", "   ", None, float("nan")]:
            self.assert_invalid(with_(diem_cuoi_ky=blank), "diem_cuoi_ky", "để trống")

    def test_diem_khong_phai_so(self):
        self.assert_invalid(with_(diem_cuoi_ky="tám"), "diem_cuoi_ky", "phải là số")
        self.assert_invalid(with_(diem_cuoi_ky=True), "diem_cuoi_ky", "phải là số")

    def test_diem_bien_0_va_10_hop_le(self):
        self.assertTrue(vd.validate_student_data(with_(diem_chuyen_can="0", diem_cuoi_ky="10"))[0])

    def test_dau_phay_thap_phan(self):
        cleaned, errors = vd.check_student_data(with_(diem_giua_ky="8,5"))
        self.assertEqual(errors, {})
        self.assertEqual(cleaned["diem_giua_ky"], 8.5)

    def test_vang_am(self):
        self.assert_invalid(with_(so_buoi_vang="-1"), "so_buoi_vang", "không được âm")

    def test_vang_le_thap_phan(self):
        self.assert_invalid(with_(so_buoi_vang="2.5"), "so_buoi_vang", "số nguyên")

    def test_vang_de_trong(self):
        self.assert_invalid(with_(so_buoi_vang=""), "so_buoi_vang", "để trống")

    def test_vang_vuot_tong_so_buoi(self):
        self.assert_invalid(with_(so_buoi_vang=str(bl.TONG_SO_BUOI + 1)), "so_buoi_vang", "tổng số buổi")
        self.assertTrue(vd.validate_student_data(with_(so_buoi_vang=str(bl.TONG_SO_BUOI)))[0])

    def test_vang_3_0_chap_nhan(self):
        cleaned, errors = vd.check_student_data(with_(so_buoi_vang=3.0))
        self.assertEqual(errors, {})
        self.assertEqual(cleaned["so_buoi_vang"], 3)

    def test_ma_so_rong_trung_sai_dinh_dang(self):
        self.assert_invalid(with_(ma_so=""), "ma_so", "để trống")
        _, errors = vd.check_student_data(with_(ma_so="sv001"), existing_ids=["SV001"])
        self.assertIn("đã tồn tại", errors["ma_so"])  # trùng không phân biệt hoa/thường
        self.assert_invalid(with_(ma_so="SV 01"), "ma_so", "chỉ gồm")

    def test_ho_ten_lop_rong(self):
        self.assert_invalid(with_(ho_ten=" "), "ho_ten", "để trống")
        self.assert_invalid(with_(lop=""), "lop", "để trống")

    def test_chuan_hoa(self):
        cleaned, _ = vd.check_student_data(with_(ma_so=" sv900 ", ho_ten="  Lê   Văn  A ", lop="ktpm01"))
        self.assertEqual((cleaned["ma_so"], cleaned["ho_ten"], cleaned["lop"]), ("SV900", "Lê Văn A", "KTPM01"))

    def test_bao_tat_ca_loi_cung_luc(self):
        _, errors = vd.check_student_data({"ma_so": "", "diem_chuyen_can": "-1", "so_buoi_vang": "-1"})
        self.assertEqual(len(errors), 7)

    def test_validate_records_phat_hien_trung_trong_file(self):
        valid, problems = vd.validate_records([VALID, VALID])
        self.assertEqual(len(valid), 1)
        self.assertEqual(len(problems), 1)
        self.assertTrue(problems[0].startswith("Dòng 3"))


class TestBusinessLogic(unittest.TestCase):
    def test_cong_thuc_diem(self):
        # Kế hoạch nhóm: CC 10% + GK 30% + CK 60%
        self.assertEqual(bl.calculate_final_score(8.5, 7.0, 8.0), 7.75)
        self.assertEqual(bl.calculate_final_score(9.0, 8.5, 9.2), 8.97)
        self.assertEqual(bl.calculate_final_score(10, 0, 0), 1.0)
        self.assertEqual(bl.calculate_final_score(0, 0, 10), 6.0)
        self.assertEqual(bl.calculate_final_score(10, 10, 10), 10.0)
        self.assertEqual(bl.calculate_final_score(0, 0, 0), 0.0)

    def test_lam_tron_half_up(self):
        # 7*0.1 + 7.15*0.3 + 7*0.6 = 0.7 + 2.145 + 4.2 = 7.045 -> làm tròn lên 7.05 (float thường cho 7.04)
        self.assertEqual(bl.calculate_final_score(7.0, 7.15, 7.0), 7.05)

    def test_thieu_diem_tra_nan(self):
        self.assertTrue(math.isnan(bl.calculate_final_score(None, 7, 8)))

    def test_xep_loai_bien(self):
        cases = {  # 4 mức theo kế hoạch nhóm
            10: "Giỏi", 8.0: "Giỏi", 7.99: "Khá", 6.5: "Khá", 6.49: "Trung bình",
            5.0: "Trung bình", 4.99: "Yếu", 0: "Yếu",
        }
        for score, expected in cases.items():
            self.assertEqual(bl.classify_performance(score), expected, score)
        self.assertEqual(bl.classify_performance(float("nan")), bl.CHUA_XAC_DINH)

    def row(self, cc=8, gk=8, ck=8, vang=0):
        return {"diem_chuyen_can": cc, "diem_giua_ky": gk, "diem_cuoi_ky": ck, "so_buoi_vang": vang}

    def test_khong_canh_bao(self):
        self.assertEqual(bl.check_warning(self.row()), [])
        # Điểm đúng 4.0 và vắng đúng 20% (3/15 buổi) -> chưa bị cảnh báo
        self.assertFalse(bl.is_warning(self.row(cc=4, gk=4, ck=4, vang=3)))

    def test_nguong_vang_20_phan_tram(self):
        self.assertEqual(bl.TONG_SO_BUOI, 15)
        self.assertEqual(bl.so_buoi_vang_toi_da(), 3.0)
        self.assertEqual(bl.ti_le_vang(3), 20.0)
        self.assertEqual(bl.check_warning(self.row(vang=3)), [])
        self.assertIn("Vắng nhiều", bl.check_warning(self.row(vang=4))[0])  # 26.7% > 20%

    def test_nguong_diem_4(self):
        self.assertIn("Điểm tổng kết", bl.check_warning(self.row(cc=5, gk=4, ck=3.75))[0])  # 3.95
        self.assertEqual(bl.check_warning(self.row(cc=4, gk=4, ck=4)), [])  # 4.00 không cảnh báo

    def test_hoc_luc_yeu_chua_chac_bi_canh_bao(self):
        row = self.row(cc=6.5, gk=4, ck=4.5)  # 4.55: Yếu, chưa đạt, nhưng >= 4.0
        self.assertEqual(bl.classify_performance(bl.calculate_final_score(6.5, 4, 4.5)), "Yếu")
        self.assertFalse(bl.is_warning(row))

    def test_ca_hai_ly_do(self):
        self.assertEqual(len(bl.check_warning(self.row(cc=3, gk=3, ck=3, vang=9))), 2)

    def test_thong_ke_mau(self):
        s = bl.get_statistics(dm._coerce_types(pd.DataFrame(dm.sample_records())))
        self.assertEqual(s["tong_so"], 40)
        self.assertEqual(sum(s["so_luong_xep_loai"].values()), 40)
        self.assertEqual(list(s["so_luong_xep_loai"]), ["Giỏi", "Khá", "Trung bình", "Yếu"])
        self.assertTrue(all(v > 0 for v in s["so_luong_xep_loai"].values()), "Phải có đủ 4 loại học lực")
        self.assertGreaterEqual(s["so_canh_bao"], 8)
        self.assertAlmostEqual(s["ti_le_canh_bao"], s["so_canh_bao"] / 40 * 100, places=1)

    def test_diem_trung_binh_lam_tron_len(self):
        # Lớp CNTT01 có tổng 66.85 / 10 = 6.685 -> phải ra 6.69 (round() mặc định của Python cho 6.68)
        cs = bl.get_class_statistics(dm._coerce_types(pd.DataFrame(dm.sample_records())))
        self.assertEqual(cs.set_index("Lớp").loc["CNTT01", "Điểm TB"], 6.69)
        self.assertEqual(cs.set_index("Lớp").loc["KTPM02", "Điểm TB"], 5.80)

    def test_thong_ke_rong_khong_loi(self):
        s = bl.get_statistics(dm.empty_frame())
        self.assertEqual((s["tong_so"], s["ti_le_dat"], s["diem_trung_binh"]), (0, 0.0, None))
        self.assertTrue(bl.get_class_statistics(dm.empty_frame()).empty)

    def test_phan_bo_diem(self):
        df = dm._coerce_types(pd.DataFrame(dm.sample_records()))
        dist = bl.score_distribution(df)
        self.assertEqual(dist["Số học sinh"].sum(), 40)
        self.assertEqual(int(dist.iloc[9]["Số học sinh"]), 4)  # 9.05, 9.45, 9.55, 10.0 (10 nằm trong khoảng 9–10)


class TestDataManager(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.path = self.tmp / "students.csv"

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_tu_tao_file_mau(self):
        df = dm.load_students(self.path)
        self.assertTrue(self.path.exists())
        self.assertEqual(len(df), 40)
        self.assertEqual(df["lop"].nunique(), 4)

    def test_file_sai_cau_truc(self):
        self.path.write_text("a,b\n1,2\n", encoding="utf-8")
        with self.assertRaises(dm.DataFileError):
            dm.load_students(self.path)

    def test_them_sua_xoa(self):
        dm.load_students(self.path)
        self.assertTrue(dm.add_student(VALID, self.path)[0])
        self.assertEqual(len(dm.load_students(self.path)), 41)

        ok, msg = dm.add_student(VALID, self.path)  # trùng mã
        self.assertFalse(ok)
        self.assertIn("đã tồn tại", msg)

        ok, _ = dm.add_student(with_(ma_so="SV901", diem_cuoi_ky="11"), self.path)  # điểm sai -> không ghi
        self.assertFalse(ok)
        self.assertEqual(len(dm.load_students(self.path)), 41)

        self.assertTrue(dm.update_student("sv900", with_(diem_cuoi_ky="2"), self.path)[0])
        self.assertEqual(dm.get_student("SV900", path=self.path)["diem_cuoi_ky"], 2.0)
        self.assertFalse(dm.update_student("SV900", with_(ma_so="SV001"), self.path)[0])  # đổi sang mã đã có
        self.assertFalse(dm.update_student("KHONGCO", VALID, self.path)[0])

        self.assertTrue(dm.delete_student("SV900", self.path)[0])
        self.assertIsNone(dm.get_student("SV900", path=self.path))
        self.assertFalse(dm.delete_student("SV900", self.path)[0])

    def test_tim_kiem_khong_dau(self):
        df = dm.load_students(self.path)
        self.assertEqual(set(dm.search_students("nguyen", df)["ma_so"]), {"SV001", "SV026"})
        self.assertEqual(set(dm.search_students("Đức", df)["ma_so"]), {"SV004", "SV015", "SV027"})
        self.assertEqual(len(dm.search_students("sv00", df)), 9)
        self.assertEqual(len(dm.search_students("", df)), 40)
        self.assertTrue(dm.search_students("khong ai ten nay", df).empty)

    def test_nhap_file_csv(self):
        fixtures = Path(__file__).parent / "fixtures"
        with open(fixtures / "invalid_students.csv", "rb") as fh:
            df, errors = dm.parse_uploaded_csv(fh)
        self.assertIsNone(df)
        self.assertEqual(len(errors), 10)  # 11 dòng, chỉ 1 dòng hợp lệ
        with open(fixtures / "valid_students.csv", "rb") as fh:
            df, errors = dm.parse_uploaded_csv(fh)
        self.assertEqual((len(df), errors), (3, []))

    def test_goi_y_ma_moi(self):
        self.assertEqual(dm.suggest_next_id(dm.load_students(self.path)), "SV041")


if __name__ == "__main__":
    unittest.main()
