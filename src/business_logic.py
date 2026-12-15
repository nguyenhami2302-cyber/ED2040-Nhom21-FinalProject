"""
business_logic.py — Quy tắc nghiệp vụ giáo dục (người phụ trách: Hà Mi).

Các quy tắc lấy theo KẾ HOẠCH TRIỂN KHAI DỰ ÁN NHÓM 21. Mọi con số nằm ở khối
CẤU HÌNH bên dưới (đánh dấu # CUSTOMIZABLE). Nhóm chỉ cần sửa khối này; giao diện,
nhãn biểu đồ và lý do cảnh báo tự cập nhật theo.

Hàm chính:
  calculate_final_score(cc, gk, ck) -> float
  classify_performance(score)       -> str
  check_warning(row)                -> list[str]  (rỗng = không cảnh báo; dùng được như bool)
  get_statistics(df)                -> dict
  enrich_dataframe(df)              -> DataFrame có thêm cột tính toán
"""

from __future__ import annotations

import math
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

import pandas as pd

# =============================== CẤU HÌNH NGHIỆP VỤ ===============================
# Điểm tổng kết = Chuyên cần 10% + Giữa kỳ 30% + Cuối kỳ 60%  (theo kế hoạch)  # CUSTOMIZABLE
TRONG_SO = {
    "diem_chuyen_can": 0.1,
    "diem_giua_ky": 0.3,
    "diem_cuoi_ky": 0.6,
}
SO_CHU_SO_LAM_TRON = 2  # làm tròn điểm tổng kết (kiểu 0.5 làm tròn lên)       # CUSTOMIZABLE

# Xếp loại 4 mức (theo kế hoạch): (ngưỡng tối thiểu, tên), sắp từ CAO xuống THẤP  # CUSTOMIZABLE
THANG_XEP_LOAI = [
    (8.0, "Giỏi"),
    (6.5, "Khá"),
    (5.0, "Trung bình"),
    (0.0, "Yếu"),
]

# Kế hoạch có "tỉ lệ đạt" nhưng CHƯA ghi điểm đạt -> đề xuất 5.0 (= ngưỡng Trung bình)  # CUSTOMIZABLE
NGUONG_DAT = 5.0

# Kế hoạch ghi "vắng quá 20% tổng số buổi" nhưng CHƯA ghi tổng số buổi -> đề xuất 15  # CUSTOMIZABLE
TONG_SO_BUOI = 15

# Cảnh báo học vụ khi vi phạm ÍT NHẤT MỘT điều kiện (theo kế hoạch)              # CUSTOMIZABLE
NGUONG_CANH_BAO = {
    "diem_tong_ket_duoi": 4.0,  # điểm tổng kết < 4.0
    "ti_le_vang_vuot": 0.20,  # số buổi vắng > 20% tổng số buổi
}
# ==================================================================================

CHUA_XAC_DINH = "Chưa xác định"
XEP_LOAI_ORDER = [ten for _, ten in THANG_XEP_LOAI]


def _check_config() -> None:
    """Báo lỗi sớm nếu nhóm cấu hình sai (tránh tính điểm sai âm thầm)."""
    tong = sum(Decimal(str(w)) for w in TRONG_SO.values())
    if tong != Decimal("1"):
        raise ValueError(f"Tổng trọng số TRONG_SO phải bằng 1.0 (hiện là {tong}).")
    nguong = [n for n, _ in THANG_XEP_LOAI]
    if nguong != sorted(nguong, reverse=True):
        raise ValueError("THANG_XEP_LOAI phải sắp theo ngưỡng giảm dần.")
    if not (isinstance(TONG_SO_BUOI, int) and TONG_SO_BUOI > 0):
        raise ValueError("TONG_SO_BUOI phải là số nguyên dương.")


_check_config()


# ------------------------------------------------------------------ ngưỡng vắng
def so_buoi_vang_toi_da() -> float:
    """Số buổi vắng tối đa CHƯA bị cảnh báo: 20% × 15 = 3 buổi (vắng 4 buổi mới bị cảnh báo)."""
    return float(Decimal(TONG_SO_BUOI) * Decimal(str(NGUONG_CANH_BAO["ti_le_vang_vuot"])))


def ti_le_vang(so_buoi_vang: Any) -> float:
    """Tỉ lệ vắng (%) so với tổng số buổi."""
    vang = _to_float(so_buoi_vang)
    return math.nan if math.isnan(vang) else round(vang / TONG_SO_BUOI * 100, 1)


def nhan_quy_tac() -> dict[str, str]:
    """Nhãn ngắn của các điều kiện cảnh báo — sinh từ cấu hình nên luôn khớp ngưỡng."""
    n = NGUONG_CANH_BAO
    return {
        "diem_thap": f"Điểm tổng kết < {n['diem_tong_ket_duoi']:.1f}",
        "vang_nhieu": f"Vắng > {n['ti_le_vang_vuot']:.0%} số buổi",
    }


# ------------------------------------------------------------------ tiện ích
def _to_float(value: Any) -> float:
    """Chuyển về float; giá trị rỗng/không hợp lệ -> NaN."""
    try:
        if value is None or (pd.api.types.is_scalar(value) and pd.isna(value)):
            return math.nan
        return float(value)
    except (TypeError, ValueError):
        return math.nan


def _get(row: Any, key: str) -> Any:
    """Đọc giá trị từ dict hoặc pandas Series."""
    try:
        return row[key]
    except (KeyError, IndexError, TypeError):
        return None


def _round(value: Decimal) -> float:
    quantum = Decimal(1).scaleb(-SO_CHU_SO_LAM_TRON)  # 0.01 khi làm tròn 2 chữ số
    return float(value.quantize(quantum, rounding=ROUND_HALF_UP))


# ------------------------------------------------------------------ điểm tổng kết
def calculate_final_score(cc: Any, gk: Any, ck: Any) -> float:
    """Điểm tổng kết = CC×0.1 + GK×0.3 + CK×0.6, làm tròn 2 chữ số.

    Tính bằng Decimal để tránh sai số dấu phẩy động. Trả NaN nếu thiếu điểm.
    """
    values = [_to_float(cc), _to_float(gk), _to_float(ck)]
    if any(math.isnan(v) for v in values):
        return math.nan
    weights = [TRONG_SO["diem_chuyen_can"], TRONG_SO["diem_giua_ky"], TRONG_SO["diem_cuoi_ky"]]
    total = sum(Decimal(str(v)) * Decimal(str(w)) for v, w in zip(values, weights))
    return _round(total)


# ------------------------------------------------------------------ xếp loại
def classify_performance(score: Any) -> str:
    """Xếp loại học lực: Giỏi / Khá / Trung bình / Yếu."""
    value = _to_float(score)
    if math.isnan(value):
        return CHUA_XAC_DINH
    for nguong, ten in THANG_XEP_LOAI:
        if value >= nguong:
            return ten
    return THANG_XEP_LOAI[-1][1]


def is_pass(score: Any) -> bool:
    value = _to_float(score)
    return not math.isnan(value) and value >= NGUONG_DAT


# ------------------------------------------------------------------ cảnh báo
def _evaluate_rules(row: Any) -> list[tuple[str, str]]:
    """Trả về [(mã_quy_tắc, lý_do_chi_tiết), ...] cho các điều kiện bị vi phạm."""
    n = NGUONG_CANH_BAO
    cc = _to_float(_get(row, "diem_chuyen_can"))
    gk = _to_float(_get(row, "diem_giua_ky"))
    ck = _to_float(_get(row, "diem_cuoi_ky"))
    vang = _to_float(_get(row, "so_buoi_vang"))
    final = _to_float(_get(row, "diem_tong_ket"))
    if math.isnan(final):
        final = calculate_final_score(cc, gk, ck)

    found: list[tuple[str, str]] = []
    if final < n["diem_tong_ket_duoi"]:
        found.append(("diem_thap", f"Điểm tổng kết thấp ({final:.2f} < {n['diem_tong_ket_duoi']:.1f})"))
    if vang > so_buoi_vang_toi_da():
        found.append((
            "vang_nhieu",
            f"Vắng nhiều ({int(vang)}/{TONG_SO_BUOI} buổi = {ti_le_vang(vang):g}%, vượt {n['ti_le_vang_vuot']:.0%})",
        ))
    # So sánh với NaN luôn False, nên dữ liệu thiếu không bị tính là vi phạm -> báo riêng.
    if any(math.isnan(v) for v in (cc, gk, ck, vang)):
        found.append(("du_lieu_loi", "Dữ liệu thiếu hoặc sai – cần kiểm tra lại"))
    return found


def check_warning(row: Any) -> list[str]:
    """Danh sách lý do cảnh báo của một học sinh (dict hoặc pandas Series).

    Danh sách rỗng = không bị cảnh báo, nên có thể dùng trực tiếp: `if check_warning(row): ...`
    """
    return [detail for _, detail in _evaluate_rules(row)]


def is_warning(row: Any) -> bool:
    return bool(check_warning(row))


# ------------------------------------------------------------------ bảng đã tính toán
COMPUTED_COLUMNS = [
    "diem_tong_ket",
    "xep_loai",
    "dat",
    "ti_le_vang",
    "canh_bao",
    "so_ly_do",
    "ly_do_canh_bao",
    "ma_quy_tac",
]


def enrich_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Thêm các cột tính toán: điểm tổng kết, xếp loại, đạt, tỉ lệ vắng, cảnh báo, lý do.

    Các cột này KHÔNG lưu vào CSV — luôn tính lại từ điểm gốc nên không bao giờ lệch.
    """
    out = df.copy()
    if out.empty:
        for col in COMPUTED_COLUMNS:
            out[col] = pd.Series(dtype="object")
        return out

    out["diem_tong_ket"] = [
        calculate_final_score(cc, gk, ck)
        for cc, gk, ck in zip(out["diem_chuyen_can"], out["diem_giua_ky"], out["diem_cuoi_ky"])
    ]
    out["xep_loai"] = out["diem_tong_ket"].map(classify_performance)
    out["dat"] = out["diem_tong_ket"].map(is_pass)
    out["ti_le_vang"] = out["so_buoi_vang"].map(ti_le_vang)
    rules = [_evaluate_rules(row) for _, row in out.iterrows()]
    out["ma_quy_tac"] = [[code for code, _ in r] for r in rules]
    out["ly_do_canh_bao"] = ["; ".join(detail for _, detail in r) for r in rules]
    out["so_ly_do"] = [len(r) for r in rules]
    out["canh_bao"] = out["so_ly_do"] > 0
    return out


def _ensure_enriched(df: pd.DataFrame) -> pd.DataFrame:
    return df if "diem_tong_ket" in df.columns and "ma_quy_tac" in df.columns else enrich_dataframe(df)


# ------------------------------------------------------------------ thống kê
def get_statistics(df: pd.DataFrame) -> dict:
    """Thống kê tổng hợp. Tỉ lệ trả về dạng PHẦN TRĂM (vd 72.5 nghĩa là 72,5%).

    Khóa: tong_so, diem_trung_binh, diem_cao_nhat, diem_thap_nhat, so_luong_xep_loai,
          so_dat, ti_le_dat, so_canh_bao, ti_le_canh_bao, so_canh_bao_theo_ly_do
    """
    data = _ensure_enriched(df)
    tong = int(len(data))
    scores = pd.to_numeric(data["diem_tong_ket"], errors="coerce").dropna() if tong else pd.Series(dtype=float)

    so_luong = {ten: 0 for ten in XEP_LOAI_ORDER}
    if tong:
        for ten, dem in data["xep_loai"].value_counts().items():
            so_luong[ten] = int(dem)
    if not so_luong.get(CHUA_XAC_DINH):
        so_luong.pop(CHUA_XAC_DINH, None)

    nhan = nhan_quy_tac()
    theo_ly_do = {label: 0 for label in nhan.values()}
    if tong:
        for codes in data["ma_quy_tac"]:
            for code in codes:
                if code in nhan:
                    theo_ly_do[nhan[code]] += 1

    so_dat = int(data["dat"].sum()) if tong else 0
    so_canh_bao = int(data["canh_bao"].sum()) if tong else 0

    def pct(x: int) -> float:
        return round(x / tong * 100, 1) if tong else 0.0

    # Trung bình tính bằng Decimal + làm tròn 0.5 lên (round() của Python cho 6.685 -> 6.68 là sai quy tắc)
    diem_tb = _round(sum(Decimal(str(x)) for x in scores) / len(scores)) if len(scores) else None

    return {
        "tong_so": tong,
        "diem_trung_binh": diem_tb,
        "diem_cao_nhat": float(scores.max()) if len(scores) else None,
        "diem_thap_nhat": float(scores.min()) if len(scores) else None,
        "so_luong_xep_loai": so_luong,
        "so_dat": so_dat,
        "ti_le_dat": pct(so_dat),
        "so_canh_bao": so_canh_bao,
        "ti_le_canh_bao": pct(so_canh_bao),
        "so_canh_bao_theo_ly_do": theo_ly_do,
    }


def get_class_statistics(df: pd.DataFrame) -> pd.DataFrame:
    """Thống kê theo từng lớp: sĩ số, điểm TB, tỉ lệ đạt (%), số cảnh báo."""
    data = _ensure_enriched(df)
    cols = ["Lớp", "Sĩ số", "Điểm TB", "Tỉ lệ đạt (%)", "Số cảnh báo"]
    if data.empty:
        return pd.DataFrame(columns=cols)
    rows = []
    for lop, nhom in data.groupby("lop", sort=True):
        s = get_statistics(nhom)
        rows.append([lop, s["tong_so"], s["diem_trung_binh"], s["ti_le_dat"], s["so_canh_bao"]])
    return pd.DataFrame(rows, columns=cols)


def score_distribution(df: pd.DataFrame) -> pd.DataFrame:
    """Số học sinh theo khoảng điểm 1 đơn vị: [0–1), [1–2), …, [9–10]."""
    data = _ensure_enriched(df)
    labels = [f"{i}–{i + 1}" for i in range(10)]
    counts = [0] * 10
    for score in pd.to_numeric(data.get("diem_tong_ket", pd.Series(dtype=float)), errors="coerce").dropna():
        counts[min(int(math.floor(score)), 9)] += 1
    return pd.DataFrame({"Khoảng điểm": labels, "Số học sinh": counts, "Cận dưới": list(range(10))})
