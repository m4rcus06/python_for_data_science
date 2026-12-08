# Phân tích biến động giá cổ phiếu và mối liên hệ với tình hình tài chính của các ngân hàng niêm yết trên thị trường chứng khoán Việt Nam giai đoạn 2020–2024.
## Câu hỏi phân tích
Mức độ biến động giá cổ phiếu của các ngân hàng thay đổi như thế nào qua từng năm trong giai đoạn 2020–2024, và biến động đó có mối liên hệ như thế nào với quy mô, khả năng sinh lời của ngân hàng?

## Nguồn dữ liệu

Dữ liệu được thu thập từ các nguồn:

1. **VNDirect API:** `https://api-finfo.vndirect.com.vn/v4/stock_prices`
2. **GitHub:** Bộ dữ liệu lịch sử giá cổ phiếu của **vuthanhdatt**, bao gồm dữ liệu từ các sàn HOSE, HNX và UPCOM.
3. **CafeF:** Báo cáo tài chính giai đoạn 2020 - 2024 của 27 ngân hàng thuộc đề tài

Dữ liệu từ hai nguồn được kết hợp và kiểm tra trước khi đưa vào quá trình phân tích.
## Cach chay
## Cấu trúc thư mục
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
│   └── ten_goi/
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
## Quyet dinh lam sach du lieu
## Ket qua chinh
## Moi truong
