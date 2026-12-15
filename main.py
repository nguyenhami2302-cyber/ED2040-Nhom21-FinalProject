"""
main.py — Điểm bắt đầu chương trình (Nhóm 21).

Cách dùng:
  python main.py                      Mở giao diện web Streamlit (giống: streamlit run app.py)
  python main.py report               Tính kết quả từ data/students.csv, ghi vào output_examples/
  python main.py report -i <file.csv> -o <thư_mục>
                                      Tính kết quả cho một file CSV bất kỳ
  python main.py check -i <file.csv>  Chỉ kiểm tra file CSV, liệt kê dòng lỗi

Mã thoát: 0 = thành công, 1 = lỗi đầu vào (file không tồn tại, rỗng, thiếu cột, sai định dạng, có dòng lỗi).
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from src import business_logic as bl  # noqa: E402
from src import data_manager as dm  # noqa: E402

DEFAULT_INPUT = ROOT / "data" / "students.csv"
DEFAULT_OUTPUT = ROOT / "output_examples"


def read_checked(path: Path):
    """Đọc + kiểm tra file CSV. Trả về (DataFrame hợp lệ, danh sách lỗi)."""
    if not path.exists():
        return None, [f"Không tìm thấy file: {path}"]
    if path.stat().st_size == 0:
        return None, [f"File rỗng (0 byte): {path}"]
    with open(path, "rb") as fh:
        return dm.parse_uploaded_csv(fh)


def cmd_check(args) -> int:
    df, errors = read_checked(Path(args.input))
    if errors:
        print(f"❌ File {args.input} KHÔNG hợp lệ ({len(errors)} lỗi):")
        for e in errors:
            print("  -", e)
        return 1
    print(f"✅ File {args.input} hợp lệ: {len(df)} học sinh.")
    return 0


def cmd_report(args) -> int:
    df, errors = read_checked(Path(args.input))
    if errors:
        print(f"❌ Không thể tạo báo cáo vì file {args.input} có lỗi:")
        for e in errors:
            print("  -", e)
        return 1
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    enriched = bl.enrich_dataframe(df)
    cols = dm.COLUMNS + ["diem_tong_ket", "xep_loai", "dat", "ti_le_vang", "canh_bao", "ly_do_canh_bao"]
    full = enriched[cols].copy()
    full["dat"] = full["dat"].map({True: "Đạt", False: "Không đạt"})
    full["canh_bao"] = full["canh_bao"].map({True: "Có", False: "Không"})
    full.to_csv(out / "ket_qua_day_du.csv", index=False, encoding=dm.ENCODING)
    full[full["canh_bao"] == "Có"].to_csv(out / "danh_sach_canh_bao.csv", index=False, encoding=dm.ENCODING)
    bl.get_class_statistics(enriched).to_csv(out / "thong_ke_theo_lop.csv", index=False, encoding=dm.ENCODING)

    s = bl.get_statistics(enriched)
    lines = [
        "BÁO CÁO TỔNG HỢP – Nhóm 21",
        f"Nguồn dữ liệu: {Path(args.input).name}",
        f"Tổng số học sinh: {s['tong_so']}",
        f"Điểm tổng kết trung bình: {s['diem_trung_binh']:.2f} (cao nhất {s['diem_cao_nhat']:.2f}, thấp nhất {s['diem_thap_nhat']:.2f})",
        f"Số đạt: {s['so_dat']} ({s['ti_le_dat']}%)",
        f"Số bị cảnh báo: {s['so_canh_bao']} ({s['ti_le_canh_bao']}%)",
        "Xếp loại: " + " · ".join(f"{k} {v}" for k, v in s["so_luong_xep_loai"].items()),
        "Cảnh báo theo lý do: " + " · ".join(f"{k}: {v}" for k, v in s["so_canh_bao_theo_ly_do"].items()),
    ]
    (out / "thong_ke.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\n✅ Đã ghi 4 file kết quả vào {out}/")
    return 0


def cmd_app(_args) -> int:
    return subprocess.call([sys.executable, "-m", "streamlit", "run", str(ROOT / "app.py")])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Hệ thống quản lý kết quả học tập và cảnh báo học vụ sớm – Nhóm 21")
    sub = parser.add_subparsers(dest="cmd")
    sub.add_parser("app", help="Mở giao diện web (mặc định)")
    p_rep = sub.add_parser("report", help="Tính kết quả và ghi file báo cáo")
    p_rep.add_argument("-i", "--input", default=str(DEFAULT_INPUT))
    p_rep.add_argument("-o", "--output", default=str(DEFAULT_OUTPUT))
    p_chk = sub.add_parser("check", help="Chỉ kiểm tra file CSV")
    p_chk.add_argument("-i", "--input", required=True)
    args = parser.parse_args(argv)
    return {"report": cmd_report, "check": cmd_check}.get(args.cmd, cmd_app)(args)


if __name__ == "__main__":
    sys.exit(main())
