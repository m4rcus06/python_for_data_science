### A.1. Lược đồ bốn bảng dữ liệu thô

**Bảng A.1. Số dòng, số cột và khóa của bốn bảng thô**

| Bảng thô | Số dòng | Số cột | Khóa | Cột được đổi tên khi nạp |
|---|---:|---:|---|---|
| `gia_co_phieu_ngan_hang.csv` | 88.474 | 8 | `ticker`, `trading_date` | Không đổi |
| `danh_muc_ngan_hang_icb.csv` | 28 | 11 | `symbol` | `symbol` → `ticker`<br>`name` → `bank_name`<br>`icb_level4` → `icb_code`<br>`icb_name2` → `icb_level_2` |
| `bao_cao_tai_chinh.csv` | 533 | 8 | `ticker`, `year`, `quarter` | Không đổi |
| `chi_so_thi_truong.csv` | 19.567 | 8 | `ticker`, `date` | `ticker` → `index_ticker`<br>`date` → `trading_date`<br>`close` → `index_close`<br>`volume` → `index_volume` |

### A.2. Từ điển cột của bảng hợp nhất

Bảng `du_lieu_tong_hop_2020_2024.csv` có **31.502 dòng và 23 cột**. Mỗi dòng tương ứng với một mã cổ phiếu trong một phiên giao dịch, từ 02/01/2020 đến 31/12/2024. Miền giá trị được lấy từ dữ liệu sau khi làm sạch.

**Bảng A.2. Từ điển dữ liệu của bảng hợp nhất**

| Tên cột | Ý nghĩa | Đơn vị / kiểu | Miền giá trị |
|---|---|---|---|
| `ticker` | Mã cổ phiếu (viết hoa, không khoảng trắng) | Chuỗi | 27 mã ngân hàng |
| `trading_date` | Ngày giao dịch | Ngày | 02/01/2020 – 31/12/2024 |
| `open` | Giá mở cửa | Nghìn VND | 5,5 – 116,7 |
| `high` | Giá cao nhất | Nghìn VND | 5,9 – 117,2 |
| `low` | Giá thấp nhất | Nghìn VND | 5,1 – 115,0 |
| `close` | Giá đóng cửa | Nghìn VND | 5,6 – 116,4 |
| `adjusted_close` | Giá đóng cửa điều chỉnh | Nghìn VND | 2,07 – 64,15 |
| `volume` | Khối lượng giao dịch | Cổ phiếu | 0 – 127.103.200 |
| `year` | Năm lấy từ `trading_date` | Số nguyên | 2020 – 2024 |
| `quarter` | Quý lấy từ `trading_date` | Số nguyên | 1 – 4 |
| `bank_name` | Tên ngân hàng | Chuỗi | 27 giá trị |
| `exchange` | Sàn niêm yết | Chuỗi | HOSE, HNX, UPCOM |
| `icb_code` | Mã ngành ICB cấp 4 | Số nguyên | 8355 |
| `icb_level_2` | Tên ngành ICB cấp 2 | Chuỗi | Ngân hàng |
| `listing_date` | Ngày bắt đầu niêm yết | Ngày | 2006 – 2021 (1 giá trị thiếu) |
| `total_assets` | Tổng tài sản của quý tương ứng | Triệu VND | 22.461.140 – 2.760.693.000 |
| `total_equity` | Vốn chủ sở hữu của quý tương ứng | Triệu VND | 3.621.309 – 190.000.000 |
| `profit_after_tax` | Lợi nhuận sau thuế của quý | Triệu VND | −436.209 – 10.032.100 |
| `roe` | Lợi nhuận sau thuế / vốn chủ sở hữu | Số thập phân | −0,0856 – 0,1795 |
| `roa` | Lợi nhuận sau thuế / tổng tài sản | Số thập phân | −0,0045 – 0,0158 |
| `index_close` | Điểm đóng cửa của chỉ số cùng sàn | Điểm | 62,73 – 1.528,57 |
| `index_change_pct` | Phần trăm thay đổi của chỉ số | % | −8,03 – 5,54 |
| `index_volume` | Khối lượng giao dịch của chỉ số | Cổ phiếu | 9.821.700 – 1.645.142.000 (xấp xỉ) |
