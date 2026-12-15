"""
data_manager.py — Đọc/ghi CSV và CRUD học sinh (người phụ trách: Hà Mi).

Nguyên tắc:
  - CSV chỉ lưu 7 cột gốc; cột tính toán (điểm tổng kết, xếp loại…) KHÔNG lưu.
  - Mọi thao tác ghi đều kiểm tra hợp lệ trước; lỗi -> (False, "thông báo"), không ghi file.
  - Ghi file an toàn: ghi ra file tạm rồi thay thế, tránh hỏng file nếu bị ngắt giữa chừng.
  - File không tồn tại / rỗng -> tự tạo lại từ dữ liệu mẫu (src/sample_data.py).
  - Mã hóa utf-8-sig: mở bằng Excel vẫn hiển thị đúng tiếng Việt.
  - Mã hóa utf-8-sig: mở bằng Excel vẫn hiển thị đúng tiếng Việt.
   - Đã hoàn thiện kiểm tra nguyên tử (atomic write) và chuẩn hóa dữ liệu đầu ra cho Nhóm 21.
"""

from __future__ import annotations

import io
import os
import tempfile
import unicodedata
from pathlib import Path
from typing import Any

import pandas as pd

from src.sample_data import COLUMNS, sample_records
from src.validators import check_student_data, format_errors, normalize_ma_so, validate_records

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PATH = PROJECT_ROOT / "data" / "students.csv"
ENCODING = "utf-8-sig"
NUMERIC_COLUMNS = ["diem_chuyen_can", "diem_giua_ky", "diem_cuoi_ky", "so_buoi_vang"]
TEXT_COLUMNS = ["ma_so", "ho_ten", "lop"]


class DataFileError(Exception):
    """File dữ liệu tồn tại nhưng không đọc được (sai cấu trúc, sai mã hóa…)."""


# ------------------------------------------------------------------ chuẩn hóa kiểu
def _coerce_types(df: pd.DataFrame) -> pd.DataFrame:
    """Đưa DataFrame về đúng 7 cột, đúng kiểu. Giá trị sai kiểu -> NaN (để báo lỗi sau)."""
    out = df.reindex(columns=COLUMNS).copy()
    for col in TEXT_COLUMNS:
        out[col] = out[col].map(lambda v: "" if v is None or (not isinstance(v, str) and pd.isna(v)) else str(v).strip())
    out["ma_so"] = out["ma_so"].str.upper()
    for col in NUMERIC_COLUMNS:
        text = out[col].astype("string").str.strip().str.replace(",", ".", regex=False)
        out[col] = pd.to_numeric(text, errors="coerce").astype("float64")
    vang = out["so_buoi_vang"]
    if vang.dropna().map(float.is_integer).all():
        out["so_buoi_vang"] = vang.astype("Int64")
    return out.reset_index(drop=True)


def empty_frame() -> pd.DataFrame:
    return _coerce_types(pd.DataFrame(columns=COLUMNS))


# ------------------------------------------------------------------ đọc / ghi
def create_sample_file(path: str | Path = DEFAULT_PATH) -> pd.DataFrame:
    """Tạo (hoặc ghi đè) file dữ liệu mẫu 40 học sinh."""
    df = _coerce_types(pd.DataFrame(sample_records()))
    save_students(df, path)
    return df


def load_students(path: str | Path = DEFAULT_PATH) -> pd.DataFrame:
    """Đọc danh sách học sinh. Tự tạo file mẫu nếu file chưa có hoặc rỗng.

    Ném DataFileError (thông báo tiếng Việt) nếu file sai cấu trúc.
    """
    path = Path(path)
    if not path.exists() or path.stat().st_size == 0:
        return create_sample_file(path)
    try:
        raw = pd.read_csv(path, dtype=str, keep_default_na=False, encoding=ENCODING)
    except pd.errors.EmptyDataError:
        return create_sample_file(path)
    except UnicodeDecodeError as exc:
        raise DataFileError("File CSV không ở mã hóa UTF-8. Hãy lưu lại file với mã hóa UTF-8.") from exc
    except pd.errors.ParserError as exc:
        raise DataFileError(f"File CSV bị lỗi định dạng: {exc}") from exc

    raw.columns = [str(c).strip() for c in raw.columns]
    missing = [c for c in COLUMNS if c not in raw.columns]
    if missing:
        raise DataFileError("File CSV thiếu cột: " + ", ".join(missing) + ". Cần đủ: " + ", ".join(COLUMNS))
    return _coerce_types(raw)


def save_students(df: pd.DataFrame, path: str | Path = DEFAULT_PATH) -> None:
    """Ghi DataFrame (chỉ 7 cột gốc) ra CSV theo kiểu an toàn (file tạm -> thay thế)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = df.reindex(columns=COLUMNS)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tmp_", suffix=".csv")
    try:
        with os.fdopen(fd, "w", encoding=ENCODING, newline="") as fh:
            data.to_csv(fh, index=False)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def _safe_save(df: pd.DataFrame, path: str | Path) -> str | None:
    """Ghi file; trả về thông báo lỗi (nếu có) thay vì để ứng dụng bị dừng."""
    try:
        save_students(df, path)
        return None
    except OSError as exc:
        return f"Không thể ghi file dữ liệu: {exc}"


def _find_index(df: pd.DataFrame, ma_so: Any) -> int | None:
    key = normalize_ma_so(ma_so)
    matches = df.index[df["ma_so"].str.upper() == key]
    return int(matches[0]) if len(matches) else None


# ------------------------------------------------------------------ CRUD
def add_student(data: dict, path: str | Path = DEFAULT_PATH) -> tuple[bool, str]:
    """Thêm học sinh mới. Trả về (thành_công, thông_báo)."""
    df = load_students(path)
    cleaned, errors = check_student_data(data, existing_ids=df["ma_so"])
    if errors:
        return False, format_errors(errors)
    df = pd.concat([df, _coerce_types(pd.DataFrame([cleaned]))], ignore_index=True)
    if (err := _safe_save(df, path)) is not None:
        return False, err
    return True, f"Đã thêm học sinh {cleaned['ma_so']} – {cleaned['ho_ten']}."


def update_student(ma_so: str, data: dict, path: str | Path = DEFAULT_PATH) -> tuple[bool, str]:
    """Cập nhật học sinh có mã `ma_so`. Cho phép đổi mã số nếu mã mới chưa bị dùng."""
    df = load_students(path)
    idx = _find_index(df, ma_so)
    if idx is None:
        return False, f"Không tìm thấy học sinh có mã {normalize_ma_so(ma_so)}."
    other_ids = df["ma_so"].drop(index=idx)
    cleaned, errors = check_student_data(data, existing_ids=other_ids)
    if errors:
        return False, format_errors(errors)
    for col in COLUMNS:
        df.at[idx, col] = cleaned[col]
    df = _coerce_types(df)
    if (err := _safe_save(df, path)) is not None:
        return False, err
    old = normalize_ma_so(ma_so)
    suffix = f" (đổi mã {old} → {cleaned['ma_so']})" if cleaned["ma_so"] != old else ""
    return True, f"Đã cập nhật học sinh {cleaned['ma_so']} – {cleaned['ho_ten']}{suffix}."


def delete_student(ma_so: str, path: str | Path = DEFAULT_PATH) -> tuple[bool, str]:
    """Xóa học sinh theo mã số."""
    df = load_students(path)
    idx = _find_index(df, ma_so)
    if idx is None:
        return False, f"Không tìm thấy học sinh có mã {normalize_ma_so(ma_so)}."
    ten = df.at[idx, "ho_ten"]
    df = df.drop(index=idx).reset_index(drop=True)
    if (err := _safe_save(df, path)) is not None:
        return False, err
    return True, f"Đã xóa học sinh {normalize_ma_so(ma_so)} – {ten}."


def get_student(ma_so: str, df: pd.DataFrame | None = None, path: str | Path = DEFAULT_PATH) -> dict | None:
    """Lấy một học sinh theo mã (không phân biệt hoa/thường). Không thấy -> None."""
    data = load_students(path) if df is None else df
    idx = _find_index(data, ma_so)
    return None if idx is None else data.loc[idx].to_dict()


# ------------------------------------------------------------------ tìm kiếm
def remove_accents(text: Any) -> str:
    """'Nguyễn Đức' -> 'nguyen duc' (để tìm kiếm không cần gõ dấu)."""
    s = unicodedata.normalize("NFD", str(text))
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return s.replace("đ", "d").replace("Đ", "D").lower().strip()


def search_students(
    keyword: str, df: pd.DataFrame | None = None, path: str | Path = DEFAULT_PATH
) -> pd.DataFrame:
    """Tìm theo mã số hoặc họ tên; không phân biệt hoa/thường, có dấu/không dấu.

    Từ khóa rỗng -> trả về toàn bộ danh sách.
    """
    data = load_students(path) if df is None else df
    key = " ".join(remove_accents(keyword or "").split())
    if not key:
        return data.copy()
    ma = data["ma_so"].map(remove_accents)
    ten = data["ho_ten"].map(lambda t: " ".join(remove_accents(t).split()))
    mask = ma.str.contains(key, regex=False) | ten.str.contains(key, regex=False)
    return data[mask].copy()


# ------------------------------------------------------------------ nhập / xuất / khôi phục
def find_invalid_rows(df: pd.DataFrame) -> list[str]:
    """Kiểm tra lại dữ liệu đang có (phòng trường hợp file bị sửa tay sai quy tắc)."""
    return validate_records(df.reindex(columns=COLUMNS).to_dict("records"))[1]


def parse_uploaded_csv(file: Any) -> tuple[pd.DataFrame | None, list[str]]:
    """Đọc + kiểm tra file CSV tải lên. Hợp lệ hoàn toàn -> (DataFrame, []); ngược lại (None, lỗi)."""
    try:
        content = file.getvalue() if hasattr(file, "getvalue") else file.read()
        if isinstance(content, bytes):
            content = content.decode(ENCODING)
        raw = pd.read_csv(io.StringIO(content), dtype=str, keep_default_na=False)
    except UnicodeDecodeError:
        return None, ["File không ở mã hóa UTF-8."]
    except (pd.errors.EmptyDataError, pd.errors.ParserError) as exc:
        return None, [f"Không đọc được file CSV: {exc}"]

    raw.columns = [str(c).strip() for c in raw.columns]
    missing = [c for c in COLUMNS if c not in raw.columns]
    if missing:
        return None, ["File thiếu cột: " + ", ".join(missing) + ". Cần đủ: " + ", ".join(COLUMNS)]
    if raw.empty:
        return None, ["File không có dòng dữ liệu nào."]

    valid, problems = validate_records(raw[COLUMNS].to_dict("records"))
    if problems:
        return None, problems
    return _coerce_types(pd.DataFrame(valid)), []


def replace_all_students(df: pd.DataFrame, path: str | Path = DEFAULT_PATH) -> tuple[bool, str]:
    """Thay toàn bộ dữ liệu (sau khi đã kiểm tra bằng parse_uploaded_csv)."""
    if (err := _safe_save(_coerce_types(df), path)) is not None:
        return False, err
    return True, f"Đã nhập {len(df)} học sinh từ file CSV."


def reset_to_sample(path: str | Path = DEFAULT_PATH) -> tuple[bool, str]:
    try:
        df = create_sample_file(path)
    except OSError as exc:
        return False, f"Không thể ghi file dữ liệu: {exc}"
    return True, f"Đã khôi phục dữ liệu mẫu ({len(df)} học sinh)."


def suggest_next_id(df: pd.DataFrame, prefix: str = "SV") -> str:
    """Gợi ý mã số kế tiếp, vd đang có SV001…SV040 -> 'SV041'."""
    nums = df["ma_so"].str.extract(rf"^{prefix}(\d+)$")[0].dropna().astype(int) if len(df) else []
    return f"{prefix}{(max(nums) if len(nums) else 0) + 1:03d}"


def to_csv_bytes(df: pd.DataFrame) -> bytes:
    """Xuất DataFrame thành bytes CSV (utf-8-sig) cho nút tải xuống."""
    return df.to_csv(index=False).encode(ENCODING)
