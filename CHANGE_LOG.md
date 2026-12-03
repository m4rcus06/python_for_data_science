## Nhật ký thay đổi — Mô-đun Nạp dữ liệu

### Ngày 03/12/2026
- **Khởi tạo lớp nền & ngoại lệ (`lop_co_so.py`):**
  - Tạo hệ thống ngoại lệ riêng kế thừa `Exception`: `LoiDuAnError`, `LoiCauHinhError`, `ThieuCotError`, `LoiDuLieuError`.
  - Tạo lớp trừu tượng `BoNapDuLieu(ABC)` với phương thức `@abstractmethod def nap(self) -> pd.DataFrame` và kiểm tra lược đồ cột bắt buộc.
- **Tạo lớp cấu hình (`cau_hinh.py` & `cau_hinh.yaml`):**
  - Xây dựng lớp `CauHinh` đọc đường dẫn, ánh xạ tên cột, danh sách cột bắt buộc và tham số từ `cau_hinh.yaml` (dùng `@classmethod tu_tep`, `@property` và `__repr__`).
- **Xây dựng mô-đun nạp dữ liệu (`nap.py`):**
  - Tạo 4 lớp con kế thừa `BoNapDuLieu` cho 4 nguồn CSV: `NapGiaCoPhieu`, `NapDanhMucNganHang`, `NapBaoCaoTaiChinh`, `NapChiSoThiTruong`.
  - Xử lý đọc CSV (thử tự động `utf-8-sig` / `utf-8` / `latin-1`), ánh xạ đổi tên cột về chuẩn (`symbol` -> `ticker`, `name` -> `bank_name`...) và kiểm tra đủ cột bắt buộc.
  - Cài đè `__repr__` và `__len__` trên các lớp nạp; viết hàm công khai vỏ mỏng `nap_du_lieu(duong_dan)` và `tao_bo_nap_tat_ca(cfg)`.
- **Viết kiểm thử đơn vị (`tests/test_nap.py`):**
  - Kiểm thử đọc dữ liệu mẫu bình thường, ca biên file rỗng và ca biên thiếu cột bắt buộc (`ThieuCotError`) bằng `pytest`.