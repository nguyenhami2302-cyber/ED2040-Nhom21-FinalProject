"""# Giao dien ung dung quan ly ket qua hoc tap va canh bao hoc vu Streamlit - Nhom 21
app.py — Giao diện Streamlit: Hệ thống quản lý kết quả học tập và cảnh báo học vụ sớm (Nhóm 21).
Người phụ trách giao diện: Trịnh Tố Uyên.

Chạy:  streamlit run app.py
Mọi logic nghiệp vụ nằm trong src/; file này chỉ lo hiển thị và nhận thao tác người dùng.

Vai trò (theo kế hoạch nhóm):
  - Giáo viên  : nhập và cập nhật điểm — danh sách, thêm, sửa/xóa, tìm kiếm học sinh.
  - Nhà quản lí: xem báo cáo tổng hợp (thống kê + biểu đồ cột) và danh sách cảnh báo.
"""

from __future__ import annotations

import os

import altair as alt
import pandas as pd
import streamlit as st

from src import business_logic as bl
from src import data_manager as dm
from src import validators as vd

st.set_page_config(page_title="Cảnh báo học vụ sớm – Nhóm 21", page_icon="🎓", layout="wide")

# ------------------------------------------------------------------ hằng số giao diện
MAU_CHINH = "#2a78d6"  # xanh: dữ liệu thông thường
MAU_NGUY_CO = "#d03b3b"  # đỏ: chỉ dùng cho "chưa đạt / cảnh báo", luôn đi kèm nhãn chữ

ROLE_TEACHER = "👩‍🏫 Giáo viên"
ROLE_MANAGER = "📈 Nhà quản lý"
PAGE_LIST = "📋 Danh sách học sinh"
PAGE_ADD = "➕ Thêm học sinh"
PAGE_EDIT = "✏️ Sửa / Xóa học sinh"
PAGE_SEARCH = "🔍 Tìm kiếm"
PAGE_REPORT = "📊 Báo cáo tổng hợp"
PAGE_WARNING = "⚠️ Danh sách cảnh báo"
ROLE_PAGES = {
    ROLE_TEACHER: [PAGE_LIST, PAGE_ADD, PAGE_EDIT, PAGE_SEARCH],
    ROLE_MANAGER: [PAGE_REPORT, PAGE_WARNING],
}
ROLE_SECRET = {ROLE_TEACHER: "teacher_password", ROLE_MANAGER: "manager_password"}

FIELDS = list(vd.FIELD_LABELS)  # 7 cột gốc theo đúng thứ tự CSV
PLACEHOLDERS = {
    "ma_so": "VD: SV041",
    "ho_ten": "VD: Nguyễn Văn A",
    "lop": "VD: CNTT01",
    "diem_chuyen_can": "0 – 10, VD: 8.5",
    "diem_giua_ky": "0 – 10, VD: 7",
    "diem_cuoi_ky": "0 – 10, VD: 6.5",
    "so_buoi_vang": f"0 – {bl.TONG_SO_BUOI}, VD: 2",
}
COLS_LIST = [
    "ma_so", "ho_ten", "lop", "diem_chuyen_can", "diem_giua_ky", "diem_cuoi_ky",
    "so_buoi_vang", "diem_tong_ket", "xep_loai", "trang_thai",
]
COLS_WARNING = ["ma_so", "ho_ten", "lop", "diem_tong_ket", "so_buoi_vang", "ti_le_vang", "xep_loai", "ly_do_ngan"]
COLS_WARNING_EXPORT = [
    "ma_so", "ho_ten", "lop", "diem_chuyen_can", "diem_giua_ky", "diem_cuoi_ky", "so_buoi_vang",
    "ti_le_vang", "diem_tong_ket", "xep_loai", "ly_do_canh_bao",
]


# ------------------------------------------------------------------ tiện ích chung
def md(text: str) -> str:
    """Giữ xuống dòng khi hiển thị bằng markdown."""
    return text.replace("\n", "  \n")


def flash(message: str, kind: str = "success") -> None:
    """Lưu thông báo để hiển thị ở lần chạy lại kế tiếp (sau thao tác thêm/sửa/xóa)."""
    st.session_state.setdefault("_flash", []).append((kind, message))


def show_flash() -> None:
    for kind, message in st.session_state.pop("_flash", []):
        {"success": st.success, "error": st.error, "warning": st.warning}.get(kind, st.info)(md(message))


def fmt_value(value) -> str:
    """Đưa giá trị trong DataFrame về chuỗi để điền sẵn vào ô nhập."""
    if vd.is_blank(value):
        return ""
    if isinstance(value, float):
        return f"{value:g}"
    return str(value)


def collect_values(prefix: str) -> dict:
    return {f: st.session_state.get(f"{prefix}_{f}", "") for f in FIELDS}


def clear_fields(prefix: str) -> None:
    for f in FIELDS:
        st.session_state[f"{prefix}_{f}"] = ""
    st.session_state[f"{prefix}_attempted"] = False


def role_password(role: str) -> str | None:
    """Mật khẩu (tùy chọn) của vai trò, lấy từ biến môi trường hoặc st.secrets.
    Không cấu hình -> không yêu cầu mật khẩu (phù hợp chạy demo trên máy)."""
    key = ROLE_SECRET[role]
    if os.environ.get(key.upper()):
        return os.environ[key.upper()]
    try:
        return st.secrets.get(key)
    except Exception:  # chưa có file secrets.toml
        return None


# ------------------------------------------------------------------ dữ liệu
def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Đọc lại CSV ở MỖI lần chạy -> sau CRUD giao diện luôn cập nhật ngay."""
    try:
        raw = dm.load_students()
    except dm.DataFileError as exc:
        st.error(f"Không đọc được file dữ liệu: {exc}")
        if st.button("♻️ Khôi phục dữ liệu mẫu", type="primary"):
            ok, msg = dm.reset_to_sample()
            flash(msg, "success" if ok else "error")
            st.rerun()
        st.stop()
    df = bl.enrich_dataframe(raw)
    df["trang_thai"] = df["canh_bao"].map({True: "⚠️ Cảnh báo", False: "✅ Bình thường"})
    nhan = bl.nhan_quy_tac()
    df["ly_do_ngan"] = df["ma_quy_tac"].map(lambda codes: [nhan.get(c, "Dữ liệu lỗi") for c in codes])
    return raw, df


def column_config(columns: list[str]) -> dict:
    cfg = {
        "ma_so": st.column_config.TextColumn("Mã số"),
        "ho_ten": st.column_config.TextColumn("Họ tên", width="medium"),
        "lop": st.column_config.TextColumn("Lớp"),
        "diem_chuyen_can": st.column_config.NumberColumn("Chuyên cần"),
        "diem_giua_ky": st.column_config.NumberColumn("Giữa kỳ"),
        "diem_cuoi_ky": st.column_config.NumberColumn("Cuối kỳ"),
        "so_buoi_vang": st.column_config.NumberColumn("Số buổi vắng", format="%d"),
        "ti_le_vang": st.column_config.NumberColumn("Tỉ lệ vắng", format="%.0f%%"),
        "diem_tong_ket": st.column_config.NumberColumn("Điểm tổng kết", format="%.2f"),
        "xep_loai": st.column_config.TextColumn("Xếp loại"),
        "trang_thai": st.column_config.TextColumn("Trạng thái"),
        "ly_do_canh_bao": st.column_config.TextColumn("Lý do cảnh báo", width="large"),
        "ly_do_ngan": st.column_config.ListColumn("Lý do cảnh báo", width="large"),
    }
    return {k: v for k, v in cfg.items() if k in columns}


def show_table(df: pd.DataFrame, columns: list[str], max_rows: int = 15) -> None:
    """Bảng dữ liệu; cao vừa đủ max_rows dòng, nhiều hơn thì cuộn."""
    height = 35 * (min(len(df), max_rows) + 1) + 3
    st.dataframe(df[columns], hide_index=True, column_config=column_config(columns), width="stretch", height=height)


def export_bytes(df: pd.DataFrame, columns: list[str]) -> bytes:
    """Xuất bảng đang xem ra CSV với tiêu đề cột tiếng Việt (mở bằng Excel)."""
    labels = {**vd.FIELD_LABELS, "diem_tong_ket": "Điểm tổng kết", "xep_loai": "Xếp loại",
              "trang_thai": "Trạng thái", "ti_le_vang": "Tỉ lệ vắng (%)", "ly_do_canh_bao": "Lý do cảnh báo"}
    return dm.to_csv_bytes(df[columns].rename(columns=labels))


# ------------------------------------------------------------------ biểu đồ cột (Altair)
def _bar(data: pd.DataFrame, x: str, y: str, order: list[str], color: str = MAU_CHINH,
         y_title: str = "Số học sinh") -> alt.Chart:
    base = alt.Chart(data).encode(
        x=alt.X(f"{x}:N", sort=order, axis=alt.Axis(labelAngle=0, title=None)),
        y=alt.Y(f"{y}:Q", title=y_title, axis=alt.Axis(tickMinStep=1)),
        tooltip=[alt.Tooltip(f"{x}:N"), alt.Tooltip(f"{y}:Q")],
    )
    bars = base.mark_bar(color=color, cornerRadiusTopLeft=4, cornerRadiusTopRight=4, size=40)
    labels = base.mark_text(dy=-8).encode(text=alt.Text(f"{y}:Q"))
    return (bars + labels).properties(height=300)


def chart_grades(stats: dict) -> alt.Chart:
    data = pd.DataFrame({"Xếp loại": list(stats["so_luong_xep_loai"]),
                         "Số học sinh": list(stats["so_luong_xep_loai"].values())})
    return _bar(data, "Xếp loại", "Số học sinh", list(data["Xếp loại"]))


def chart_scores(df: pd.DataFrame) -> alt.Chart:
    data = bl.score_distribution(df)
    dat, chua_dat = f"Đạt (≥ {bl.NGUONG_DAT:.1f})", f"Chưa đạt (< {bl.NGUONG_DAT:.1f})"
    data["Kết quả"] = [dat if lo >= bl.NGUONG_DAT else chua_dat for lo in data["Cận dưới"]]
    base = alt.Chart(data).encode(
        x=alt.X("Khoảng điểm:N", sort=list(data["Khoảng điểm"]), axis=alt.Axis(labelAngle=0, title="Khoảng điểm tổng kết")),
        y=alt.Y("Số học sinh:Q", axis=alt.Axis(tickMinStep=1)),
        tooltip=["Khoảng điểm", "Số học sinh", "Kết quả"],
    )
    bars = base.mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, size=28).encode(
        color=alt.Color("Kết quả:N", scale=alt.Scale(domain=[chua_dat, dat], range=[MAU_NGUY_CO, MAU_CHINH]),
                        legend=alt.Legend(orient="top", title=None))
    )
    labels = base.mark_text(dy=-8).encode(text=alt.condition("datum['Số học sinh'] > 0", "Số học sinh:Q", alt.value("")))
    return (bars + labels).properties(height=300)


def chart_class_average(class_stats: pd.DataFrame) -> alt.Chart:
    bars = _bar(class_stats, "Lớp", "Điểm TB", list(class_stats["Lớp"]), y_title="Điểm trung bình")
    rule = alt.Chart(pd.DataFrame({"y": [bl.NGUONG_DAT]})).mark_rule(strokeDash=[4, 4], color="#8a8a85").encode(y="y:Q")
    return (bars + rule).properties(height=300)


def chart_class_warnings(class_stats: pd.DataFrame) -> alt.Chart:
    return _bar(class_stats, "Lớp", "Số cảnh báo", list(class_stats["Lớp"]), color=MAU_NGUY_CO,
                y_title="Số học sinh bị cảnh báo")


# ------------------------------------------------------------------ form nhập học sinh
def render_fields(prefix: str, errors: dict, show_blank_errors: bool, class_hint: str) -> None:
    """Vẽ 7 ô nhập; lỗi hiện ngay dưới từng ô (kiểm tra khi rời ô / nhấn Enter).
    Lỗi 'để trống' chỉ hiện sau khi đã bấm Lưu, tránh báo đỏ khi chưa nhập gì."""

    def field(name: str, help_text: str | None = None) -> None:
        st.text_input(f"{vd.FIELD_LABELS[name]} *", key=f"{prefix}_{name}",
                      placeholder=PLACEHOLDERS[name], help=help_text)
        raw = st.session_state.get(f"{prefix}_{name}", "")
        if name in errors and (show_blank_errors or not vd.is_blank(raw)):
            st.error(errors[name], icon="⚠️")

    c1, c2, c3 = st.columns(3)
    with c1:
        field("ma_so", "Chữ cái không dấu, số, '-' hoặc '_'. Không trùng mã đã có.")
    with c2:
        field("ho_ten")
    with c3:
        field("lop", class_hint)
    c4, c5, c6, c7 = st.columns(4)
    with c4:
        field("diem_chuyen_can", f"Trọng số {bl.TRONG_SO['diem_chuyen_can']:.0%}. Có thể gõ 8,5 hoặc 8.5")
    with c5:
        field("diem_giua_ky", f"Trọng số {bl.TRONG_SO['diem_giua_ky']:.0%}")
    with c6:
        field("diem_cuoi_ky", f"Trọng số {bl.TRONG_SO['diem_cuoi_ky']:.0%}")
    with c7:
        field("so_buoi_vang", f"Tổng {bl.TONG_SO_BUOI} buổi. Vắng quá {bl.so_buoi_vang_toi_da():g} buổi sẽ bị cảnh báo.")


def render_preview(cleaned: dict, errors: dict) -> None:
    """Xem trước điểm tổng kết / xếp loại / cảnh báo trước khi lưu."""
    needed = [*vd.SCORE_FIELDS, "so_buoi_vang"]
    with st.container(border=True):
        st.markdown("**Xem trước kết quả**")
        if any(f in errors for f in needed):
            st.caption("Nhập đủ 3 cột điểm và số buổi vắng hợp lệ để xem trước.")
            return
        final = bl.calculate_final_score(cleaned["diem_chuyen_can"], cleaned["diem_giua_ky"], cleaned["diem_cuoi_ky"])
        reasons = bl.check_warning(cleaned)
        c1, c2, c3 = st.columns(3)
        c1.metric("Điểm tổng kết", f"{final:.2f}")
        c2.metric("Xếp loại", bl.classify_performance(final))
        c3.metric("Trạng thái", "⚠️ Cảnh báo" if reasons else "✅ Bình thường")
        if reasons:
            st.warning("Học sinh này sẽ bị cảnh báo: " + "; ".join(reasons))


def class_hint(df: pd.DataFrame) -> str:
    classes = sorted(df["lop"].dropna().unique())
    return "Các lớp hiện có: " + ", ".join(classes) if classes else "Nhập mã lớp, VD: CNTT01"


# ------------------------------------------------------------------ callback CRUD
def on_add() -> None:
    ok, msg = dm.add_student(collect_values("add"))
    if ok:
        flash(msg)
        clear_fields("add")
    else:
        st.session_state["add_attempted"] = True
        flash("Chưa lưu được, vui lòng sửa các lỗi sau rồi nhập lại:\n" + msg, "error")


def on_update() -> None:
    original = st.session_state.get("edit_loaded")
    values = collect_values("edit")
    ok, msg = dm.update_student(original, values)
    if ok:
        flash(msg)
        st.session_state["edit_selected"] = vd.normalize_ma_so(values["ma_so"])
        st.session_state["edit_loaded"] = None  # nạp lại giá trị đã chuẩn hóa
        st.session_state["edit_attempted"] = False
    else:
        st.session_state["edit_attempted"] = True
        flash("Chưa cập nhật được, vui lòng sửa các lỗi sau rồi nhập lại:\n" + msg, "error")


def on_delete() -> None:
    if not st.session_state.get("delete_confirm"):
        flash("Hãy tích ô xác nhận trước khi xóa.", "warning")
        return
    ok, msg = dm.delete_student(st.session_state.get("edit_selected"))
    flash(msg, "success" if ok else "error")
    if ok:
        st.session_state.pop("edit_selected", None)
        st.session_state["edit_loaded"] = None
    st.session_state["delete_confirm"] = False


def on_import(clean: pd.DataFrame) -> None:
    ok, msg = dm.replace_all_students(clean)
    flash(msg, "success" if ok else "error")
    st.session_state["upload_key"] = st.session_state.get("upload_key", 0) + 1  # làm trống ô tải file


def on_reset() -> None:
    if not st.session_state.get("reset_confirm"):
        flash("Hãy tích ô xác nhận trước khi khôi phục dữ liệu mẫu.", "warning")
        return
    ok, msg = dm.reset_to_sample()
    flash(msg, "success" if ok else "error")
    st.session_state["reset_confirm"] = False
    st.session_state["edit_loaded"] = None


# ------------------------------------------------------------------ trang Giáo viên
def page_list(raw: pd.DataFrame, df: pd.DataFrame) -> None:
    st.header(PAGE_LIST)
    f1, f2, f3 = st.columns(3)
    lop = f1.multiselect("Lọc theo lớp", sorted(df["lop"].unique()), placeholder="Tất cả lớp")
    loai = f2.multiselect("Lọc theo xếp loại", bl.XEP_LOAI_ORDER, placeholder="Tất cả xếp loại")
    trang_thai = f3.selectbox("Trạng thái", ["Tất cả", "Chỉ học sinh bị cảnh báo", "Chỉ học sinh bình thường"])
    sap_xep = st.radio("Sắp xếp theo", ["Mã số", "Điểm tổng kết giảm dần", "Điểm tổng kết tăng dần", "Họ tên"],
                       horizontal=True)

    view = df
    if lop:
        view = view[view["lop"].isin(lop)]
    if loai:
        view = view[view["xep_loai"].isin(loai)]
    if trang_thai == "Chỉ học sinh bị cảnh báo":
        view = view[view["canh_bao"]]
    elif trang_thai == "Chỉ học sinh bình thường":
        view = view[~view["canh_bao"]]
    if sap_xep == "Điểm tổng kết giảm dần":
        view = view.sort_values("diem_tong_ket", ascending=False)
    elif sap_xep == "Điểm tổng kết tăng dần":
        view = view.sort_values("diem_tong_ket")
    elif sap_xep == "Họ tên":  # sắp theo TÊN (từ cuối) như sổ điểm Việt Nam
        view = view.sort_values("ho_ten", key=lambda s: s.map(lambda t: dm.remove_accents(t.split()[-1] + " " + t)))
    else:
        view = view.sort_values("ma_so")

    st.caption(f"Hiển thị {len(view)}/{len(df)} học sinh")
    show_table(view, COLS_LIST)
    st.download_button("⬇️ Xuất bảng đang xem (CSV)", export_bytes(view, COLS_LIST),
                       file_name="danh_sach_hoc_sinh.csv", mime="text/csv")

    with st.expander("🗂️ Sao lưu / Nhập / Khôi phục dữ liệu"):
        st.info("Trên Streamlit Community Cloud, dữ liệu sửa trên web sẽ mất khi ứng dụng khởi động lại. "
                "Hãy tải file sao lưu sau mỗi buổi nhập điểm.", icon="ℹ️")
        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown("**Sao lưu**")
            st.download_button("⬇️ Tải students.csv", dm.to_csv_bytes(raw), file_name="students.csv", mime="text/csv")
        with c2:
            st.markdown("**Nhập từ file CSV** (thay thế toàn bộ)")
            up = st.file_uploader("Chọn file CSV đúng 7 cột", type=["csv"],
                                  key=f"upload_{st.session_state.get('upload_key', 0)}")
            if up is not None:
                clean, errs = dm.parse_uploaded_csv(up)
                if errs:
                    st.error(f"File có {len(errs)} lỗi — CHƯA nhập dữ liệu:")
                    for e in errs[:30]:
                        st.markdown(f"- {e}")
                    if len(errs) > 30:
                        st.caption(f"... và {len(errs) - 30} lỗi khác.")
                else:
                    st.success(f"File hợp lệ: {len(clean)} học sinh.")
                    st.button("Thay thế dữ liệu hiện tại", type="primary", on_click=on_import, args=(clean,))
        with c3:
            st.markdown("**Khôi phục dữ liệu mẫu** (40 học sinh)")
            st.checkbox("Tôi hiểu dữ liệu hiện tại sẽ bị ghi đè", key="reset_confirm")
            st.button("♻️ Khôi phục", on_click=on_reset)


def page_add(raw: pd.DataFrame, df: pd.DataFrame) -> None:
    st.header(PAGE_ADD)
    PLACEHOLDERS["ma_so"] = f"VD: {dm.suggest_next_id(raw)}"
    cleaned, errors = vd.check_student_data(collect_values("add"), existing_ids=raw["ma_so"])
    render_fields("add", errors, st.session_state.get("add_attempted", False), class_hint(raw))
    render_preview(cleaned, errors)
    b1, b2, _ = st.columns([1, 1, 4])
    b1.button("💾 Lưu học sinh", type="primary", on_click=on_add, width="stretch")
    b2.button("Nhập lại", on_click=clear_fields, args=("add",), width="stretch")


def page_edit(raw: pd.DataFrame, df: pd.DataFrame) -> None:
    st.header(PAGE_EDIT)
    if raw.empty:
        st.info("Chưa có học sinh nào để sửa.")
        return
    ids = raw["ma_so"].tolist()
    labels = {r.ma_so: f"{r.ma_so} – {r.ho_ten} ({r.lop})" for r in raw.itertuples()}
    if st.session_state.get("edit_selected") not in ids:
        st.session_state["edit_selected"] = ids[0]
    selected = st.selectbox("Chọn học sinh (gõ mã hoặc tên để lọc)", ids, format_func=labels.get, key="edit_selected")

    # Nạp dữ liệu vào ô nhập khi đổi học sinh (hoặc khi quay lại trang và ô nhập đã bị Streamlit dọn)
    if st.session_state.get("edit_loaded") != selected or any(f"edit_{f}" not in st.session_state for f in FIELDS):
        row = raw[raw["ma_so"] == selected].iloc[0]
        for f in FIELDS:
            st.session_state[f"edit_{f}"] = fmt_value(row[f])
        st.session_state["edit_loaded"] = selected
        st.session_state["edit_attempted"] = False

    others = raw["ma_so"][raw["ma_so"] != selected]
    cleaned, errors = vd.check_student_data(collect_values("edit"), existing_ids=others)
    render_fields("edit", errors, st.session_state.get("edit_attempted", False), class_hint(raw))
    render_preview(cleaned, errors)
    st.button("💾 Cập nhật", type="primary", on_click=on_update)

    st.divider()
    with st.form("delete_form"):
        st.markdown(f"**Xóa học sinh:** {labels[selected]}")
        st.checkbox("Tôi xác nhận muốn xóa học sinh này (không thể hoàn tác)", key="delete_confirm")
        st.form_submit_button("🗑️ Xóa học sinh", on_click=on_delete)


def page_search(raw: pd.DataFrame, df: pd.DataFrame) -> None:
    st.header(PAGE_SEARCH)
    kw = st.text_input("Nhập mã số hoặc họ tên", placeholder="VD: SV01, nguyen, Bình … (có thể gõ không dấu)",
                       key="search_kw")
    if not kw.strip():
        st.caption("Gõ từ khóa rồi nhấn Enter để tìm.")
        return
    result = dm.search_students(kw, df=df)
    if result.empty:
        st.warning(f"Không tìm thấy học sinh nào khớp với “{kw.strip()}”.")
        return
    st.markdown(f"Tìm thấy **{len(result)}** học sinh")
    show_table(result, COLS_LIST + ["ly_do_ngan"])


# ------------------------------------------------------------------ trang Nhà quản lý
def page_report(raw: pd.DataFrame, df: pd.DataFrame) -> None:
    st.header(PAGE_REPORT)
    classes = sorted(df["lop"].unique())
    scope_name = st.selectbox("Phạm vi báo cáo", ["Tất cả lớp", *classes])
    scope = df if scope_name == "Tất cả lớp" else df[df["lop"] == scope_name]
    s = bl.get_statistics(scope)
    if s["tong_so"] == 0:
        st.info("Chưa có dữ liệu học sinh.")
        return

    m = st.columns(6)
    m[0].metric("Tổng số học sinh", s["tong_so"], border=True)
    m[1].metric("Điểm TB", f"{s['diem_trung_binh']:.2f}", help="Trung bình điểm tổng kết", border=True)
    m[2].metric("Số học sinh đạt", s["so_dat"], help=f"Điểm tổng kết ≥ {bl.NGUONG_DAT:.1f}", border=True)
    m[3].metric("Tỉ lệ đạt", f"{s['ti_le_dat']:.1f}%", border=True)
    m[4].metric("Bị cảnh báo", s["so_canh_bao"], help="Vi phạm ít nhất 1 điều kiện cảnh báo", border=True)
    m[5].metric("Tỉ lệ cảnh báo", f"{s['ti_le_canh_bao']:.1f}%", border=True)
    st.caption(f"Điểm tổng kết cao nhất: **{s['diem_cao_nhat']:.2f}** · thấp nhất: **{s['diem_thap_nhat']:.2f}**")

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Số học sinh theo xếp loại")
        st.altair_chart(chart_grades(s))
    with c2:
        st.subheader("Phân bố điểm tổng kết")
        st.altair_chart(chart_scores(scope))

    if scope_name == "Tất cả lớp":
        class_stats = bl.get_class_statistics(df)
        c3, c4 = st.columns(2)
        with c3:
            st.subheader("Điểm trung bình theo lớp")
            st.altair_chart(chart_class_average(class_stats))
            st.caption(f"Đường nét đứt: ngưỡng đạt {bl.NGUONG_DAT:.1f}")
        with c4:
            st.subheader("Số học sinh bị cảnh báo theo lớp")
            st.altair_chart(chart_class_warnings(class_stats))
        st.subheader("Bảng thống kê theo lớp")
        st.dataframe(class_stats, hide_index=True, width="stretch",
                     column_config={"Điểm TB": st.column_config.NumberColumn(format="%.2f"),
                                    "Tỉ lệ đạt (%)": st.column_config.NumberColumn(format="%.1f")})


def page_warning(raw: pd.DataFrame, df: pd.DataFrame) -> None:
    st.header(PAGE_WARNING)
    n = bl.NGUONG_CANH_BAO
    st.caption(
        "Học sinh bị cảnh báo khi: "
        f"điểm tổng kết < {n['diem_tong_ket_duoi']:.1f} **hoặc** vắng quá {n['ti_le_vang_vuot']:.0%} tổng số buổi "
        f"(trên {bl.so_buoi_vang_toi_da():g}/{bl.TONG_SO_BUOI} buổi)."
    )
    lop = st.multiselect("Lọc theo lớp", sorted(df["lop"].unique()), placeholder="Tất cả lớp")
    scope = df[df["lop"].isin(lop)] if lop else df
    warned = scope[scope["canh_bao"]].sort_values(["so_ly_do", "diem_tong_ket"], ascending=[False, True])

    s = bl.get_statistics(scope)
    ly_do = list(s["so_canh_bao_theo_ly_do"].items())
    c = st.columns(4)
    c[0].metric("Số học sinh bị cảnh báo", f"{s['so_canh_bao']}/{s['tong_so']}", border=True)
    c[1].metric("Tỉ lệ cảnh báo", f"{s['ti_le_canh_bao']:.1f}%", border=True)
    c[2].metric(f"Do {ly_do[0][0].lower()}", ly_do[0][1], border=True)
    c[3].metric(f"Do {ly_do[1][0].lower()}", ly_do[1][1], border=True)

    if warned.empty:
        st.success("Không có học sinh nào bị cảnh báo. 🎉")
        return
    show_table(warned, COLS_WARNING, max_rows=20)
    st.download_button("⬇️ Xuất danh sách cảnh báo (CSV)", export_bytes(warned, COLS_WARNING_EXPORT),
                       file_name="danh_sach_canh_bao.csv", mime="text/csv")


# ------------------------------------------------------------------ khung chính
def sidebar() -> tuple[str, str]:
    with st.sidebar:
        st.title("🎓 Cảnh báo học vụ sớm")
        st.caption("Nhóm 21 · Kỹ thuật lập trình ứng dụng Python")
        role = st.radio("Vai trò", list(ROLE_PAGES), key="role",
                        captions=["Nhập và cập nhật điểm", "Xem báo cáo và danh sách cảnh báo"])
        page = st.radio("Chức năng", ROLE_PAGES[role], key=f"page_{role}")
        st.divider()
        with st.expander("📐 Quy tắc đang áp dụng"):
            w = bl.TRONG_SO
            st.markdown(
                f"**Điểm tổng kết** = Chuyên cần × {w['diem_chuyen_can']:.0%} + Giữa kỳ × {w['diem_giua_ky']:.0%}"
                f" + Cuối kỳ × {w['diem_cuoi_ky']:.0%}\n\n"
                "**Xếp loại:** " + " · ".join(f"{t} ≥ {n:g}" for n, t in bl.THANG_XEP_LOAI[:-1])
                + f" · {bl.THANG_XEP_LOAI[-1][1]} < {bl.THANG_XEP_LOAI[-2][0]:g}\n\n"
                f"**Đạt:** điểm tổng kết ≥ {bl.NGUONG_DAT:g}\n\n"
                f"**Cảnh báo:** điểm tổng kết < {bl.NGUONG_CANH_BAO['diem_tong_ket_duoi']:g} **hoặc** vắng > "
                f"{bl.NGUONG_CANH_BAO['ti_le_vang_vuot']:.0%} tổng số buổi ({bl.TONG_SO_BUOI} buổi → vắng từ "
                f"{int(bl.so_buoi_vang_toi_da()) + 1} buổi)"
            )
        st.caption("Hà Mi · Tố Uyên · Quỳnh Phương")
    return role, page


def role_gate(role: str) -> bool:
    """Chặn vai trò bằng mật khẩu nếu đã cấu hình (xem README)."""
    password = role_password(role)
    auth_key = f"auth_{ROLE_SECRET[role]}"
    if not password or st.session_state.get(auth_key):
        return True
    st.header(f"🔒 Đăng nhập – {role}")
    with st.form(f"login_{ROLE_SECRET[role]}"):
        typed = st.text_input("Mật khẩu", type="password")
        if st.form_submit_button("Đăng nhập", type="primary"):
            if typed == password:
                st.session_state[auth_key] = True
                st.rerun()
            st.error("Sai mật khẩu.")
    return False


PAGES = {
    PAGE_LIST: page_list,
    PAGE_ADD: page_add,
    PAGE_EDIT: page_edit,
    PAGE_SEARCH: page_search,
    PAGE_REPORT: page_report,
    PAGE_WARNING: page_warning,
}


def main() -> None:
    role, page = sidebar()
    raw, df = load_data()
    show_flash()
    if not role_gate(role):
        return
    invalid = dm.find_invalid_rows(raw)
    if invalid:
        with st.expander(f"⚠️ File dữ liệu có {len(invalid)} dòng không hợp lệ (có thể do sửa tay) — bấm để xem"):
            for line in invalid:
                st.markdown(f"- {line}")
    PAGES[page](raw, df)


main()
