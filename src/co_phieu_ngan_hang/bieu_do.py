"""Ve cac bieu do bien dong gia va chi so tai chinh cua ngan hang."""

from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import pandas as pd
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.ticker import PercentFormatter

from .cau_hinh import CauHinh
from .lop_co_so import LoiCauHinhError, LoiDuLieuError, ThieuCotError
from .phan_tich import BoPhanTichNganHang, BoTinhChiSoTaiChinh


class BoVeBieuDo:
    """Ve nam hinh cho bao cao va hai hinh bo sung tu cung ket qua phan tich.

    Tham so:
        cau_hinh: cau hinh DPI va anh xa chi so thi truong theo san.
    Tra ve:
        Doi tuong dung de xuat hinh PNG.
    Ngoai le:
        LoiCauHinhError: khi DPI khong phai so nguyen tu 150 tro len.
    """

    def __init__(self, cau_hinh: CauHinh) -> None:
        self._dpi = cau_hinh.phan_tich.get("dpi_bieu_do", 150)
        if not isinstance(self._dpi, int) or self._dpi < 150:
            raise LoiCauHinhError("dpi_bieu_do phai la so nguyen tu 150 tro len.")
        anh_xa = cau_hinh.lam_sach.get("anh_xa_chi_so_sang_san", {})
        self._chi_so_theo_san = {san: chi_so for chi_so, san in anh_xa.items()}

    @staticmethod
    def _tao_hinh(tieu_de: str, truc_x: str, truc_y: str) -> tuple[Figure, Axes]:
        """Tao hinh va truc ve voi tieu de, nhan hai truc va luoi ngang."""
        hinh = Figure(figsize=(8, 4.8), layout="constrained")
        truc = hinh.subplots()
        truc.set(title=tieu_de, xlabel=truc_x, ylabel=truc_y)
        truc.grid(axis="y", alpha=0.2)
        truc.set_axisbelow(True)
        return hinh, truc

    @staticmethod
    def _truc_bien_dong(truc: Axes) -> None:
        """Dinh dang truc tung theo phan tram va dat can duoi bang 0."""
        truc.yaxis.set_major_formatter(PercentFormatter(1, decimals=1))
        truc.set_ylim(bottom=0)

    def _bien_dong_theo_nam(self, bang: pd.DataFrame) -> Figure:
        """Ve bien dong gia trung binh va trung vi cua cac ngan hang theo nam."""
        hinh, truc = self._tao_hinh("Biến động giá cổ phiếu ngân hàng", "Năm",
                                    "Biến động lợi suất ngày (%)")
        for cot, nhan in [("bien_dong_tb", "Trung bình"), ("bien_dong_trung_vi", "Trung vị")]:
            truc.plot(bang["year"], bang[cot], marker="o", label=nhan)
        truc.set_xticks(bang["year"])
        self._truc_bien_dong(truc)
        truc.legend()
        return hinh

    def _bien_dong_theo_quy_mo(self, bang: pd.DataFrame) -> Figure:
        """Ve bien dong gia trung binh theo nam cho tung nhom quy mo tai san.

        Ngoai le:
            LoiDuLieuError: khi khong co quan sat hop le de ve.
        """
        hinh, truc = self._tao_hinh("Biến động theo nhóm quy mô tài sản", "Năm",
                                    "Biến động lợi suất ngày trung bình (%)")
        nhan = {"Nho": "Nhỏ", "Trung binh": "Trung bình", "Lon": "Lớn"}
        mau = bang[bang["nhom_quy_mo"].isin(nhan)].dropna(subset=["bien_dong_gia"])
        if mau.empty:
            raise LoiDuLieuError("Khong co nhom_quy_mo va bien_dong_gia hop le de ve.")
        nhom = mau.pivot_table(index="year", columns="nhom_quy_mo", values="bien_dong_gia",
                               aggfunc="mean", observed=True)
        nam = sorted(bang["year"].unique())
        cot = [ten for ten in nhan if ten in nhom]
        do_rong = 0.8 / len(cot)
        for i, ten in enumerate(cot):
            vi_tri = [j + (i - (len(cot) - 1) / 2) * do_rong for j in range(len(nam))]
            truc.bar(vi_tri, nhom[ten].reindex(nam), width=do_rong, label=nhan[ten])
        truc.set_xticks(range(len(nam)), labels=nam)
        self._truc_bien_dong(truc)
        truc.legend(title="Quy mô")
        return hinh

    def _tai_san(self, bang: pd.DataFrame) -> Figure:
        """Ve tuong quan giua tong tai san (ty dong) va bien dong gia bang bieu do phan tan."""
        hinh, truc = self._tao_hinh("Tổng tài sản và biến động giá", "Tổng tài sản (tỷ đồng)",
                                    "Biến động lợi suất ngày (%)")
        mau = bang[["total_assets", "bien_dong_gia"]].dropna()
        truc.scatter(mau["total_assets"] / 1000, mau["bien_dong_gia"], alpha=0.6,
                     label="Một ngân hàng trong một năm")
        truc.set_xlim(left=0)
        self._truc_bien_dong(truc)
        truc.legend()
        return hinh

    def _sinh_loi(self, bang: pd.DataFrame, ket_qua: dict[str, Any]) -> Figure:
        """Ve bien dong gia theo ROE va ROA, kem he so Pearson va so quan sat cua tung bieu do."""
        hinh = Figure(figsize=(10, 4.8), layout="constrained")
        hai_truc = hinh.subplots(1, 2, sharey=True)
        for truc, cot in zip(hai_truc, ("roe", "roa")):
            mau = bang[[cot, "bien_dong_gia"]].dropna()
            r = ket_qua["tuong_quan_" + cot]["pearson"]
            he_so = f"{r:.3f}" if pd.notna(r) else "không xác định"
            truc.scatter(mau[cot], mau["bien_dong_gia"], alpha=0.6,
                         label="Một ngân hàng trong một năm")
            truc.set(title=f"Pearson r = {he_so} · n = {len(mau)}", xlabel=cot.upper() + " (%)")
            truc.xaxis.set_major_formatter(PercentFormatter(1, decimals=1))
            self._truc_bien_dong(truc)
            truc.legend(fontsize="small")
        hai_truc[0].set_ylabel("Biến động lợi suất ngày (%)")
        hinh.suptitle("Khả năng sinh lời và biến động giá cổ phiếu")
        return hinh

    def _thi_truong(self, bang: pd.DataFrame) -> Figure:
        """Ve bien dong gia co phieu va chi so tham chieu theo nam cho tung san.

        Ngoai le:
            LoiDuLieuError: khi bang khong co gia tri san giao dich hop le.
        """
        cac_san = sorted(bang["exchange"].dropna().unique())
        if not cac_san:
            raise LoiDuLieuError("Khong co exchange hop le de so sanh thi truong.")
        hinh = Figure(figsize=(4 * len(cac_san), 4.4), layout="constrained")
        cac_truc = hinh.subplots(1, len(cac_san), sharey=True, squeeze=False)[0]
        for truc, san in zip(cac_truc, cac_san):
            mau = bang.loc[bang["exchange"] == san].sort_values("year")
            chi_so = self._chi_so_theo_san.get(san, "Chỉ số tham chiếu")
            truc.plot(mau["year"], mau["bien_dong_co_phieu_tb"], "o-", label="Cổ phiếu ngân hàng")
            truc.plot(mau["year"], mau["bien_dong_thi_truong_tb"], "s--", label=chi_so)
            truc.set(title=san, xlabel="Năm", xticks=mau["year"])
            truc.legend(fontsize="small")
        
        self._truc_bien_dong(truc)
        cac_truc[0].set_ylabel("Biến động lợi suất ngày trung bình (%)")
        hinh.suptitle("Cổ phiếu ngân hàng và chỉ số tham chiếu theo sàn")
        return hinh

    def _xep_hang(self, bang: pd.DataFrame) -> Figure:
        """Ve bieu do thanh ngang xep cac ma co phieu theo bien dong gia trung binh."""
        mau = bang.dropna(subset=["bien_dong_tb"]).sort_values("bien_dong_tb")
        hinh, truc = self._tao_hinh("Các ngân hàng có biến động giá cao nhất",
                                    "Biến động lợi suất ngày trung bình (%)", "Mã cổ phiếu")
        hinh.set_figheight(max(4.8, 0.32 * len(mau) + 1.6))
        truc.barh(mau["ticker"], mau["bien_dong_tb"], label="Trung bình qua các năm")
        truc.xaxis.set_major_formatter(PercentFormatter(1, decimals=1))
        truc.set_xlim(left=0)
        truc.legend()
        return hinh

    def _ty_suat_nam(self, bang: pd.DataFrame) -> Figure:
        """Ve ty suat sinh loi trung binh cua cac co phieu ngan hang theo nam."""
        hinh, truc = self._tao_hinh("Tỷ suất sinh lời cổ phiếu ngân hàng theo năm",
                                    "Năm", "Tỷ suất sinh lời (%)")
        truc.axhline(0, color="gray", linewidth=1)
        truc.plot(bang["year"], bang["ty_suat_nam_tb"], "o-", label="Trung bình các ngân hàng")
        truc.set_xticks(bang["year"])
        truc.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
        truc.legend()
        return hinh

    def xuat_hinh(self, ket_qua: dict[str, Any], thu_muc_ra: str | Path) -> list[Path]:
        """Xuat bay hinh PNG theo thu tu H1 den H7.

        Tham so:
            ket_qua: ket qua tu BoPhanTichNganHang.tra_loi_cau_hoi.
            thu_muc_ra: thu muc luu hinh.
        Tra ve:
            Danh sach duong dan theo thu tu hinh trong bao cao va phan bo sung.
        Ngoai le:
            LoiDuLieuError: khi thieu du lieu de so sanh hoac khong ghi duoc hinh.
        """
        thu_muc = Path(thu_muc_ra)
        du_lieu_nam = ket_qua["bang_chi_so_nam"]
        bien_dong = ket_qua["bien_dong_gia"]
        theo_nam = bien_dong["bang_theo_nam"].sort_values("year")
        cac_hinh = [
            ("h1_bien_dong_theo_nam.png", self._bien_dong_theo_nam(theo_nam)),
            ("h2_bien_dong_theo_quy_mo.png", self._bien_dong_theo_quy_mo(du_lieu_nam)),
            ("h3_tong_tai_san.png", self._tai_san(du_lieu_nam)),
            ("h4_roe_roa.png", self._sinh_loi(du_lieu_nam, ket_qua["sinh_loi"])),
            ("h5_so_sanh_thi_truong.png", self._thi_truong(ket_qua["thi_truong"])),
            ("h6_xep_hang_ngan_hang.png", self._xep_hang(bien_dong["top_bien_dong_cao"])),
            ("h7_ty_suat_sinh_loi.png", self._ty_suat_nam(theo_nam)),
        ]
        try:
            thu_muc.mkdir(parents=True, exist_ok=True)
            with TemporaryDirectory(dir=thu_muc) as thu_muc_tam:
                for ten, hinh in cac_hinh:
                    hinh.savefig(Path(thu_muc_tam) / ten, dpi=self._dpi)
                for ten, _ in cac_hinh:
                    (Path(thu_muc_tam) / ten).replace(thu_muc / ten)
        except OSError as loi:
            raise LoiDuLieuError(f"Khong ghi duoc hinh vao {thu_muc}: {loi}") from loi
        return [thu_muc / ten for ten, _ in cac_hinh]


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Phan tich bang da ghep va ve cac bieu do cua do an.

    Tham so:
        df: du lieu sach theo ma va ngay, da ghep tai chinh va chi so thi truong.
        thu_muc_ra: thu muc dich cua cac tep PNG.
    Tra ve:
        Danh sach duong dan den bay hinh da luu.
    Ngoai le:
        ThieuCotError: khi thieu cot can cho cac bieu do.
        LoiDuLieuError: khi bang rong, du lieu khong du hoac khong ghi duoc hinh.
        LoiCauHinhError: khi cau hinh khong hop le.
    """
    if df.empty:
        raise LoiDuLieuError("ve_bieu_do: DataFrame rong.")
    cot_can = ("ticker", "trading_date", "close", "total_assets", "roe", "roa",
               "exchange", "index_close")
    for cot in cot_can:
        if cot not in df:
            raise ThieuCotError(f"ve_bieu_do: Thieu cot {cot}.")
        if df[cot].isna().all():
            raise LoiDuLieuError(f"ve_bieu_do: Cot {cot} toan gia tri thieu.")

    cau_hinh = CauHinh.tu_tep()
    phan_tich = BoPhanTichNganHang(BoTinhChiSoTaiChinh(cau_hinh), cau_hinh)
    try:
        ket_qua = phan_tich.tra_loi_cau_hoi(df)
    except (ValueError, IndexError, KeyError) as loi:
        raise LoiDuLieuError(f"Khong the tinh bang phan tich de ve: {loi}") from loi
    return BoVeBieuDo(cau_hinh).xuat_hinh(ket_qua, thu_muc_ra)
