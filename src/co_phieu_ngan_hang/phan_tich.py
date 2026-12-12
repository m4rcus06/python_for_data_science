import pandas as pd
import numpy as np
import scipy
import json
import platform
from .cau_hinh import CauHinh
from .lop_co_so import LoiDuLieuError, ThieuCotError
from typing import Any
from pathlib import Path

class BoTinhChiSoTaiChinh:
    """Tinh toan cac chi so tai chinh, ty suat sinh loi va bien dong gia."""

    COT_CAN_TINH_LAI_SUAT = ("ticker", "trading_date", "close")
    COT_TAI_CHINH = ("total_assets", "total_equity", "profit_after_tax", "roe", "roa")

    def __init__(self, cau_hinh: CauHinh):
        self._cau_hinh = cau_hinh

    def tinh_lai_suat_ngay(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tinh loi suat ngay theo tung ma, uu tien gia dong cua da dieu chinh.

        Tham so:
            df: bang gia co cac cot ticker, trading_date va close.
        Tra ve:
            Bang da sap theo ma va ngay, co them year, daily_return va
            index_return neu co cot index_close.
        Ngoai le:
            LoiDuLieuError: khi bang gia rong.
            ThieuCotError: khi thieu cot bat buoc.
        """
        if df.empty:
            raise LoiDuLieuError(f"{type(self).__name__}: tinh_lai_suat_ngay: DataFrame rong")
        for c in self.COT_CAN_TINH_LAI_SUAT:
            if c not in df.columns:
                raise ThieuCotError(f"{type(self).__name__}: tinh_lai_suat_ngay: Thieu cot : {c}")

        kq = df.copy()
        kq["trading_date"] = pd.to_datetime(kq["trading_date"], errors = "coerce")
        kq = kq.dropna(subset=["trading_date"]).sort_values(["ticker", "trading_date"])
        kq["year"] = kq["trading_date"].dt.year

        if "adjusted_close" in kq.columns and kq["adjusted_close"].notna().any():
            cot_gia = "adjusted_close"
        else:
            cot_gia = "close"

        #pct_change: tinh % thay doi cho moi ngay
        kq["daily_return"] = kq.groupby("ticker")[cot_gia].pct_change()

        if "index_close" in kq.columns:
            kq["index_return"] = kq.groupby("ticker")["index_close"].pct_change()
        return kq

    def tong_hop_theo_nam(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tong hop du lieu giao dich thanh mot dong cho moi ma co phieu va nam.

        Tra ve:
            Bang gia dau va cuoi nam, ty suat nam, do lech chuan cua loi suat
            ngay, so phien co loi suat va nhom quy mo. Cac chi so tai chinh
            va thi truong duoc tong hop khi co du lieu.
        """
        df_ngay = self.tinh_lai_suat_ngay(df)
        cot_gia = ("adjusted_close" if "adjusted_close" in df_ngay.columns and df_ngay["adjusted_close"].notna().any()
                    else "close")

        nhom = df_ngay.groupby(["ticker", "year"], as_index = False)
        bang_nam = nhom.agg(
            gia_dau_nam=(cot_gia, "first"),
            gia_cuoi_nam=(cot_gia, "last"),
            bien_dong_gia=("daily_return", "std"),
            so_phien=("daily_return", "count")
        )

        bang_nam["ty_suat_nam"] = (
            bang_nam["gia_cuoi_nam"] - bang_nam["gia_dau_nam"]
        ) / bang_nam["gia_dau_nam"]

        cot_mo_ta = [c for c in ("bank_name", "exchange") if c in df_ngay.columns]
        if cot_mo_ta:
            thong_tin = df_ngay.groupby(["ticker", "year"], as_index = False)[cot_mo_ta].first()
            bang_nam = bang_nam.merge(thong_tin, on=["ticker", "year"], how="left")

        if "index_return" in df_ngay.columns:
            tt_nam = df_ngay.groupby(["ticker", "year"], as_index = False).agg(
                bien_dong_thi_truong=("index_return", "std"),
                ty_suat_thi_truong=(
                    "index_close",
                    lambda s: (s.dropna().iloc[-1] - s.dropna().iloc[0]) / s.dropna().iloc[0] if len(s.dropna()) >= 2 else np.nan
                )
            )
            bang_nam = bang_nam.merge(tt_nam, on=["ticker", "year"], how="left")

        cot_tc_co = [c for c in self.COT_TAI_CHINH if c in df_ngay.columns]
        if cot_tc_co:
            tc_nam = df_ngay.groupby(["ticker", "year"], as_index = False)[cot_tc_co].mean()
            bang_nam = bang_nam.merge(tc_nam, on=["ticker", "year"], how="left")

        return self.phan_nhom_quy_mo(bang_nam)

    def phan_nhom_quy_mo(self, df_nam: pd.DataFrame) -> pd.DataFrame:
        """Gan nhom quy mo theo tong tai san trung binh cua tung ngan hang.

        Tra ve:
            Ban sao cua bang nam co them cot nhom_quy_mo. Khi co tu ba ma
            co du lieu tai san, chia thanh ba nhom theo phan vi. Khi chi co
            mot hoac hai ma co du lieu, gan nhom Trung binh cho ca bang.
            Khi thieu cot tai san hoac cot toan gia tri thieu, gan nhan null.
        """
        kq = df_nam.copy()
        if "total_assets" not in kq.columns or kq["total_assets"].dropna().empty:
            kq["nhom_quy_mo"] = "null"
            return kq

        tai_san_tb = kq.groupby("ticker")["total_assets"].mean().dropna()
        if len(tai_san_tb) >= 3:
            nhan = pd.qcut(
                tai_san_tb,
                q=3,
                labels=["Nho", "Trung binh", "Lon"],
                duplicates="drop"
            )
            kq["nhom_quy_mo"] = kq["ticker"].map(nhan).astype("object").fillna("null")
        else:
            kq["nhom_quy_mo"] = "Trung binh"
        return kq

class BoPhanTichNganHang:
    """Phan tich bien dong gia co phieu ngan hang va moi lien he tai chinh"""

    def __init__(self, bo_tinh_chi_so: BoTinhChiSoTaiChinh, cau_hinh: CauHinh):
        self._bo_tinh = bo_tinh_chi_so
        self._cau_hinh = cau_hinh
        self._df_nam: pd.DataFrame | None = None

    def __getitem__(self, ticker: str) -> pd.DataFrame:
        """Tra ve du lieu cua mot ma co phieu theo thu tu nam tang dan.

        Ngoai le:
            LoiDuLieuError: khi chua co bang nam hoac khong tim thay ma.
        """
        if self._df_nam is None:
            raise LoiDuLieuError(f"{type(self).__name__}: __getitem__: Chua co du lieu nam")
        ma = ticker.strip().upper()
        kq = self._df_nam[self._df_nam["ticker"] == ma].copy()
        if kq.empty:
            raise LoiDuLieuError(f"{type(self).__name__}: __getitem__: Khong tim thay {ma}")
        return kq.sort_values("year")

    def _tinh_tuong_quan(self, df: pd.DataFrame, cot_x: str, cot_y: str) -> dict[str, Any]:
        """Tinh he so Pearson va Spearman giua hai cot tren cac cap gia tri day du.

        Tra ve:
            Tu dien gom hai he so, ca hai bang None neu thieu cot hoac co
            it hon ba cap gia tri day du.
        """
        if cot_x not in df.columns or cot_y not in df.columns:
            return {"pearson": None, "spearman": None}
        hop_le = df[[cot_x, cot_y]].dropna()
        if len(hop_le) < 3:
            return {"pearson": None, "spearman": None}
        return {
            "pearson": round(float(hop_le[cot_x].corr(hop_le[cot_y], method="pearson")), 4),
            "spearman":  round(float(hop_le[cot_x].corr(hop_le[cot_y], method="spearman")), 4)
        }

    def phan_tich_bien_dong_gia(self, df_nam: pd.DataFrame) -> dict[str, Any]:
        """Thong ke bien dong gia theo nam va xep hang ngan hang theo bien dong trung binh.

        Tra ve:
            Cac bang thong ke, nhom ngan hang dung dau va cuoi bang xep hang,
            cung nam va ma ngan hang co bien dong trung binh cao nhat, thap nhat.
        """
        so_top = int(self._cau_hinh.phan_tich.get("so_ngan_hang_top", 10))

        theo_nam = (
            df_nam.groupby("year", as_index = False).agg(
                bien_dong_tb = ("bien_dong_gia", "mean"),
                bien_dong_trung_vi = ("bien_dong_gia", "median"),
                ty_suat_nam_tb = ("ty_suat_nam", "mean"),
                so_ngan_hang = ("ticker", "nunique")
            ).sort_values("year")
        )

        cot_nhom = ["ticker"] + (["bank_name"] if "bank_name" in df_nam.columns else [])
        xep_hang = (
            df_nam.groupby(cot_nhom, as_index = False).agg(
                bien_dong_tb = ("bien_dong_gia", "mean"),
                ty_suat_nam_tb = ("ty_suat_nam", "mean")
            ).sort_values("bien_dong_tb", ascending = False)
        )

        nam_cao = theo_nam.loc[theo_nam["bien_dong_tb"].idxmax()]
        nam_thap = theo_nam.loc[theo_nam["bien_dong_tb"].idxmin()]
        return {
            "bang_theo_nam": theo_nam,
            "bang_xep_hang": xep_hang,
            "top_bien_dong_cao": xep_hang.head(so_top),
            "top_bien_dong_thap": xep_hang.tail(so_top).sort_values("bien_dong_tb", ascending=True),
            "nam_bien_dong_cao_nhat": int(nam_cao["year"]),
            "gia_tri_bien_dong_cao_nhat": round(float(nam_cao["bien_dong_tb"]), 6),
            "nam_bien_dong_thap_nhat": int(nam_thap["year"]),
            "gia_tri_bien_dong_thap_nhat": round(float(nam_thap["bien_dong_tb"]), 6),
            "ngan_hang_bien_dong_cao_nhat": str(xep_hang.iloc[0]["ticker"]),
            "ngan_hang_bien_dong_thap_nhat": str(xep_hang.iloc[-1]["ticker"])
        }

    def phan_tich_theo_quy_mo(self, df_nam: pd.DataFrame) -> dict[str, Any]:
        """So sanh bien dong gia va ty suat nam giua cac nhom quy mo.

        Tra ve:
            Bang thong ke theo nhom va he so tuong quan cua bien dong gia
            voi tong tai san va von chu so huu.
        """
        bang_nhom = (
            df_nam.groupby("nhom_quy_mo", as_index = False).agg(
                bien_dong_tb = ("bien_dong_gia", "mean"),
                bien_dong_trung_vi = ("bien_dong_gia", "median"),
                ty_suat_nam_tb = ("ty_suat_nam", "mean"),
                so_quan_sat = ("ticker", "count")
            )
        )

        return {
            "bang_theo_nhom_quy_mo": bang_nhom,
            "tuong_quan_tong_tai_san": self._tinh_tuong_quan(
                df_nam, "total_assets", "bien_dong_gia"
            ),
            "tuong_quan_von_chu_so_huu": self._tinh_tuong_quan(
                df_nam, "total_equity", "bien_dong_gia"
            ),
        }

    def phan_tich_sinh_loi(self, df_nam: pd.DataFrame) -> dict[str, Any]:
        """Phan tich moi lien he giua bien dong gia va kha nang sinh loi.

        Tra ve:
            He so tuong quan voi ROE, ROA va loi nhuan sau thue, bang trung
            binh theo ngan hang va hai nhom doi chieu theo ROE va bien dong gia.
        """
        cot_nhom = ["ticker"] + (["bank_name"] if "bank_name" in df_nam.columns else [])
        cot_can = [c for c in ("bien_dong_gia", "roe", "roa", "profit_after_tax") if c in df_nam.columns]
        tb_ngan_hang = df_nam.groupby(cot_nhom, as_index = False)[cot_can].mean()

        ngan_hang_on_dinh = pd.DataFrame()
        ngan_hang_rui_ro = pd.DataFrame()
        if "roe" in tb_ngan_hang.columns and tb_ngan_hang["roe"].notna().any():
            med_roe = tb_ngan_hang["roe"].median()
            med_bd = tb_ngan_hang["bien_dong_gia"].median()
            ngan_hang_on_dinh = tb_ngan_hang[
                (tb_ngan_hang["roe"] >= med_roe) & (tb_ngan_hang["bien_dong_gia"] <= med_bd)
            ].sort_values("roe", ascending = False)
            ngan_hang_rui_ro = tb_ngan_hang[
                (tb_ngan_hang["roe"] < med_roe) & (tb_ngan_hang["bien_dong_gia"] > med_bd)
            ].sort_values("bien_dong_gia", ascending = False)

        return {
            "tuong_quan_roe": self._tinh_tuong_quan(df_nam, "roe", "bien_dong_gia"),
            "tuong_quan_roa": self._tinh_tuong_quan(df_nam, "roa", "bien_dong_gia"),
            "tuong_quan_loi_nhuan": self._tinh_tuong_quan(
                df_nam, "profit_after_tax", "bien_dong_gia"
            ),
            "bang_sinh_loi_tb": tb_ngan_hang,
            "nhom_sinh_loi_cao_bien_dong_thap": ngan_hang_on_dinh,
            "nhom_sinh_loi_thap_bien_dong_cao": ngan_hang_rui_ro,
        }

    def phan_tich_thi_truong(self, df_nam: pd.DataFrame) -> pd.DataFrame:
        """So sanh bien dong va ty suat cua co phieu voi chi so thi truong.

        Tra ve:
            Bang trung binh theo nam va theo san neu co cot exchange.
            Tra ve bang rong neu thieu cot bien_dong_thi_truong.
        """
        if "bien_dong_thi_truong" not in df_nam.columns:
            return pd.DataFrame()

        cot_nhom = ["year"] + (["exchange"] if "exchange" in df_nam.columns else [])
        return (
            df_nam.groupby(cot_nhom, as_index = False).agg(
                bien_dong_co_phieu_tb = ("bien_dong_gia", "mean"),
                bien_dong_thi_truong_tb = ("bien_dong_thi_truong", "mean"),
                ty_suat_co_phieu_tb = ("ty_suat_nam", "mean"),
                ty_suat_thi_truong_tb = ("ty_suat_thi_truong", "mean")
            ).sort_values(cot_nhom)
        )

    def tong_hop_du_lieu(self, df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
        """Luu bang chi so nam va tinh trung binh cac chi so theo nhom.

        Tham so:
            df: bang du lieu giao dich theo ngay.
            theo: danh sach cot dung de nhom cac dong trong bang nam.
        Tra ve:
            Bang trung binh cua cac chi so hien co theo tung nhom.
        Ngoai le:
            LoiDuLieuError: khi bang dau vao rong.
            ThieuCotError: khi thieu cot bat buoc hoac cot dung de nhom.
        """
        if df.empty:
            raise LoiDuLieuError(f"{type(self).__name__}: tong_hop_du_lieu: DataFrame rong")
        
        df_nam = self._bo_tinh.tong_hop_theo_nam(df)

        cot_thieu = [c for c in theo if c not in df_nam.columns]
        if cot_thieu:
            raise ThieuCotError(
                f"{type(self).__name__}: tong_hop_du_lieu: Thieu cot {', '.join(cot_thieu)}"
            )
        self._df_nam = df_nam

        cot_tinh = [
            c
            for c in ("bien_dong_gia", "ty_suat_nam", "total_assets", "roe", "roa")
            if c in df_nam.columns
        ]
        return df_nam.groupby(theo, as_index = False)[cot_tinh].mean()

    def tra_loi_cau_hoi(self, df: pd.DataFrame) -> dict[str, Any]:
        """Tong hop ket qua phan tich tu bang giao dich theo ngay.

        Tra ve:
            Tu dien chua so lieu tom tat, bang chi so nam va ket qua phan tich
            bien dong gia, quy mo, kha nang sinh loi va thi truong.
        """
        df_nam = self._bo_tinh.tong_hop_theo_nam(df)
        self._df_nam = df_nam

        kq_bd = self.phan_tich_bien_dong_gia(df_nam)
        kq_qm = self.phan_tich_theo_quy_mo(df_nam)
        kq_sl = self.phan_tich_sinh_loi(df_nam)
        kq_tt = self.phan_tich_thi_truong(df_nam)

        bang_qm = kq_qm["bang_theo_nhom_quy_mo"].set_index("nhom_quy_mo")
        bd_lon = round(float(bang_qm.loc["Lon", "bien_dong_tb"]), 6) if "Lon" in bang_qm.index else None
        bd_nho = round(float(bang_qm.loc["Nho", "bien_dong_tb"]), 6) if "Nho" in bang_qm.index else None

        tom_tat_so = {
            "nam_bien_dong_cao_nhat": kq_bd["nam_bien_dong_cao_nhat"],
            "bien_dong_trung_binh_cao_nhat": kq_bd["gia_tri_bien_dong_cao_nhat"],
            "nam_bien_dong_thap_nhat": kq_bd["nam_bien_dong_thap_nhat"],
            "bien_dong_trung_binh_thap_nhat": kq_bd["gia_tri_bien_dong_thap_nhat"],
            "ngan_hang_bien_dong_cao_nhat": kq_bd["ngan_hang_bien_dong_cao_nhat"],
            "ngan_hang_bien_dong_thap_nhat": kq_bd["ngan_hang_bien_dong_thap_nhat"],
            "bien_dong_nhom_tai_san_lon": bd_lon,
            "bien_dong_nhom_tai_san_nho": bd_nho,
            "tuong_quan_tong_tai_san": kq_qm["tuong_quan_tong_tai_san"]["pearson"],
            "tuong_quan_roe": kq_sl["tuong_quan_roe"]["pearson"],
            "tuong_quan_roa": kq_sl["tuong_quan_roa"]["pearson"],
        }

        return {
            "tom_tat_so": tom_tat_so,
            "bang_chi_so_nam": df_nam,
            "bien_dong_gia": kq_bd,
            "quy_mo": kq_qm,
            "sinh_loi": kq_sl,
            "thi_truong": kq_tt,
        }

class BoXuatKetQua:
    """Xuat cac bang phan tich CSV va tep tong hop ket_qua/tom_tat.json."""

    def __init__(self, cau_hinh: CauHinh) -> None:
        self._cau_hinh = cau_hinh
        self._thu_muc_bang = Path(cau_hinh.duong_dan.get("thu_muc_bang", "ket_qua/bang"))
        self._tep_tom_tat = Path(cau_hinh.duong_dan.get("tep_tom_tat", "ket_qua/tom_tat.json"))

    def xuat_bang_csv(self, ket_qua: dict[str, Any]) -> list[Path]:
        """Ghi cac bang ket qua co du lieu ra CSV va tra ve danh sach duong dan da ghi."""
        self._thu_muc_bang.mkdir(parents=True, exist_ok=True)
        cac_bang: dict[str, pd.DataFrame] = {
            "b1_chi_so_theo_nam.csv": ket_qua["bang_chi_so_nam"],
            "b2_bien_dong_theo_nam.csv": ket_qua["bien_dong_gia"]["bang_theo_nam"],
            "b3_xep_hang_ngan_hang.csv": ket_qua["bien_dong_gia"]["bang_xep_hang"],
            "b4_bien_dong_theo_quy_mo.csv": ket_qua["quy_mo"]["bang_theo_nhom_quy_mo"],
            "b5_sinh_loi_va_bien_dong.csv": ket_qua["sinh_loi"]["bang_sinh_loi_tb"],
            "b6_so_sanh_thi_truong.csv": ket_qua["thi_truong"],
        }

        ds_duong_dan: list[Path] = []
        for ten_tep, df_bang in cac_bang.items():
            if isinstance(df_bang, pd.DataFrame) and not df_bang.empty:
                duong_dan = self._thu_muc_bang / ten_tep
                df_bang.to_csv(duong_dan, index=False, encoding="utf-8-sig")
                ds_duong_dan.append(duong_dan)
        return ds_duong_dan

    def xuat_tom_tat_json(
        self,
        ket_qua: dict[str, Any],
        ds_bang: list[Path] | None = None,
        ds_hinh: list[Path] | None = None,
        so_dong_tho: int = 0,
        so_dong_sach: int = 0,
        thong_ke_ls: dict[str, int] | None = None,
        thoi_gian_giay: float = 0.0,
    ) -> Path:
        """Ghi ket qua tom tat va thong tin lan chay ra JSON.

        Tham so:
            ket_qua: ket qua phan tich chua muc tom_tat_so.
            ds_bang: duong dan cac bang CSV da xuat.
            ds_hinh: duong dan cac hinh da xuat.
            so_dong_tho: so dong du lieu truoc khi lam sach.
            so_dong_sach: so dong du lieu sau khi lam sach.
            thong_ke_ls: so lieu thong ke qua trinh lam sach.
            thoi_gian_giay: thoi gian chay tinh bang giay.
        Tra ve:
            Duong dan tep JSON da ghi.
        """
        self._tep_tom_tat.parent.mkdir(parents=True, exist_ok=True)
        nhom_info = self._cau_hinh.thong_tin_nhom

        noi_dung = {
            "nhom": str(nhom_info.get("nhom", "")),
            "thanh_vien": list(nhom_info.get("thanh_vien", [])),
            "cau_hoi": str(nhom_info.get("cau_hoi", "")).strip(),
            "nguon_du_lieu": list(self._cau_hinh.nguon_du_lieu),
            "so_dong_tho": int(so_dong_tho),
            "so_dong_sach": int(so_dong_sach),
            "thong_ke_lam_sach": thong_ke_ls or {
                "gia_tri_thieu": 0,
                "ban_ghi_trung": 0,
                "kieu_sai": 0,
                "danh_muc_chuan_hoa": 0,
            },
            "ket_qua": ket_qua["tom_tat_so"],
            "hinh": [p.as_posix() for p in (ds_hinh or [])],
            "bang": [p.as_posix() for p in (ds_bang or [])],
            "seed": self._cau_hinh.seed,
            "phien_ban_python": platform.python_version(),
            "thoi_gian_chay_giay": round(float(thoi_gian_giay), 2),
        }

        with self._tep_tom_tat.open("w", encoding="utf-8") as f:
            json.dump(noi_dung, f, ensure_ascii=False, indent=2)
        return self._tep_tom_tat


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tong hop cac chi so tai chinh theo danh sach cot nhom."""
    cfg = CauHinh.tu_tep()
    bo_tinh = BoTinhChiSoTaiChinh(cfg)
    bo_phan_tich = BoPhanTichNganHang(bo_tinh, cfg)
    return bo_phan_tich.tong_hop_du_lieu(df, theo)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Phan tich toan dien va tra ve ket qua tra loi cau hoi nghien cuu."""
    cfg = CauHinh.tu_tep()
    bo_tinh = BoTinhChiSoTaiChinh(cfg)
    bo_phan_tich = BoPhanTichNganHang(bo_tinh, cfg)
    return bo_phan_tich.tra_loi_cau_hoi(df)