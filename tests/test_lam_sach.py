
import pandas as pd
from pathlib import Path


# ==========================================
# 1. ĐƯỜNG DẪN
# ==========================================

ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = ROOT / "data" / "processed"


# ==========================================
# 2. ĐỌC DỮ LIỆU
# ==========================================

def doc_csv(ten_file):
    path = DATA_DIR / ten_file

    if not path.exists():
        raise FileNotFoundError(f"Không tìm thấy: {path}")

    return pd.read_csv(path, encoding="utf-8-sig")


# ==========================================
# 3. KIỂM TRA KIỂU DỮ LIỆU
# ==========================================

def kiem_tra_kieu_du_lieu(df, ten_bang, cot_can_kiem_tra):
    print(f"\n===== KIỂU DỮ LIỆU: {ten_bang} =====")

    for cot, kieu_mong_muon in cot_can_kiem_tra.items():

        if cot not in df.columns:
            print(f"[THIẾU CỘT] {cot}")
            continue

        kieu_thuc_te = str(df[cot].dtype)

        print(
            f"{cot}: "
            f"thực tế = {kieu_thuc_te}, "
            f"mong muốn = {kieu_mong_muon}"
        )


# ==========================================
# 4. KIỂM TRA GIÁ TRỊ THIẾU
# ==========================================

def kiem_tra_thieu(df, ten_bang):
    print(f"\n===== GIÁ TRỊ THIẾU: {ten_bang} =====")

    ket_qua = df.isna().sum()

    print(ket_qua[ket_qua > 0])

    print("Tổng số ô thiếu:", int(df.isna().sum().sum()))


# ==========================================
# 5. KIỂM TRA TRÙNG LẶP
# ==========================================

def kiem_tra_trung(df, ten_bang, khoa):
    print(f"\n===== TRÙNG LẶP: {ten_bang} =====")

    print(
        "Trùng toàn bộ dòng:",
        int(df.duplicated().sum())
    )

    print(
        "Trùng khóa:",
        int(df.duplicated(subset=khoa).sum())
    )


# ==========================================
# 6. KIỂM TRA GIÁ CỔ PHIẾU
# ==========================================

def kiem_tra_gia(df):
    print("\n===== KIỂM TRA GIÁ CỔ PHIẾU =====")

    cot_gia = [
        "open",
        "high",
        "low",
        "close",
        "adjusted_close"
    ]

    for cot in cot_gia:
        if cot in df.columns:
            print(
                f"{cot} <= 0:",
                int((df[cot].dropna() <= 0).sum())
            )

    print(
        "Khối lượng âm:",
        int((df["volume"].dropna() < 0).sum())
    )

    loi_high_low = (
        df["high"].notna()
        & df["low"].notna()
        & (df["high"] < df["low"])
    )

    print(
        "High < Low:",
        int(loi_high_low.sum())
    )

    loi_high_close = (
        df["high"].notna()
        & df["close"].notna()
        & (df["high"] < df["close"])
    )

    print(
        "High < Close:",
        int(loi_high_close.sum())
    )

    loi_low_close = (
        df["low"].notna()
        & df["close"].notna()
        & (df["low"] > df["close"])
    )

    print(
        "Low > Close:",
        int(loi_low_close.sum())
    )


# ==========================================
# 7. KIỂM TRA ROE, ROA
# ==========================================

def kiem_tra_ty_le(df):
    print("\n===== KIỂM TRA ROE, ROA =====")

    for cot in ["roe", "roa"]:

        if cot not in df.columns:
            continue

        print(f"\n{cot.upper()}")

        print("Kiểu dữ liệu:", df[cot].dtype)

        print("Giá trị nhỏ nhất:", df[cot].min())

        print("Giá trị lớn nhất:", df[cot].max())

        print(
            "Số giá trị ngoài khoảng [-1, 1]:",
            int((df[cot].abs() > 1).sum())
        )


# ==========================================
# 8. KIỂM TRA DANH MỤC NGÂN HÀNG
# ==========================================

def kiem_tra_danh_muc(df):
    print("\n===== DANH MỤC NGÂN HÀNG =====")

    print(
        "Mã ngân hàng trùng:",
        int(df["symbol"].duplicated().sum())
    )

    print(
        "Mã ngân hàng viết thường:",
        int(
            df["symbol"].dropna()
            .ne(df["symbol"].dropna().str.upper())
            .sum()
        )
    )

    print(
        "Mã ngân hàng có khoảng trắng:",
        int(
            df["symbol"].dropna()
            .ne(df["symbol"].dropna().str.strip())
            .sum()
        )
    )

    print(
        "Tên ngân hàng thiếu:",
        int(df["name"].isna().sum())
    )

    print(
        "Sàn giao dịch thiếu:",
        int(df["exchange"].isna().sum())
    )


# ==========================================
# 9. CHƯƠNG TRÌNH CHÍNH
# ==========================================

def main():

    gia = doc_csv(
        "gia_co_phieu_ngan_hang_sach.csv"
    )

    danh_muc = doc_csv(
        "danh_muc_ngan_hang_icb_sach.csv"
    )

    bctc = doc_csv(
        "bao_cao_tai_chinh_sach.csv"
    )

    # Chuyển ngày về datetime sau khi đọc CSV
    gia["trading_date"] = pd.to_datetime(
        gia["trading_date"],
        errors="coerce"
    )

    # Kiểm tra kiểu dữ liệu
    kiem_tra_kieu_du_lieu(
        gia,
        "Giá cổ phiếu",
        {
            "ticker": "string",
            "trading_date": "datetime",
            "open": "numeric",
            "high": "numeric",
            "low": "numeric",
            "close": "numeric",
            "volume": "numeric"
        }
    )

    kiem_tra_kieu_du_lieu(
        bctc,
        "Báo cáo tài chính",
        {
            "ticker": "string",
            "year": "numeric",
            "quarter": "numeric",
            "roe": "numeric",
            "roa": "numeric"
        }
    )

    # Kiểm tra dữ liệu thiếu
    kiem_tra_thieu(gia, "Giá cổ phiếu")
    kiem_tra_thieu(bctc, "Báo cáo tài chính")
    kiem_tra_thieu(danh_muc, "Danh mục ngân hàng")

    # Kiểm tra trùng lặp
    kiem_tra_trung(
        gia,
        "Giá cổ phiếu",
        ["ticker", "trading_date"]
    )

    kiem_tra_trung(
        bctc,
        "Báo cáo tài chính",
        ["ticker", "year", "quarter"]
    )

    kiem_tra_trung(
        danh_muc,
        "Danh mục ngân hàng",
        ["symbol"]
    )

    # Kiểm tra giá
    kiem_tra_gia(gia)

    # Kiểm tra ROE, ROA
    kiem_tra_ty_le(bctc)

    # Kiểm tra danh mục
    kiem_tra_danh_muc(danh_muc)


if __name__ == "__main__":
    main()
