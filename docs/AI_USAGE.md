# Báo cáo sử dụng AI – Nhóm 21

**Đề tài:** Hệ thống quản lý kết quả học tập và cảnh báo học vụ sớm
**Nhóm:** 21 – Nguyễn Hà Mi (trưởng nhóm, 202511921), Trịnh Tố Uyên (202511947), Phan Bùi Quỳnh Phương (202421146)

## 1. Công cụ

| Công cụ | Phiên bản / hình thức | Dùng để |
|---|---|---|
| Claude (Anthropic) | Giao diện chat claude.ai, có chạy code | Sinh mã nguồn, kiểm thử, soạn tài liệu, slide |
| Python, unittest, Streamlit AppTest | Python 3.10+, Streamlit ≥ 1.50 | Kiểm chứng độc lập kết quả AI sinh ra |

## 2. AI được dùng ở công đoạn nào

| Công đoạn | AI làm gì | Nhóm làm gì |
|---|---|---|
| Phân tích yêu cầu | Đọc kế hoạch, chỉ ra chỗ đặc tả cũ mâu thuẫn với kế hoạch và chỗ kế hoạch thiếu số liệu | Cung cấp kế hoạch; quyết định theo kế hoạch; chốt giả định 15 buổi, điểm đạt 5.0 |
| Thiết kế | Đề xuất kiến trúc 4 lớp, thiết kế "một nguồn dữ liệu" | Duyệt kiến trúc, phân công theo file |
| Viết mã | Sinh `src/`, `app.py`, `main.py`, bản web HTML | Đọc hiểu, chạy thử, yêu cầu sửa |
| Dữ liệu mẫu, kiểm thử | Sinh 40 học sinh có ca biên, 43 test, file dữ liệu bất thường | Tính tay đối chiếu các ca biên, chạy test |
| Tài liệu | Soạn nháp README, báo cáo, slide, kịch bản, cẩm nang | Điền thông tin nhóm, sửa nội dung, tập thuyết trình |

## 3. Prompt tiêu biểu

1. **Xây dựng sản phẩm** – yêu cầu viết Master Prompt & Spec và xây dựng ứng dụng Streamlit đầy đủ (cấu trúc thư mục, hàm bắt buộc, quy tắc, kiểm tra dữ liệu), kết thúc bằng: *"Đảm bảo khi chạy streamlit run app.py là ứng dụng hoạt động đầy đủ tất cả chức năng."* Bản đặc tả cuối nằm trong `docs/MASTER_PROMPT.md`.
2. **Khớp với kế hoạch nhóm** – *"tạo website đáp ứng nhóm này"* kèm link Google Doc kế hoạch triển khai.
3. **Bản web** – *"tạo thành web .html"*.
4. **Hiểu mã nguồn** – yêu cầu đưa toàn bộ mã để chạy trên VS Code và phân tích chức năng nào nằm ở đâu trong code, đoạn code đó có tác dụng gì.
5. **Tài liệu bảo vệ** – yêu cầu đóng vai giảng viên IT hướng dẫn viết báo cáo; soạn kịch bản báo cáo miệng; soạn 14–16 slide kèm lời thoại giải thích kiến trúc, Decimal, ghi nguyên tử, Unicode NFD, kiểm thử.
6. **Rà soát theo yêu cầu môn học** – đóng vai giảng viên, đối chiếu sản phẩm với "Yêu cầu bắt buộc đối với sản phẩm" và "Hồ sơ phải nộp".

## 4. Chỉnh sửa so với kết quả AI và lỗi phát hiện được

| # | Vấn đề | Cách phát hiện | Xử lý |
|---|---|---|---|
| 1 | Đặc tả ban đầu (trọng số 20/30/50, 6 mức xếp loại, vai trò Sinh viên) mâu thuẫn với kế hoạch nhóm (10/30/60, 4 mức, vai trò Nhà quản lý) | Đối chiếu với Google Doc kế hoạch | Chọn theo kế hoạch; mọi tham số gom vào khối CONFIG |
| 2 | Kế hoạch không ghi tổng số buổi và điểm đạt | Đọc kỹ kế hoạch | Giả định 15 buổi, đạt ≥ 5.0; ghi rõ là giả định trong code, README, báo cáo |
| 3 | Điểm trung bình 6.685 bị làm tròn thành 6.68 (dùng `round()` trên float) | So kết quả bản Python với bản web HTML | Đổi sang `Decimal` + `ROUND_HALF_UP`; thêm test `test_diem_trung_binh_lam_tron_len` |
| 4 | Tham số `delta_arrow`, `width` không chạy trên Streamlit 1.50 | Chạy thử trên Streamlit 1.50 | Bỏ tham số không tương thích, chạy lại test |
| 5 | Bản web tràn ngang trên điện thoại | Chụp màn hình khổ điện thoại | Sửa CSS lưới |
| 6 | Tài liệu phân tích viết sai ví dụ sai số float | Rà soát nội dung | Sửa thành ví dụ đúng 0.1 + 0.2 |
| 7 | Bản nộp thiếu `main.py`, `sample_data/`, `output_examples/`, `docs/` theo cấu trúc khuyến nghị | Đối chiếu yêu cầu môn học | Bổ sung; 43 test vẫn đạt |

## 5. Kiểm chứng

| Cách kiểm chứng | Kết quả |
|---|---|
| `python -m unittest discover -s tests` | Ran 43 tests – OK |
| Tính tay: 8.5×0.1 + 7×0.3 + 8×0.6 = 7.75; 7×0.1 + 7.15×0.3 + 7×0.6 = 7.045 → 7.05 | Khớp chương trình |
| Ca biên: 4.00 / 3.95; vắng 3 / 4 buổi; 8.00, 6.50, 5.00 | Đúng như quy tắc |
| `python main.py check` trên 7 file bất thường + 1 file không tồn tại | Cả 8 trường hợp báo lỗi đúng (`output_examples/kiem_tra_du_lieu_bat_thuong.txt`) |
| Đối chiếu chéo Python – bản web HTML – công thức Excel | Cùng kết quả: 40 HS, TB 6.65, đạt 75%, 11 cảnh báo |
| Quét mã nguồn tìm mật khẩu/token | Không có (chỉ có giá trị ví dụ trong README) |

## 6. Trách nhiệm của nhóm

- [ ] Mỗi thành viên tự chạy lại test và ứng dụng trên máy của mình
- [ ] Mỗi thành viên giải thích được phần mã mình phụ trách (xem `docs/PHAN_CONG.md`)
- [ ] Không dùng dữ liệu cá nhân thật; không đưa mật khẩu, token, API key lên GitHub

Nhóm chịu trách nhiệm về toàn bộ mã nguồn và tài liệu nộp kèm.
