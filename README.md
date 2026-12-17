# Phân tích biến động giá cổ phiếu và mối liên hệ với tình hình tài chính của các ngân hàng niêm yết trên thị trường chứng khoán Việt Nam giai đoạn 2020–2024.
## Cau hoi phan tich
Mức độ biến động giá cổ phiếu của các ngân hàng thay đổi như thế nào qua từng năm trong giai đoạn 2020–2024, và biến động đó có mối liên hệ như thế nào với quy mô, khả năng sinh lời của ngân hàng?

## Nguon du lieu

Dữ liệu được thu thập từ các nguồn:

1. **VNDirect API:** `https://api-finfo.vndirect.com.vn/v4/stock_prices`
2. **GitHub:** Bộ dữ liệu lịch sử giá cổ phiếu của **vuthanhdatt**, bao gồm dữ liệu từ các sàn HOSE, HNX và UPCOM.
3. **CafeF:** Báo cáo tài chính giai đoạn 2020 - 2024 của 27 ngân hàng thuộc đề tài
4. **FinLens API**: Danh sách các ngân hàng và thông tin sàn giao dịch chứng khoán tương ứng (HOSE, HNX, UPCOM).
5. **EasyStock**: Bộ dữ liệu lịch sử giao dịch của 4 chỉ số chứng khoán Việt Nam (UPCOMINDEX, VNINDEX, HNXINDEX, VN30INDEX).

Dữ liệu từ các nguồn được kết hợp và kiểm tra trước khi đưa vào quá trình phân tích.
## Cach chay

### 1. Chuẩn bị dữ liệu thô
Đặt 4 tệp dữ liệu thô (bộ đệm từ VNDirect API, GitHub và CafeF) vào thư mục `data/raw/`:
- `data/raw/gia_co_phieu_ngan_hang.csv`
- `data/raw/danh_muc_ngan_hang_icb.csv`
- `data/raw/bao_cao_tai_chinh.csv`
- `data/raw/chi_so_thi_truong.csv`

### 2. Tạo môi trường ảo và cài đặt phụ thuộc
```bash
python3 -m venv .venv
source .venv/bin/activate        # Trên Windows PowerShell: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Chạy kiểm thử đơn vị (không cần mạng và không phụ thuộc `data/`)
```bash
pytest -q
```

### 4. Chạy toàn bộ chương trình hoặc từng giai đoạn
```bash
# Chạy toàn bộ pipeline (nạp -> làm sạch -> phân tích -> vẽ biểu đồ)
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml

# Hoặc chạy riêng từng giai đoạn
python chay.py --giai-doan nap
python chay.py --giai-doan lam-sach
python chay.py --giai-doan phan-tich
python chay.py --giai-doan bieu-do
```

Kết quả được xuất ra `data/interim/`, `data/processed/` và `ket_qua/` (`hinh/`, `bang/`, `tom_tat.json`, `nhat_ky.log`).

## Cau truc thu muc
```text
ngan_hang/
│
├── README.md                 # Tài liệu giới thiệu và hướng dẫn sử dụng
├── PHAN_CONG.md              # Phân công công việc
├── requirements.txt          # Danh sách thư viện Python
├── cau_hinh.yaml             # Tệp cấu hình chương trình
├── chay.py                   # Tệp chạy chính của chương trình
├── .gitignore                # Các tệp/thư mục không đưa lên Git
│
├── data/
│   ├── raw/                  # Dữ liệu gốc thu thập từ các nguồn
│   ├── external/             # Dữ liệu bổ trợ từ nguồn bên ngoài
│   ├── interim/              # Dữ liệu trung gian trong quá trình xử lý
│   └── processed/            # Dữ liệu sau khi làm sạch và xử lý
│
├── src/
│   └── co_phieu_ngan_hang/
│       ├── __init__.py       # Khởi tạo package
│       ├── cau_hinh.py       # Xử lý cấu hình
│       ├── lop_co_so.py      # Các lớp cơ sở
│       ├── nap.py            # Đọc và nạp dữ liệu
│       ├── lam_sach.py       # Làm sạch và chuẩn hóa dữ liệu
│       ├── phan_tich.py      # Phân tích dữ liệu
│       └── bieu_do.py        # Trực quan hóa dữ liệu
│
├── tests/
│   ├── du_lieu_mau/          # Dữ liệu mẫu phục vụ kiểm thử
│   ├── test_nap.py           # Kiểm thử chức năng nạp dữ liệu
│   ├── test_lam_sach.py      # Kiểm thử chức năng làm sạch dữ liệu
│   ├── test_phan_tich.py     # Kiểm thử chức năng phân tích
│   └── test_bieu_do.py       # Kiểm thử chức năng trực quan hóa
│
├── notebooks/
│   └── 1.0-khao-sat-ban-dau.ipynb
│                              # Notebook khảo sát dữ liệu ban đầu
│
├── ket_qua/
│   ├── hinh/                 # Các hình ảnh và biểu đồ kết quả
│   ├── bang/                 # Các bảng kết quả
│   ├── tom_tat.json          # Kết quả tổng hợp
│   └── nhat_ky.log           # Nhật ký chạy chương trình
│
└── tai_lieu/
    ├── BAO_CAO.pdf           # Báo cáo đồ án
    ├── SLIDE.pdf             # Slide thuyết trình
    └── tu_dien_du_lieu.md    # Từ điển dữ liệu
```
## Danh sach lop

| Tên lớp | Tệp chứa | Trách nhiệm |
| :--- | :--- | :--- |
| `LoiDuAnError` | `src/co_phieu_ngan_hang/lop_co_so.py` | Lớp ngoại lệ gốc kế thừa `Exception` cho mọi lỗi chủ động của chương trình. |
| `LoiCauHinhError` | `src/co_phieu_ngan_hang/lop_co_so.py` | Ngoại lệ phát ra khi tệp `cau_hinh.yaml` thiếu khóa, sai cú pháp hoặc sai giá trị tham số. |
| `ThieuCotError` | `src/co_phieu_ngan_hang/lop_co_so.py` | Ngoại lệ phát ra khi bảng dữ liệu đầu vào thiếu cột bắt buộc. |
| `LoiDuLieuError` | `src/co_phieu_ngan_hang/lop_co_so.py` | Ngoại lệ phát ra khi tệp không tồn tại, bảng rỗng hoặc cột trọng yếu toàn giá trị thiếu. |
| `BoNapDuLieu` | `src/co_phieu_ngan_hang/lop_co_so.py` | Lớp trừu tượng (`abc.ABC`) định nghĩa giao diện `nap()` và các bước kiểm tra/chuẩn hóa cột dùng chung. |
| `CauHinh` | `src/co_phieu_ngan_hang/cau_hinh.py` | Đọc, kiểm tra tính hợp lệ và cung cấp các tham số cấu hình từ `cau_hinh.yaml`. |
| `NapGiaCoPhieu` | `src/co_phieu_ngan_hang/nap.py` | Lớp con của `BoNapDuLieu` chuyên nạp và kiểm tra lược đồ bảng giá cổ phiếu ngân hàng. |
| `NapDanhMucNganHang` | `src/co_phieu_ngan_hang/nap.py` | Lớp con của `BoNapDuLieu` chuyên nạp và ánh xạ cột bảng danh mục ngân hàng ICB. |
| `NapBaoCaoTaiChinh` | `src/co_phieu_ngan_hang/nap.py` | Lớp con của `BoNapDuLieu` chuyên nạp và kiểm tra lược đồ bảng báo cáo tài chính theo quý. |
| `NapChiSoThiTruong` | `src/co_phieu_ngan_hang/nap.py` | Lớp con của `BoNapDuLieu` chuyên nạp và ánh xạ cột bảng chỉ số thị trường theo ngày. |
| `BoLamSachDuLieu` | `src/co_phieu_ngan_hang/lam_sach.py` | Chuẩn hóa, làm sạch từng bảng dữ liệu mà không sửa bảng gốc và thống kê các khuyết tật. |
| `BoHopNhatDuLieu` | `src/co_phieu_ngan_hang/lam_sach.py` | Hợp nhất 4 bảng sạch qua 3 bước `left merge` và thống kê số bản ghi không khớp khóa. |
| `BoTinhChiSoTaiChinh` | `src/co_phieu_ngan_hang/phan_tich.py` | Tính lợi suất ngày, tổng hợp độ lệch chuẩn biến động giá, tỷ suất năm và phân nhóm quy mô tài sản. |
| `BoPhanTichNganHang` | `src/co_phieu_ngan_hang/phan_tich.py` | Thực hiện 4 nhánh phân tích biến động giá theo năm, quy mô, khả năng sinh lời và so sánh thị trường. |
| `BoXuatKetQua` | `src/co_phieu_ngan_hang/phan_tich.py` | Xuất 6 bảng kết quả CSV vào `ket_qua/bang/` và tệp tổng hợp `ket_qua/tom_tat.json`. |
| `BoVeBieuDo` | `src/co_phieu_ngan_hang/bieu_do.py` | Dựng và xuất nguyên tử 7 biểu đồ PNG (`h1`–`h7`) độ phân giải >= 150 dpi vào `ket_qua/hinh/`. |

## Quyet dinh lam sach du lieu

| Khuyết tật gặp phải | Cách xử lý | Lý do chọn cách đó |
| :--- | :--- | :--- |
| **Giá trị thiếu** (`7.083` ô trên dữ liệu thô; `1.483` dòng thiếu `total_assets`/`roa`, `1.548` dòng thiếu `total_equity`/`roe`, `873` dòng thiếu `profit_after_tax` sau hợp nhất) | Loại dòng thiếu khóa chính (`ticker`, `trading_date`, `year`, `quarter`); khi trùng khóa ưu tiên giữ dòng ít ô thiếu nhất; giữ nguyên `NaN` ở chỉ tiêu BCTC sau `left merge` và chỉ bỏ qua theo từng cặp biến (`dropna()`) khi tính tương quan. | Dòng thiếu khóa không thể ghép hay tính lợi suất; không điền trung bình ngành hay nội suy cho BCTC vì quy mô ngân hàng chênh lệch lớn sẽ làm méo phân nhóm quy mô và hệ số tương quan. |
| **Bản ghi trùng lặp** (`21.209` bản ghi trùng toàn bảng giá; `15.321` dòng bị loại trong giai đoạn 2020–2024) | Sắp xếp theo `(ticker, trading_date, _so_thieu)` tăng dần rồi giữ bản ghi đầu tiên (`keep="first"`); khử trùng khóa duy nhất trên cả 3 bảng còn lại trước khi ghép. | Gộp nguồn VNDirect API và GitHub làm trùng phiên giao dịch; ưu tiên giữ dòng đầy đủ thông tin nhất tránh mất `adjusted_close` và ngăn nhân bản dòng khi `merge`. |
| **Sai kiểu dữ liệu & lệch đơn vị đo** (`200.060` ô: `190.096` ô giá cổ phiếu, `60` dòng BCTC, `9.904` ô chỉ số thị trường) | Ép kiểu số/ngày thống nhất; chia `1.000` cho giá vượt ngưỡng `999.0` (VND → nghìn VND); chia `1.000.000` cho BCTC có `total_assets > 1e11` (VND → triệu VND); tính lại `roe`, `roa` ở dạng thập phân; kiểm tra logic OHLC (`0` dòng vi phạm). | Nguồn GitHub lưu giá bằng VND còn API lưu nghìn VND; nếu không quy đổi đồng nhất, độ lệch chuẩn biến động giá và phân nhóm tài sản sẽ sai lệch hàng nghìn lần. |
| **Danh mục chưa chuẩn hóa & khóa không khớp** (`15.896` dòng chỉ số thị trường; `435` dòng không khớp BCTC, `1.048` dòng khớp nhưng thiếu `total_assets`) | Viết hoa và xóa khoảng trắng mã `ticker`/`index_ticker`; chuẩn hóa tên sàn theo `cau_hinh.yaml`; ánh xạ `VNINDEX`/`HNXINDEX`/`UPCOMINDEX` → `HOSE`/`HNX`/`UPCOM`; dùng `left merge` (`validate="many_to_one"` cho BCTC). | Đồng bộ khóa để ghép đúng chỉ số tham chiếu theo từng sàn; chọn `left merge` thay vì `inner merge` để không làm đứt gãy chuỗi giá ngày khi tính `pct_change()`. |
| **Dữ liệu ngoài phạm vi 2020–2024** (`41.651` dòng giá cổ phiếu, `15.817` dòng chỉ số thị trường) | Lọc theo tham số `nam_bat_dau: 2020` và `nam_ket_thuc: 2024` trong `cau_hinh.yaml`; giữ nguyên các biến động mạnh thực tế trong giai đoạn 2020–2024. | Bám đúng phạm vi câu hỏi nghiên cứu mà không cắt bỏ ngoại lai thị trường có thật (COVID-19 2020, biến động lãi suất 2022). |

## Ket qua chinh
- Về biến động giá theo năm, độ biến động bình quân, đo bằng độ lệch chuẩn của lợi suất ngày, tăng từ 2,63%/ngày năm 2020 lên 2,75% năm 2022, rồi giảm còn 1,52% năm 2024 (giảm khoảng 44,6% so với 2022). Hai năm 2021 và 2022 có độ biến động gần bằng nhau, dù lợi suất năm lần lượt là +68,44% và −34,67%.
- Về sự khác biệt giữa các ngân hàng, PGB biến động mạnh nhất (3,43%/ngày), gấp khoảng 2,15 lần VCB, ngân hàng có mức thấp nhất (1,60%/ngày). Trong cả 15 tổ hợp sàn–năm, nhóm cổ phiếu ngân hàng đều biến động mạnh hơn chỉ số tham chiếu cùng sàn.
- Theo quy mô, độ biến động bình quân là 2,61%/ngày ở nhóm ngân hàng nhỏ, 2,14% ở nhóm trung bình và 2,11% ở nhóm lớn. Độ biến động có tương quan nghịch với tổng tài sản (Pearson −0,304) và vốn chủ sở hữu (−0,381).
- Theo khả năng sinh lời, độ biến động có tương quan nghịch yếu với ROE (Pearson −0,142) và ROA (−0,218). Cả hai mối tương quan đều yếu hơn so với các chỉ tiêu quy mô.
- Về mặt kỹ thuật, đồ án dùng pandas để làm sạch dữ liệu, NumPy để tính toán, matplotlib để trực quan hóa và pytest để kiểm thử. Mã được tổ chức theo hướng đối tượng, có cấu hình tập trung, seed cố định và nhật ký để hỗ trợ chạy lại phân tích.
- Giới hạn của kết luận và hướng phát triển. Các tương quan chỉ mang tính mô tả vì dữ liệu gộp nhiều năm và chưa kiểm soát ảnh hưởng của năm hay sàn giao dịch. Một số mã có ít phiên trong năm 2020 và 435 dòng giao dịch thiếu báo cáo tài chính khớp quý. Có thể mở rộng dữ liệu sau năm 2024, tính độ biến động theo cửa sổ trượt và dùng hồi quy dữ liệu bảng có kiểm soát biến động thị trường.

## Moi truong
- **Ngôn ngữ:** Python `3.12.3`
- **Thư viện chính:** `pandas`, `numpy`, `matplotlib`, `pillow`, `PyYAML`, `pytest` (ghim phiên bản chính xác trong `requirements.txt`).
