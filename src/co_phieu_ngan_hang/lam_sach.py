"""Mo-dun lam sach va hop nhat du lieu cho 4 nguon du lieu ngan hang."""

import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import LoiDuLieuError

class BoLamSachDuLieu:
    """Chuan hoa va lam sach tung bang du lieu ma khong bien doi bang goc.
    Tham so:
        cau_hinh: doi tuong CauHinh chua tham so va nguong lam sach.
    Tra ve:
        Doi tuong BoLamSachDuLieu san sang xu ly tung bang.
    Ngoai le:
        Khong phat ngoai le khi khoi tao.
    """

    def __init__(self, cau_hinh: CauHinh) -> None:
        """Khoi tao bo lam sach voi cau hinh va bo dem dong loi.
        Tham so:
            cau_hinh: doi tuong CauHinh da kiem tra hop le.
        Tra ve:
            Khong tra ve gia tri.
        Ngoai le:
            Khong phat ngoai le.
        """
        self._cau_hinh = cau_hinh
        self._dong_loi: dict[str, pd.DataFrame] = {}

    @property
    def dong_loi(self) -> dict[str, pd.DataFrame]:
        """Tra ve tu dien cac dong bi loai de chay.py ghi vao nhat_ky.log.
        Tham so:
            Khong co.
        Tra ve:
            Tu dien anh xa ten bang sang DataFrame cac dong bi loai.
        Ngoai le:
            Khong phat ngoai le.
        """
        return self._dong_loi

    @staticmethod
    def chuan_hoa_chuoi(cot: pd.Series) -> pd.Series:
        """Cat khoang trang thua hai dau va gom khoang trang lien tiep.
        Tham so:
            cot: cot du lieu dang chuoi.
        Tra ve:
            Series da chuan hoa khoang trang.
        Ngoai le:
            Khong phat ngoai le.
        """
        return cot.astype("string").apply(lambda x: " ".join(x.split()) if pd.notna(x) else pd.NA)

    @staticmethod
    def chuan_hoa_ma(cot: pd.Series) -> pd.Series:
        """Chuyen ma co phieu sang chu in hoa va xoa toan bo khoang trang.
        Tham so:
            cot: cot ma co phieu hoac ma chi so.
        Tra ve:
            Series ma da viet hoa va xoa khoang trang.
        Ngoai le:
            Khong phat ngoai le.
        """
        return cot.astype("string").apply(
            lambda x: "".join(x.split()).upper() if pd.notna(x) else pd.NA
        )

    @staticmethod
    def chuan_hoa_ngay(cot: pd.Series) -> pd.Series:
        """Chuyen cot ngay dinh dang YYYY-MM-DD ve kieu datetime64.
        Tham so:
            cot: cot ngay dang chuoi YYYY-MM-DD hoac datetime.
        Tra ve:
            Series kieu datetime64[ns].
        Ngoai le:
            Khong phat ngoai le.
        """
        if pd.api.types.is_datetime64_any_dtype(cot):
            return pd.to_datetime(cot, errors="coerce")

        chuoi = cot.astype("string").str.strip()
        ngay = pd.to_datetime(chuoi, format="%Y-%m-%d", errors="coerce")
        con_thieu = ngay.isna()

        ngay.loc[con_thieu] = pd.to_datetime(
            chuoi.loc[con_thieu], format="%d/%m/%Y", errors="coerce"
        )
        return ngay

    @staticmethod
    def chuan_hoa_so(cot: pd.Series) -> pd.Series:
        """Xoa dau phay ngan cach hang nghin va ep kieu sang so thuc.
        Tham so:
            cot: cot gia tri so hoac chuoi chua so.
        Tra ve:
            Series kieu so thuc, gia tri loi thanh NaN.
        Ngoai le:
            Khong phat ngoai le.
        """
        if pd.api.types.is_numeric_dtype(cot):
            return pd.to_numeric(cot, errors="coerce")
        chuoi = (cot.astype("string").str.replace(",", "", regex=False).str.strip())
        return pd.to_numeric(chuoi, errors="coerce")

    @staticmethod
    def tinh_cap_ty_le(profit_after_tax: pd.Series, total_equity: pd.Series, total_assets: pd.Series
        ) -> tuple[pd.Series, pd.Series]:
        """Tinh lai ROE va ROA ve dang thap phan.
        Cong thuc:
            ROE = profit_after_tax / total_equity.
            ROA = profit_after_tax / total_assets.
        Ghi chu:
            Su dung von chu so huu va tong tai san cuoi ky
            thay vi gia tri binh quan.
            Mau so bang 0 hoac du lieu bi thieu cho ket qua NaN.
        """

        roe = profit_after_tax / total_equity.replace(0, np.nan)
        roa = profit_after_tax / total_assets.replace(0, np.nan)

        return roe, roa

    def lam_sach_gia(self, df: pd.DataFrame, loc_nam: bool | None = None) -> pd.DataFrame:
        """Loc giai doan cau hinh, doi don vi VND -> nghin VND, khu trung, loai sai OHLC.
        Tham so:
            df: DataFrame gia co phieu tho.
        Tra ve:
            DataFrame gia co phieu sach.
        Ngoai le:
            LoiDuLieuError: khi bang rong hoac cot khoa chinh toan gia tri thieu.
        """
        cot_kiem_tra = ["ticker", "trading_date", "open", "high", "low", "close", "volume"]
        if df.empty or any(c in df.columns and df[c].isna().all() for c in cot_kiem_tra):
            raise LoiDuLieuError("Bang gia co phieu rong hoac co cot trong yeu toan thieu.")

        ts = self._cau_hinh.lam_sach
        nam_bd = int(ts.get("nam_bat_dau", 2020))
        nam_kt = int(ts.get("nam_ket_thuc", 2024))
        nguong_gia = float(ts.get("nguong_quy_doi_gia", 999.0))

        if loc_nam is None:
            loc_nam = bool(ts.get("loc_nam", True))

        kq = df.copy()
        kq["ticker"] = self.chuan_hoa_ma(kq["ticker"])
        kq["trading_date"] = self.chuan_hoa_ngay(kq["trading_date"])

        cot_gia = ["open", "high", "low", "close", "adjusted_close"]
        for cot in cot_gia:
            if cot in kq.columns:
                kq[cot] = self.chuan_hoa_so(kq[cot])
        if "volume" in kq.columns:
            kq["volume"] = self.chuan_hoa_so(kq["volume"])

        hop_le_khoa = (kq["ticker"].notna() & (kq["ticker"] != "") & kq["trading_date"].notna())
        if loc_nam:
            hop_le_khoa = hop_le_khoa & kq["trading_date"].dt.year.between(nam_bd, nam_kt)

        self._dong_loi["gia_ngoai_pham_vi"] = kq[~hop_le_khoa].copy()
        kq = kq[hop_le_khoa].copy()

        for cot in cot_gia:
            if cot in kq.columns:
                kq[cot] = kq[cot].where(kq[cot] <= nguong_gia, kq[cot] / 1000.0)

        kq["_so_thieu"] = kq.isna().sum(axis=1)
        kq = kq.sort_values(["ticker", "trading_date", "_so_thieu"])
        trung = kq.duplicated(subset=["ticker", "trading_date"], keep="first")
        self._dong_loi["gia_trung_lap"] = kq[trung].drop(columns=["_so_thieu"])
        kq = kq[~trung].drop(columns=["_so_thieu"])

        hop_le_gia = (
            (kq["close"] > 0)
            & (kq["open"] > 0)
            & (kq["high"] > 0)
            & (kq["low"] > 0)
            & (kq["high"] >= kq["low"])
            & (kq["volume"] >= 0)
        )
        self._dong_loi["gia_bat_thuong"] = kq[~hop_le_gia].copy()
        return (kq[hop_le_gia].sort_values(["ticker", "trading_date"]).reset_index(drop=True))

    def lam_sach_danh_muc(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chuan hoa danh muc ngan hang, ten san va loai ma trung lap.
        Tham so:
            df: DataFrame danh muc ngan hang tho.
        Tra ve:
            DataFrame danh muc sach voi moi ticker duy nhat.
        Ngoai le:
            LoiDuLieuError: khi bang rong hoac cot ticker toan gia tri thieu.
        """
        if df.empty or df["ticker"].isna().all():
            raise LoiDuLieuError("Bang danh muc ngan hang rong hoac thieu ma.")

        anh_xa_san = self._cau_hinh.lam_sach.get("chuan_hoa_san", {"HOSE": "HOSE", "HNX": "HNX", "UPCOM": "UPCOM"})

        kq = df.copy()
        kq["ticker"] = self.chuan_hoa_ma(kq["ticker"])
        if "bank_name" in kq.columns:
            kq["bank_name"] = self.chuan_hoa_chuoi(kq["bank_name"])
        if "exchange" in kq.columns:
            san_tho = self.chuan_hoa_ma(kq["exchange"])
            kq["exchange"] = san_tho.map(anh_xa_san).fillna(san_tho)
        if "listing_date" in kq.columns:
            kq["listing_date"] = self.chuan_hoa_ngay(kq["listing_date"])

        kq = kq[kq["ticker"].notna() & (kq["ticker"] != "")].copy()
        trung_mask = kq.duplicated(subset=["ticker"], keep="first")
        self._dong_loi["danh_muc_trung"] = kq[trung_mask].copy()
        return kq[~trung_mask].sort_values("ticker").reset_index(drop=True)

    def lam_sach_bctc(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chuan hoa bao cao tai chinh theo quy, don vi trieu VND va ROE/ROA.
        Tham so:
            df: DataFrame bao cao tai chinh tho.
        Tra ve:
            DataFrame BCTC sach, thong nhat don vi va ty le thap phan.
        Ngoai le:
            LoiDuLieuError: khi bang rong hoac cot ticker toan gia tri thieu.
        """
        if df.empty or df["ticker"].isna().all():
            raise LoiDuLieuError("Bang bao cao tai chinh rong hoac thieu ma.")

        ts = self._cau_hinh.lam_sach
        nam_bd = int(ts.get("nam_bat_dau", 2020))
        nam_kt = int(ts.get("nam_ket_thuc", 2024))
        nguong_ts = float(ts.get("nguong_don_vi_vnd", 1e11))

        kq = df.copy()
        kq["ticker"] = self.chuan_hoa_ma(kq["ticker"])
        kq["year"] = pd.to_numeric(kq["year"], errors="coerce")
        kq["quarter"] = pd.to_numeric(
            kq["quarter"].astype("string").str.upper().str.replace("Q", "", regex=False).str.strip(),
            errors="coerce",
        )

        cot_tien = ["total_assets", "total_equity", "profit_after_tax"]
        for cot in cot_tien:
            if cot in kq.columns:
                kq[cot] = self.chuan_hoa_so(kq[cot])

        if "total_assets" in kq.columns:
            ghi_vnd = kq["total_assets"] > nguong_ts
            for cot in cot_tien:
                if cot in kq.columns:
                    kq.loc[ghi_vnd, cot] = kq.loc[ghi_vnd, cot] / 1_000_000.0

        if {"profit_after_tax", "total_equity", "total_assets"}.issubset(kq.columns):
            kq["roe"], kq["roa"] = self.tinh_cap_ty_le(
                kq["profit_after_tax"], kq["total_equity"], kq["total_assets"]
            )

        hop_le = (
            kq["ticker"].notna()
            & (kq["ticker"] != "")
            & kq["year"].between(nam_bd, nam_kt)
            & kq["quarter"].isin([1, 2, 3, 4])
        )
        self._dong_loi["bctc_loai"] = kq[~hop_le].copy()
        kq = kq[hop_le].copy()
        kq["year"] = kq["year"].astype(int)
        kq["quarter"] = kq["quarter"].astype(int)

        trung_mask = kq.duplicated(subset=["ticker", "year", "quarter"], keep="first")
        self._dong_loi["bctc_trung"] = kq[trung_mask].copy()
        return (
            kq[~trung_mask]
            .sort_values(["ticker", "year", "quarter"])
            .reset_index(drop=True)
        )

    def lam_sach_thi_truong(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lam sach chi so thi truong, anh xa san giao dich va tinh % thay doi.
        Tham so:
            df: DataFrame chi so thi truong tho.
        Tra ve:
            DataFrame chi so thi truong sach co cot exchange va index_change_pct.
        Ngoai le:
            LoiDuLieuError: khi bang rong hoac cot index_close toan gia tri thieu.
        """
        if df.empty or df["index_close"].isna().all():
            raise LoiDuLieuError("Bang chi so thi truong rong hoac thieu diem dong cua.")

        ts = self._cau_hinh.lam_sach
        nam_bd = int(ts.get("nam_bat_dau", 2020))
        nam_kt = int(ts.get("nam_ket_thuc", 2024))
        anh_xa_chi_so = ts.get(
            "anh_xa_chi_so_sang_san",
            {"VNINDEX": "HOSE", "HNXINDEX": "HNX", "UPCOMINDEX": "UPCOM"},
        )

        kq = df.copy()
        kq["trading_date"] = self.chuan_hoa_ngay(kq["trading_date"])
        kq["index_close"] = self.chuan_hoa_so(kq["index_close"])
        if "index_volume" in kq.columns:
            kq["index_volume"] = self.chuan_hoa_so(kq["index_volume"])

        if "index_ticker" in kq.columns:
            ma_cs = self.chuan_hoa_ma(kq["index_ticker"])
            kq["exchange"] = ma_cs.map(anh_xa_chi_so)
        elif "exchange" in kq.columns:
            san = self.chuan_hoa_ma(kq["exchange"])
            kq["exchange"] = san.map(anh_xa_chi_so).fillna(san)

        hop_le = (
            kq["exchange"].notna()
            & kq["trading_date"].notna()
            & kq["trading_date"].dt.year.between(nam_bd, nam_kt)
            & (kq["index_close"] > 0)
        )
        self._dong_loi["thi_truong_loai"] = kq[~hop_le].copy()
        kq = (
            kq[hop_le]
            .drop_duplicates(subset=["exchange", "trading_date"], keep="first")
            .sort_values(["exchange", "trading_date"])
            .reset_index(drop=True)
        )

        if "index_change_pct" not in kq.columns or kq["index_change_pct"].isna().all():
            kq["index_change_pct"] = (
                kq.groupby("exchange")["index_close"].pct_change() * 100.0
            )
        else:
            kq["index_change_pct"] = self.chuan_hoa_so(kq["index_change_pct"])

        return kq


    def thong_ke(
        self, truoc: pd.DataFrame, sau: pd.DataFrame
    ) -> dict[str, int]:
        """Thong ke khuyet tat va ket qua lam sach du lieu.
        Tham so:
            truoc: bang du lieu tho truoc khi lam sach.
            sau: bang du lieu sach sau khi xu ly.
        Tra ve:
            Tu dien co 4 khoa: gia_tri_thieu, ban_ghi_trung,
            kieu_sai, danh_muc_chuan_hoa.
        """
        df = truoc.copy()

        gia_tri_thieu = int(truoc.isna().sum().sum())

        kieu_sai = 0
        cot_so = [
            "open", "high", "low", "close",
            "adjusted_close", "volume", "year",
            "total_assets", "total_equity", "profit_after_tax",
            "index_close", "index_volume", "index_change_pct",
        ]

        for cot in cot_so:
            if cot in df.columns:
                df[cot] = self.chuan_hoa_so(df[cot])
                kieu_sai += int((truoc[cot].notna() & df[cot].isna()).sum())

        for cot in ["trading_date", "listing_date"]:
            if cot in df.columns:
                df[cot] = self.chuan_hoa_ngay(df[cot])
                kieu_sai += int((truoc[cot].notna() & df[cot].isna()).sum())

        for cot in ["ticker", "index_ticker"]:
            if cot in df.columns:
                df[cot] = self.chuan_hoa_ma(df[cot])

        if "quarter" in df.columns:
            df["quarter"] = pd.to_numeric(
                df["quarter"].astype("string").str.strip().str.upper()
                .str.replace(r"^Q([1-4])$", r"\1", regex=True),
                errors="coerce",
            )

        nguong_gia = self._cau_hinh.lam_sach.get("nguong_quy_doi_gia", 999.0)
        nguong_ts = self._cau_hinh.lam_sach.get("nguong_don_vi_vnd", 1e11)
        for cot in ["open", "high", "low", "close", "adjusted_close"]:
            if cot in df.columns:
                kieu_sai += int((df[cot] > nguong_gia).sum())
        if "total_assets" in df.columns:
            kieu_sai += int((df["total_assets"] > nguong_ts).sum())

        cac_khoa = [
            ["ticker", "year", "quarter"],
            ["index_ticker", "trading_date"],
            ["ticker", "trading_date"],
            ["ticker"],
        ]

        if "bank_name" in df.columns:
            df["bank_name"] = self.chuan_hoa_chuoi(df["bank_name"])

        if "exchange" in df.columns:
            anh_xa_san = self._cau_hinh.lam_sach.get("chuan_hoa_san", {})
            san_tho = self.chuan_hoa_ma(df["exchange"])
            df["exchange"] = san_tho.map(anh_xa_san).fillna(san_tho)

        khoa = next((k for k in cac_khoa if set(k).issubset(df.columns)), None,)

        ban_ghi_trung = int(df.duplicated(subset=khoa).sum())
        danh_muc_chuan_hoa = 0
        for cot in ["ticker", "index_ticker", "exchange", "bank_name"]:
            if cot in truoc.columns:
                a = truoc[cot].astype("string")
                b = df[cot].astype("string")
                danh_muc_chuan_hoa += int((a.notna() & b.notna() & a.ne(b)).sum())

        if "index_ticker" in df.columns:
            anh_xa_cs = self._cau_hinh.lam_sach.get("anh_xa_chi_so_sang_san", {})
            kieu_ma = df["index_ticker"].isin(anh_xa_cs.keys())
            danh_muc_chuan_hoa += int(kieu_ma.sum())

        return {
            "gia_tri_thieu": gia_tri_thieu,
            "ban_ghi_trung": ban_ghi_trung,
            "kieu_sai": kieu_sai,
            "danh_muc_chuan_hoa": danh_muc_chuan_hoa,
        }


class BoHopNhatDuLieu:
    """Ghep noi 4 bang da lam sach thanh bang du lieu phan tich tong hop.
    Tham so:
        bo_lam_sach: doi tuong BoLamSachDuLieu (quan he chua).
        cau_hinh: doi tuong CauHinh chua quy tac kiem tra sau hop nhat.
    Tra ve:
        Doi tuong BoHopNhatDuLieu san sang ghep 4 nguon du lieu.
    Ngoai le:
        Khong phat ngoai le khi khoi tao.
    """

    def __init__(self, bo_lam_sach: BoLamSachDuLieu, cau_hinh: CauHinh) -> None:
        """Khoi tao bo hop nhat du lieu voi bo lam sach va cau hinh.
        Tham so:
            bo_lam_sach: doi tuong BoLamSachDuLieu da khoi tao.
            cau_hinh: doi tuong CauHinh da kiem tra hop le.
        Tra ve:
            Khong tra ve gia tri.
        Ngoai le:
            Khong phat ngoai le.
        """
        self._bo_lam_sach = bo_lam_sach
        self._cau_hinh = cau_hinh
        self._thong_ke_khop: dict[str, int] = {}

    @property
    def thong_ke_khop(self) -> dict[str, int]:
        """Tra ve so dong khong khop khoa o tung buoc merge.
        Tham so:
            Khong co.
        Tra ve:
            Tu dien anh xa ten buoc ghep sang so ban ghi thieu thong tin khop.
        Ngoai le:
            Khong phat ngoai le.
        """
        return self._thong_ke_khop

    def hop_nhat(self,
        gia: pd.DataFrame,
        danh_muc: pd.DataFrame,
        bctc: pd.DataFrame,
        thi_truong: pd.DataFrame,
    ) -> pd.DataFrame:
        """Ghep 3 buoc: (1) ticker -> (2) ticker, year, quarter -> (3) exchange, trading_date.
        Tham so:
            gia: DataFrame gia co phieu da lam sach.
            danh_muc: DataFrame danh muc ngan hang da lam sach.
            bctc: DataFrame bao cao tai chinh da lam sach.
            thi_truong: DataFrame chi so thi truong da lam sach.
        Tra ve:
            DataFrame tong hop day du thong tin gia, danh muc, BCTC va chi so.
        Ngoai le:
            LoiDuLieuError: khi bang gia dau vao bi rong.
        """
        if gia.empty:
            raise LoiDuLieuError("Khong the hop nhat vi bang gia co phieu bi rong.")

        df = gia.copy()
        df["year"] = df["trading_date"].dt.year
        df["quarter"] = df["trading_date"].dt.quarter

        cot_dm = [
            c
            for c in ["ticker", "bank_name", "exchange", "icb_code", "icb_level_2", "listing_date"]
            if c in danh_muc.columns
        ]
        df = df.merge(danh_muc[cot_dm], on="ticker", how="left")
        self._thong_ke_khop["khong_khop_danh_muc"] = int(df["exchange"].isna().sum())

        cot_bctc = [
            c
            for c in [
                "ticker",
                "year",
                "quarter",
                "total_assets",
                "total_equity",
                "profit_after_tax",
                "roe",
                "roa",
            ]
            if c in bctc.columns
        ]
        df = df.merge(
            bctc[cot_bctc],
            on=["ticker", "year", "quarter"],
            how="left",
            validate="many_to_one",
            indicator="_ghep_bctc",
        )

        co_bctc = df["_ghep_bctc"].eq("both")
        self._thong_ke_khop["khong_khop_bctc"] = int(
            (~co_bctc).sum()
        )
        self._thong_ke_khop["khop_nhung_thieu_tai_san"] = int(
            (co_bctc & df["total_assets"].isna()).sum()
        )

        df = df.drop(columns="_ghep_bctc")
        cot_tt = [
            c
            for c in ["exchange", "trading_date", "index_close", "index_change_pct", "index_volume"]
            if c in thi_truong.columns
        ]
        df = df.merge(thi_truong[cot_tt], on=["exchange", "trading_date"], how="left")
        self._thong_ke_khop["khong_khop_thi_truong"] = int(df["index_close"].isna().sum())

        return df.sort_values(["ticker", "trading_date"]).reset_index(drop=True)


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Ham vo mong khoi tao BoLamSachDuLieu va goi cac ham lam sach
    Tham so:
        df: DataFrame du lieu gia co phieu tho.
    Tra ve:
        DataFrame moi da duoc lam sach.
    Ngoai le:
        LoiDuLieuError: khi bang rong hoac cot khoa chinh toan gia tri thieu.
    """
    bo_lam_sach = BoLamSachDuLieu(CauHinh.tu_tep())
    cot_co = set(df.columns)

    if {"quarter", "total_assets", "total_equity"} & cot_co:
        return bo_lam_sach.lam_sach_bctc(df)
    elif {"index_close", "index_ticker"} & cot_co:
        return bo_lam_sach.lam_sach_thi_truong(df)
    elif {"bank_name", "icb_code", "listing_date"} & cot_co:
        return bo_lam_sach.lam_sach_danh_muc(df)
    else:
        return bo_lam_sach.lam_sach_gia(df)


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Ham vo mong khoi tao BoLamSachDuLieu va goi thong_ke(truoc, sau).""
    Tham so:
        truoc: DataFrame truoc khi lam sach.
        sau: DataFrame sau khi lam sach.
    Tra ve:
        Tu dien gom 4 khoa: gia_tri_thieu, ban_ghi_trung,
        kieu_sai, danh_muc_chuan_hoa.
    Ngoai le:
        Khong phat ngoai le.
    """""
    bo_lam_sach = BoLamSachDuLieu(CauHinh.tu_tep())
    return bo_lam_sach.thong_ke(truoc, sau)
