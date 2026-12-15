"""
validators.py — Kiểm tra hợp lệ dữ liệu đầu vào (người phụ trách kiểm thử: Phương).

Quy tắc BẮT BUỘC (vi phạm -> trả lỗi tiếng Việt, không ghi dữ liệu):
  - Mã số: không rỗng, không trùng, chỉ gồm chữ/số/gạch ngang/gạch dưới.
  - Họ tên, Lớp: không rỗng.
  - Điểm chuyên cần / giữa kỳ / cuối kỳ: là số, 0 ≤ điểm ≤ 10, không để trống.
  - Số buổi vắng: số nguyên, 0 ≤ số buổi vắng ≤ tổng số buổi học, không để trống.

Hàm chính:
  validate_student_data(data, existing_ids=None) -> (bool, str)
  check_student_data(data, existing_ids=None)    -> (dữ liệu đã chuẩn hóa, {cột: lỗi})
  validate_records(records)                       -> (bản ghi hợp lệ, danh sách lỗi theo dòng)
"""

from __future__ import annotations

import math
import re
from typing import Any, Iterable

import pandas as pd

from src.business_logic import TONG_SO_BUOI

# ====================== THAM SỐ KIỂM TRA (# CUSTOMIZABLE) ======================
DIEM_MIN = 0.0  # CUSTOMIZABLE
DIEM_MAX = 10.0  # CUSTOMIZABLE
# Số buổi vắng tối đa = tổng số buổi học (TONG_SO_BUOI trong business_logic.py)
MA_SO_PATTERN = re.compile(r"^[A-Z0-9_-]{1,20}$")  # CUSTOMIZABLE: định dạng mã số
HO_TEN_MAX_LEN = 100  # CUSTOMIZABLE
LOP_MAX_LEN = 20  # CUSTOMIZABLE
# ===============================================================================

FIELD_LABELS = {
    "ma_so": "Mã số",
    "ho_ten": "Họ tên",
    "lop": "Lớp",
    "diem_chuyen_can": "Điểm chuyên cần",
    "diem_giua_ky": "Điểm giữa kỳ",
    "diem_cuoi_ky": "Điểm cuối kỳ",
    "so_buoi_vang": "Số buổi vắng",
}
SCORE_FIELDS = ("diem_chuyen_can", "diem_giua_ky", "diem_cuoi_ky")


# ------------------------------------------------------------------ tiện ích
def is_blank(value: Any) -> bool:
    """True nếu giá trị rỗng: None, NaN, pd.NA hoặc chuỗi toàn khoảng trắng."""
    if value is None:
        return True
    if isinstance(value, str):
        return value.strip() == ""
    try:
        return bool(pd.api.types.is_scalar(value) and pd.isna(value))
    except (TypeError, ValueError):
        return False


def _to_number(value: Any) -> float:
    """Chuyển sang float; chấp nhận dấu phẩy thập phân kiểu Việt Nam ('8,5').
    Ném ValueError nếu không phải số."""
    if isinstance(value, bool):  # True/False không được coi là điểm
        raise ValueError
    if isinstance(value, str):
        text = value.strip().replace(" ", "")
        if text.count(",") == 1 and "." not in text:
            text = text.replace(",", ".")
        return float(text)
    return float(value)


def _fmt(value: Any) -> str:
    """Hiển thị lại giá trị người dùng đã nhập trong thông báo lỗi."""
    return str(value).strip()


# ------------------------------------------------------------------ từng trường
def parse_score(value: Any, label: str = "Điểm") -> tuple[float | None, str | None]:
    """Kiểm tra một cột điểm. Trả về (giá_trị_float, None) hoặc (None, thông_báo_lỗi)."""
    if is_blank(value):
        return None, f"{label} không được để trống."
    try:
        number = _to_number(value)
    except (TypeError, ValueError):
        return None, f"{label} phải là số (ví dụ: 7.5) — đang nhập '{_fmt(value)}'."
    if math.isnan(number) or math.isinf(number):
        return None, f"{label} phải là số hợp lệ — đang nhập '{_fmt(value)}'."
    if number < DIEM_MIN:
        return None, f"{label} không được âm — đang nhập {_fmt(value)}."
    if number > DIEM_MAX:
        return None, f"{label} không được lớn hơn {DIEM_MAX:g} — đang nhập {_fmt(value)}."
    return number, None


def parse_absences(value: Any, label: str = "Số buổi vắng") -> tuple[int | None, str | None]:
    """Kiểm tra số buổi vắng: số nguyên ≥ 0."""
    if is_blank(value):
        return None, f"{label} không được để trống."
    try:
        number = _to_number(value)
    except (TypeError, ValueError):
        return None, f"{label} phải là số nguyên (ví dụ: 3) — đang nhập '{_fmt(value)}'."
    if math.isnan(number) or math.isinf(number):
        return None, f"{label} phải là số hợp lệ — đang nhập '{_fmt(value)}'."
    if not float(number).is_integer():
        return None, f"{label} phải là số nguyên, không có phần thập phân — đang nhập {_fmt(value)}."
    number = int(number)
    if number < 0:
        return None, f"{label} không được âm — đang nhập {number}."
    if number > TONG_SO_BUOI:
        return None, f"{label} không được lớn hơn tổng số buổi học ({TONG_SO_BUOI}) — đang nhập {number}."
    return number, None


def normalize_ma_so(value: Any) -> str:
    """Chuẩn hóa mã số: bỏ khoảng trắng 2 đầu, viết HOA (so trùng không phân biệt hoa/thường)."""
    return "" if is_blank(value) else str(value).strip().upper()


def parse_ma_so(value: Any, existing_ids: Iterable[str] | None = None) -> tuple[str | None, str | None]:
    if is_blank(value):
        return None, "Mã số không được để trống."
    ma_so = normalize_ma_so(value)
    if not MA_SO_PATTERN.match(ma_so):
        return None, (
            "Mã số chỉ gồm chữ cái không dấu, chữ số, '-' hoặc '_' (tối đa 20 ký tự) — "
            f"đang nhập '{_fmt(value)}'."
        )
    if existing_ids is not None:
        existing = {normalize_ma_so(x) for x in existing_ids}
        if ma_so in existing:
            return None, f"Mã số {ma_so} đã tồn tại, vui lòng nhập mã khác."
    return ma_so, None


def parse_ho_ten(value: Any) -> tuple[str | None, str | None]:
    if is_blank(value):
        return None, "Họ tên không được để trống."
    ho_ten = " ".join(str(value).split())  # gộp khoảng trắng thừa
    if len(ho_ten) > HO_TEN_MAX_LEN:
        return None, f"Họ tên quá dài (tối đa {HO_TEN_MAX_LEN} ký tự)."
    if any(ch.isdigit() for ch in ho_ten):  # CUSTOMIZABLE: bắt lỗi nhập nhầm cột
        return None, "Họ tên không được chứa chữ số."
    return ho_ten, None


def parse_lop(value: Any) -> tuple[str | None, str | None]:
    if is_blank(value):
        return None, "Lớp không được để trống."
    lop = " ".join(str(value).split()).upper()
    if len(lop) > LOP_MAX_LEN:
        return None, f"Tên lớp quá dài (tối đa {LOP_MAX_LEN} ký tự)."
    return lop, None


# ------------------------------------------------------------------ cả bản ghi
def check_student_data(
    data: dict, existing_ids: Iterable[str] | None = None
) -> tuple[dict, dict[str, str]]:
    """Kiểm tra toàn bộ một học sinh.

    Trả về:
      cleaned: dữ liệu đã chuẩn hóa (mã HOA, điểm float, vắng int) — chỉ dùng khi errors rỗng
      errors : {tên_cột: thông_báo_lỗi}; rỗng nghĩa là hợp lệ
    """
    data = data or {}
    cleaned: dict = {}
    errors: dict[str, str] = {}

    checks = [
        ("ma_so", lambda v: parse_ma_so(v, existing_ids)),
        ("ho_ten", parse_ho_ten),
        ("lop", parse_lop),
        *[(f, lambda v, f=f: parse_score(v, FIELD_LABELS[f])) for f in SCORE_FIELDS],
        ("so_buoi_vang", parse_absences),
    ]
    for field, checker in checks:
        value, error = checker(data.get(field))
        if error:
            errors[field] = error
        else:
            cleaned[field] = value
    return cleaned, errors


def format_errors(errors: dict[str, str] | list[str]) -> str:
    """Ghép các lỗi thành chuỗi nhiều dòng để hiển thị."""
    items = errors.values() if isinstance(errors, dict) else errors
    return "\n".join(f"• {msg}" for msg in items)


def validate_student_data(data: dict, existing_ids: Iterable[str] | None = None) -> tuple[bool, str]:
    """Hàm kiểm tra chính theo đặc tả: trả về (True, "") hoặc (False, "lý do lỗi").

    existing_ids: danh sách mã số đã có để kiểm tra trùng (bỏ qua nếu None).
    """
    _, errors = check_student_data(data, existing_ids)
    if errors:
        return False, format_errors(errors)
    return True, ""


def validate_records(records: list[dict]) -> tuple[list[dict], list[str]]:
    """Kiểm tra nhiều bản ghi (file CSV tải lên / file dữ liệu bị sửa tay).

    Phát hiện cả mã số trùng NGAY TRONG file. Số dòng tính như trong Excel
    (dòng 1 là tiêu đề, dữ liệu bắt đầu từ dòng 2).
    """
    seen: set[str] = set()
    valid: list[dict] = []
    problems: list[str] = []
    for line_no, record in enumerate(records, start=2):
        cleaned, errors = check_student_data(record, existing_ids=seen)
        if errors:
            ma = normalize_ma_so(record.get("ma_so")) or "chưa có mã"
            problems.append(f"Dòng {line_no} ({ma}): " + " ".join(errors.values()))
        else:
            valid.append(cleaned)
            seen.add(cleaned["ma_so"])
    return valid, problems
