"""
LAM SACH DATA - DO AN PYTHON KHOA HOC DU LIEU
Du lieu:
1. gia_co_phieu_ngan_hang.csv
2. danh_muc_ngan_hang_icb.csv
3. bao_cao_tai_chinh.csv
4. chi_so_thi_truong.csv

"""

from pathlib import Path
import pandas as pd
import numpy as np


# ============================================================
# 1. CAU HINH
# ============================================================

# Đường dẫn thư mục gốc PROJECT
ROOT = Path(__file__).resolve().parents[2]

# Các thư mục dữ liệu
RAW_DIR = ROOT / "data" / "raw"
INTERIM_DIR = ROOT / "data" / "interim"
PROCESSED_DIR = ROOT / "data" / "processed"

print("Thư mục dự án:", ROOT)
print("Thư mục dữ liệu thô:", RAW_DIR)
print("Thư mục dữ liệu trung gian:", INTERIM_DIR)
print("Thư mục dữ liệu đã xử lý:", PROCESSED_DIR)

FILES = {
    "gia": "gia_co_phieu_ngan_hang.csv",
    "danh_muc": "danh_muc_ngan_hang_icb.csv",
    "bctc": "bao_cao_tai_chinh.csv",
    "thi_truong": "chi_so_thi_truong.csv",
}

NAM_BAT_DAU = 2020
NAM_KET_THUC = 2024

# Mapping theo cấu trúc file khảo sát:
# UPCOMINDEX, VNINDEX, HNXINDEX
SAN_SANG_CHI_SO = {
    "HOSE": "VNINDEX",
    "HNX": "HNXINDEX",
    "UPCOM": "UPCOMINDEX",
}


# ============================================================
# 2. CAC HAM HO TRO
# ============================================================

def doc_csv(duong_dan):
    """Đọc CSV, giữ nguyên dữ liệu gốc và nhận diện một số ký hiệu thiếu."""
    if not duong_dan.exists():
        raise FileNotFoundError(f"Không tìm thấy file: {duong_dan}")

    return pd.read_csv(
        duong_dan,
        encoding="utf-8-sig",
        na_values=["-", "--", "N/A", "NA", "n/a", ""]
    )


def bao_cao_chat_luong(df, ten_bang):
    """In báo cáo chất lượng dữ liệu của một bảng."""
    print("\n" + "=" * 75)
    print(f"KHẢO SÁT: {ten_bang}")
    print("Số dòng, số cột:", df.shape)
    print("Số dòng trùng hoàn toàn:", int(df.duplicated().sum()))
    print("\nSố giá trị thiếu theo cột:")
    print(df.isna().sum().to_string())


def chuan_hoa_chuoi(df, cac_cot):
    """Loại khoảng trắng thừa; giữ giá trị thiếu là pd.NA."""
    df = df.copy()
    for cot in cac_cot:
        if cot in df.columns:
            df[cot] = (
                df[cot]
                .astype("string")
                .str.strip()
            )
            df[cot] = df[cot].replace("", pd.NA)
    return df


def chuan_hoa_ma(df, cot):
    """Chuẩn hóa mã thành chữ hoa và bỏ khoảng trắng."""
    df = chuan_hoa_chuoi(df, [cot])
    df[cot] = df[cot].str.upper()
    return df


def chuan_hoa_ngay(df, cot):
    """
    Chuyển ngày về datetime.
    Hỗ trợ:
    - YYYY-MM-DD
    - DD/MM/YYYY
    """
    df = df.copy()

    ngay_goc = df[cot].astype("string").str.strip()

    # Nhận diện định dạng ISO
    la_iso = ngay_goc.str.match(
        r"^\d{4}-\d{2}-\d{2}$",
        na=False
    )

    # Nhận diện định dạng ngày/tháng/năm
    la_dmy = ngay_goc.str.match(
        r"^\d{1,2}/\d{1,2}/\d{4}$",
        na=False
    )

    ngay_sach = pd.Series(
        pd.NaT,
        index=df.index,
        dtype="datetime64[ns]"
    )

    ngay_sach.loc[la_iso] = pd.to_datetime(
        ngay_goc.loc[la_iso],
        format="%Y-%m-%d",
        errors="coerce"
    )

    ngay_sach.loc[la_dmy] = pd.to_datetime(
        ngay_goc.loc[la_dmy],
        format="%d/%m/%Y",
        errors="coerce"
    )

    df[cot] = ngay_sach

    return df


def chuan_hoa_so(df, cac_cot):
    """Chuyển các cột số sang numeric; chuỗi không hợp lệ thành NaN."""
    df = df.copy()
    for cot in cac_cot:
        if cot in df.columns:
            df[cot] = pd.to_numeric(df[cot], errors="coerce")
    return df


def loai_trung_lap_an_toan(df, khoa, ten_bang):
    """
    Xóa dòng trùng hoàn toàn.
    Với trùng khóa nhưng nội dung khác nhau: không tự ý giữ dòng đầu/cuối,
    xuất danh sách để đối chiếu và dừng xử lý nhằm tránh chọn sai dữ liệu.
    """
    df = df.copy()
    so_dong_dau = len(df)

    df = df.drop_duplicates().copy()

    du_khoa = df[khoa].notna().all(axis=1)
    trung_khoa = df.loc[du_khoa].duplicated(subset=khoa, keep=False)

    xung_dot = df.loc[du_khoa].loc[trung_khoa].copy()

    if not xung_dot.empty:
        ten_file = f"trung_khoa_xung_dot_{ten_bang}.csv"
        INTERIM_DIR.mkdir(parents=True, exist_ok=True)
        xung_dot.to_csv(
            INTERIM_DIR / ten_file,
            index=False,
            encoding="utf-8-sig"
        )
        raise ValueError(
            f"{ten_bang}: có {len(xung_dot)} dòng thuộc nhóm trùng khóa "
            f"nhưng nội dung có thể khác nhau. Đã xuất {ten_file}. "
            "Hãy đối chiếu nguồn trước khi tiếp tục."
        )

    print(
        f"{ten_bang}: bỏ {so_dong_dau - len(df)} dòng trùng hoàn toàn; "
        f"còn {len(df)} dòng."
    )
    return df


def thong_ke_lam_sach(truoc, sau):
    """Trả về dictionary thống kê số nguyên trước và sau làm sạch."""
    return {
        "so_dong_truoc": int(len(truoc)),
        "so_dong_sau": int(len(sau)),
        "so_dong_giam": int(len(truoc) - len(sau)),
        "so_thieu_truoc": int(truoc.isna().sum().sum()),
        "so_thieu_sau": int(sau.isna().sum().sum()),
        "so_trung_dong_truoc": int(truoc.duplicated().sum()),
        "so_trung_dong_sau": int(sau.duplicated().sum()),
    }


def luu_csv(df, ten_file, thu_muc=PROCESSED_DIR):
    thu_muc.mkdir(parents=True, exist_ok=True)
    df.to_csv(
        thu_muc / ten_file,
        index=False,
        encoding="utf-8-sig"
    )
    print(f"Đã lưu: {thu_muc / ten_file}")


# ============================================================
# 3. LAM SACH BANG GIA CO PHIEU
# ============================================================

def lam_sach_gia(df_goc):
    df = df_goc.copy()

    # 1. Chuẩn hóa mã cổ phiếu
    df = chuan_hoa_ma(df, "ticker")

    # Lưu ngày gốc để phân biệt ISO và DMY
    df["_ngay_goc"] = df["trading_date"].astype("string").str.strip()

    # 2. Chuẩn hóa ngày
    df = chuan_hoa_ngay(df, "trading_date")

    # 3. Chuyển các cột giá và khối lượng sang dạng số
    cot_gia = [
        "open",
        "high",
        "low",
        "close",
        "adjusted_close"
    ]

    cot_so = cot_gia + ["volume"]

    df = chuan_hoa_so(df, cot_so)

    # 4. Chuẩn hóa đơn vị giá về nghìn đồng
    # Ví dụ: 8100 -> 8.1
    # Chỉ chuyển các giá trị lớn hơn 100.
    for cot in cot_gia:
        df.loc[df[cot] > 100, cot] = (
            df.loc[df[cot] > 100, cot] / 1000
        )

    # 5. Xuất các dòng không đọc được ngày
    ngay_loi = df[df["trading_date"].isna()].copy()

    if not ngay_loi.empty:
        luu_csv(
            ngay_loi,
            "gia_co_phieu_ngay_loi.csv",
            INTERIM_DIR
        )

    # 6. Loại dòng thiếu mã hoặc ngày
    df = df.dropna(
        subset=["ticker", "trading_date"]
    ).copy()

    # 7. Chỉ lấy dữ liệu giai đoạn 2020-2024
    df = df[
        df["trading_date"].dt.year.between(
            NAM_BAT_DAU,
            NAM_KET_THUC
        )
    ].copy()

    # 8. Xóa các dòng trùng hoàn toàn
    df = df.drop_duplicates()

    # 9. Xử lý trùng khóa ticker - trading_date
    # Ưu tiên bản ghi ISO.
    df["_uu_tien"] = (
        df["_ngay_goc"]
        .str.match(r"^\d{4}-\d{2}-\d{2}$", na=False)
        .astype(int)
    )

    khoa = ["ticker", "trading_date"]

    dong_trung = df[
        df.duplicated(subset=khoa, keep=False)
    ].copy()

    if not dong_trung.empty:

        # Lưu các dòng trùng để kiểm tra
        luu_csv(
            dong_trung.drop(columns=["_uu_tien"]),
            "gia_co_phieu_cac_dong_trung_khoa.csv",
            INTERIM_DIR
        )

        # Kiểm tra trường hợp có nhiều bản ghi cùng định dạng
        trung_cung_dinh_dang = (
            dong_trung.groupby(khoa)["_uu_tien"]
            .value_counts()
            .reset_index(name="so_luong")
        )

        loi_trung = trung_cung_dinh_dang[
            trung_cung_dinh_dang["so_luong"] > 1
        ]

        if not loi_trung.empty:
            raise ValueError(
                "Có nhiều bản ghi cùng ticker, ngày và định dạng ngày. "
                "Cần đối chiếu dữ liệu nguồn trước khi xử lý."
            )

        # Ưu tiên ISO trước DMY.
        df = df.sort_values(
            "_uu_tien",
            ascending=False
        )

        # Groupby first sẽ lấy giá trị không thiếu đầu tiên.
        # Vì ISO được xếp trước nên dữ liệu ISO được ưu tiên.
        # Nếu ISO thiếu trường nào thì lấy giá trị từ DMY.
        df = (
            df.groupby(khoa, as_index=False)
            .agg({
                "open": "first",
                "high": "first",
                "low": "first",
                "close": "first",
                "adjusted_close": "first",
                "volume": "first",
                "_ngay_goc": "first"
            })
        )

    # 10. Kiểm tra tính hợp lệ của giá
    dieu_kien_gia = (
        (df["open"].isna() | (df["open"] > 0))
        & (df["high"].isna() | (df["high"] > 0))
        & (df["low"].isna() | (df["low"] > 0))
        & (df["close"].isna() | (df["close"] > 0))
        & (
            df["adjusted_close"].isna()
            | (df["adjusted_close"] > 0)
        )
        & (df["volume"].isna() | (df["volume"] >= 0))
        & (
            df["high"].isna()
            | df["low"].isna()
            | (df["high"] >= df["low"])
        )
        & (
            df["high"].isna()
            | df["open"].isna()
            | (df["high"] >= df["open"])
        )
        & (
            df["high"].isna()
            | df["close"].isna()
            | (df["high"] >= df["close"])
        )
        & (
            df["low"].isna()
            | df["open"].isna()
            | (df["low"] <= df["open"])
        )
        & (
            df["low"].isna()
            | df["close"].isna()
            | (df["low"] <= df["close"])
        )
    )

    # Xuất các dòng giá bất hợp lý
    loi_gia = df[~dieu_kien_gia].copy()

    if not loi_gia.empty:
        luu_csv(
            loi_gia,
            "can_doi_chieu_gia_bat_hop_ly.csv",
            INTERIM_DIR
        )

    df = df[dieu_kien_gia].copy()

    # 11. Xóa cột phụ
    df = df.drop(
        columns=["_ngay_goc", "_uu_tien"],
        errors="ignore"
    )

    # 12. Sắp xếp dữ liệu
    df = df.sort_values(
        ["ticker", "trading_date"]
    ).reset_index(drop=True)

    return df


# ============================================================
# 4. LAM SACH DANH MUC NGAN HANG
# ============================================================

def lam_sach_danh_muc(df_goc):
    df = df_goc.copy()

    df = chuan_hoa_ma(df, "symbol")
    df = chuan_hoa_ma(df, "exchange")

    cot_chuoi = [
        "kind", "company_type", "icb_name4",
        "icb_name2", "name", "short_name"
    ]
    df = chuan_hoa_chuoi(df, cot_chuoi)

    # Mã ICB là mã phân loại, giữ dạng chuỗi để không mất số 0 nếu có.
    for cot in ["icb_level4", "icb_level2"]:
        if cot in df.columns:
            df[cot] = df[cot].astype("string").str.strip()

    if "listing_date" in df.columns:
        df = chuan_hoa_ngay(df, "listing_date")

    df = df.dropna(subset=["symbol"]).copy()
    df = loai_trung_lap_an_toan(df, ["symbol"], "danh_muc")

    # Không tự xóa PCB chỉ vì mã này không có trong bảng giá/BCTC.
    # Việc giữ hay loại phải dựa trên phạm vi mẫu nghiên cứu được chốt.
    return df


# ============================================================
# 5. LAM SACH BAO CAO TAI CHINH
# ============================================================

def chuan_hoa_ty_le(ser):
    """
    Chuẩn hóa ROE và ROA về dạng thập phân.

    Ví dụ:
    31.13% -> 0.3113
    31.13  -> 0.3113
    0.0463 -> 0.0463
    """

    chuoi = ser.astype("string").str.strip()

    co_phan_tram = chuoi.str.contains(
        "%",
        na=False
    )

    gia_tri = pd.to_numeric(
        chuoi.str.replace("%", "", regex=False),
        errors="coerce"
    )

    # Giá trị có dấu % hoặc trị tuyệt đối lớn hơn 1
    # được hiểu là biểu diễn theo phần trăm.
    can_chia = co_phan_tram | (gia_tri.abs() > 1)

    gia_tri.loc[can_chia] = (
        gia_tri.loc[can_chia] / 100
    )

    return gia_tri


def lam_sach_bctc(df_goc):
    df = df_goc.copy()

    df = chuan_hoa_ma(df, "ticker")

    # year
    df["year"] = pd.to_numeric(df["year"], errors="coerce").astype("Int64")

    # quarter: nhận cả 1, 2, 3, 4 và Q1, Q2, Q3, Q4
    quarter = (
        df["quarter"]
        .astype("string")
        .str.strip()
        .str.upper()
        .str.replace("Q", "", regex=False)
    )
    df["quarter"] = pd.to_numeric(
        quarter, errors="coerce"
    ).astype("Int64")

    cot_tien = [
        "total_assets", "total_equity", "profit_after_tax"
    ]
    df = chuan_hoa_so(df, cot_tien)

    for cot in ["roe", "roa"]:
        df[cot] = chuan_hoa_ty_le(df[cot])

    # Loại kỳ báo cáo không xác định hoặc ngoài phạm vi nghiên cứu.
    df = df.dropna(
        subset=["ticker", "year", "quarter"]
    ).copy()

    df = df[
        df["year"].between(NAM_BAT_DAU, NAM_KET_THUC)
        & df["quarter"].isin([1, 2, 3, 4])
    ].copy()

    df = loai_trung_lap_an_toan(
        df, ["ticker", "year", "quarter"], "bao_cao_tai_chinh"
    )

    # Các giá trị âm của lợi nhuận/ROE/ROA có thể hợp lệ.
    # Không xóa chỉ vì âm. Tổng tài sản/vốn chủ âm được xuất để kiểm tra.
    bat_thuong = df[
        (df["total_assets"] < 0)
        | (df["total_equity"] < 0)
    ].copy()

    if not bat_thuong.empty:
        luu_csv(
            bat_thuong,
            "can_doi_chieu_bctc_gia_tri_am.csv",
            INTERIM_DIR
        )

    # Không tự đổi đơn vị tiền tệ khi chưa xác minh từ nguồn.
    return df


# ============================================================
# 6. LAM SACH CHI SO THI TRUONG
# ============================================================

def lam_sach_thi_truong(df_goc):
    df = df_goc.copy()

    df = chuan_hoa_ma(df, "ticker")
    df = chuan_hoa_ngay(df, "date")

    df = chuan_hoa_so(
        df, ["open", "high", "low", "close", "volume"]
    )

    df = df.dropna(subset=["ticker", "date"]).copy()

    df = df[
        df["date"].dt.year.between(
            NAM_BAT_DAU, NAM_KET_THUC
        )
    ].copy()

    # Chỉ giữ 3 chỉ số đại diện cho 3 sàn của danh mục ngân hàng.
    # VN30INDEX không được tự ghép vào sàn HOSE.
    cac_chi_so_duoc_dung = set(SAN_SANG_CHI_SO.values())
    df = df[df["ticker"].isin(cac_chi_so_duoc_dung)].copy()

    df = loai_trung_lap_an_toan(
        df, ["ticker", "date"], "chi_so_thi_truong"
    )

    dieu_kien = (
    (df["open"].isna() | (df["open"] > 0))
    & (df["high"].isna() | (df["high"] > 0))
    & (df["low"].isna() | (df["low"] > 0))
    & (df["close"].isna() | (df["close"] > 0))
    & (df["volume"].isna() | (df["volume"] >= 0))

    # High phải lớn hơn hoặc bằng Low
    & (
        df["high"].isna()
        | df["low"].isna()
        | (df["high"] >= df["low"])
    )

    # High phải lớn hơn hoặc bằng Open, Close
    & (
        df["high"].isna()
        | df["open"].isna()
        | (df["high"] >= df["open"])
    )
    & (
        df["high"].isna()
        | df["close"].isna()
        | (df["high"] >= df["close"])
    )

    # Low phải nhỏ hơn hoặc bằng Open, Close
    & (
        df["low"].isna()
        | df["open"].isna()
        | (df["low"] <= df["open"])
    )
    & (
        df["low"].isna()
        | df["close"].isna()
        | (df["low"] <= df["close"])
    )
)

    loi = df.loc[~dieu_kien].copy()
    if not loi.empty:
        luu_csv(loi, "can_doi_chieu_chi_so_bat_hop_ly.csv", INTERIM_DIR)

    df = df.loc[dieu_kien].copy()

    # Đổi tên cột để không đè lên dữ liệu giá cổ phiếu.
    df = df.rename(columns={
        "ticker": "index_ticker",
        "date": "trading_date",
        "open": "index_open",
        "high": "index_high",
        "low": "index_low",
        "close": "index_close",
        "volume": "index_volume",
    })

    return df


# ============================================================
# 7. HOP NHAT 4 NGUON
# ============================================================

def hop_nhat_du_lieu(gia, danh_muc, bctc, thi_truong):
    # Ghép giá với danh mục: symbol trong danh mục tương ứng ticker giá.
    danh_muc_merge = danh_muc.rename(columns={"symbol": "ticker"})

    ket_qua = gia.merge(
        danh_muc_merge,
        on="ticker",
        how="left",
        validate="many_to_one",
        indicator="_match_danh_muc"
    )

    # Ghi nhận mã giá không có trong danh mục.
    khong_co_danh_muc = ket_qua[
        ket_qua["_match_danh_muc"] == "left_only"
    ].copy()
    if not khong_co_danh_muc.empty:
        luu_csv(
            khong_co_danh_muc,
            "gia_co_phieu_khong_khop_danh_muc.csv",
            INTERIM_DIR
        )

    ket_qua = ket_qua.drop(columns=["_match_danh_muc"])

    # Tạo năm/quý từ ngày giao dịch để ghép báo cáo tài chính.
    ket_qua["year"] = ket_qua["trading_date"].dt.year.astype("Int64")
    ket_qua["quarter"] = ket_qua["trading_date"].dt.quarter.astype("Int64")

    ket_qua = ket_qua.merge(
        bctc,
        on=["ticker", "year", "quarter"],
        how="left",
        validate="many_to_one",
        indicator="_match_bctc"
    )

    ket_qua["co_bao_cao_tai_chinh"] = (
        ket_qua["_match_bctc"] == "both"
    )
    ket_qua = ket_qua.drop(columns=["_match_bctc"])

    # Ánh xạ sàn của ngân hàng sang mã chỉ số thị trường.
    ket_qua["index_ticker"] = (
        ket_qua["exchange"].map(SAN_SANG_CHI_SO)
    )

    ket_qua = ket_qua.merge(
        thi_truong,
        on=["index_ticker", "trading_date"],
        how="left",
        validate="many_to_one",
        indicator="_match_thi_truong"
    )

    ket_qua["co_chi_so_thi_truong"] = (
        ket_qua["_match_thi_truong"] == "both"
    )
    ket_qua = ket_qua.drop(columns=["_match_thi_truong"])

    return ket_qua


# ============================================================
# 8. THONG KE VA CHAY TOAN BO QUY TRINH
# ============================================================

def main():
    print("Thư mục dự án:", ROOT)
    print("Thư mục dữ liệu thô:", RAW_DIR)

    # Đọc dữ liệu gốc
    raw = {
        ten: doc_csv(RAW_DIR / filename)
        for ten, filename in FILES.items()
    }

    for ten, df in raw.items():
        bao_cao_chat_luong(df, ten)

    # Làm sạch riêng từng bảng
    clean = {
        "gia": lam_sach_gia(raw["gia"]),
        "danh_muc": lam_sach_danh_muc(raw["danh_muc"]),
        "bctc": lam_sach_bctc(raw["bctc"]),
        "thi_truong": lam_sach_thi_truong(raw["thi_truong"]),
    }

    # Xuất từng bảng sạch
    luu_csv(clean["gia"], "gia_co_phieu_ngan_hang_sach.csv")
    luu_csv(clean["danh_muc"], "danh_muc_ngan_hang_icb_sach.csv")
    luu_csv(clean["bctc"], "bao_cao_tai_chinh_sach.csv")
    luu_csv(clean["thi_truong"], "chi_so_thi_truong_sach.csv")

    # Thống kê trước/sau cho từng bảng
    ten_nguon = {
        "gia": "gia_co_phieu_ngan_hang",
        "danh_muc": "danh_muc_ngan_hang_icb",
        "bctc": "bao_cao_tai_chinh",
        "thi_truong": "chi_so_thi_truong",
    }

    bao_cao_thong_ke = []
    for key in clean:
        tk = thong_ke_lam_sach(raw[key], clean[key])
        tk["bang_du_lieu"] = ten_nguon[key]
        bao_cao_thong_ke.append(tk)

    df_thong_ke = pd.DataFrame(bao_cao_thong_ke)
    luu_csv(df_thong_ke, "bao_cao_thong_ke_lam_sach.csv")

    print("\nBÁO CÁO THỐNG KÊ LÀM SẠCH:")
    print(df_thong_ke.to_string(index=False))

    # Hợp nhất dữ liệu sau khi từng bảng đã được làm sạch.
    tong_hop = hop_nhat_du_lieu(
        clean["gia"],
        clean["danh_muc"],
        clean["bctc"],
        clean["thi_truong"]
    )

    luu_csv(tong_hop, "du_lieu_tong_hop_2020_2024.csv")

    print("\n===== KẾT QUẢ HỢP NHẤT =====")
    print("Số dòng:", len(tong_hop))
    print("Số cột:", len(tong_hop.columns))
    print("Số dòng có BCTC:", int(tong_hop["co_bao_cao_tai_chinh"].sum()))
    print("Số dòng có chỉ số thị trường:", int(tong_hop["co_chi_so_thi_truong"].sum()))
    print("Số dòng thiếu ít nhất một trường:", int(tong_hop.isna().any(axis=1).sum()))

    # Kiểm tra khóa sau hợp nhất.
    khoa_sau_ghep = ["ticker", "trading_date"]
    print(
        "Số khóa ticker-ngày bị trùng sau hợp nhất:",
        int(tong_hop.duplicated(subset=khoa_sau_ghep).sum())
    )

    print("\nHOÀN THÀNH QUY TRÌNH LÀM SẠCH.")


if __name__ == "__main__":
    main()
