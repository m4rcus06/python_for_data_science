from pathlib import Path
import pandas as pd
from .cau_hinh import CauHinh
from .lop_co_so import BoNapDuLieu, LoiDuLieuError

def doc_csv(duong_dan: Path) -> pd.DataFrame:
    """Doc mot file .csv va kiem tra cac loi"""
    encodes = ("utf-8-sig", "utf-8", "latin-1")
    loi_cuoi: Exception | None = None
    for enc in encodes:
        try:
            return pd.read_csv(duong_dan, encoding=enc, na_values=["-", ""])
        except pd.errors.EmptyDataError as err:
            raise LoiDuLieuError(f"Tep rong hoac khong co tieu de: {duong_dan}") from err
        except pd.errors.ParserError as err:
            raise LoiDuLieuError(f"Tep CSV sai dinh dang: {duong_dan}") from err
        except UnicodeDecodeError as err:
            loi_cuoi = err
            continue
    raise LoiDuLieuError(f"Khong doc duoc tep {duong_dan}: {loi_cuoi}")

class NapGiaCoPhieu(BoNapDuLieu):
    """Nap du lieu gia co phieu tu raw CSV"""

    def nap(self) -> pd.DataFrame:
        """Doc tep gia_co_phieu va kiem tra"""
        self.kt_tep_ton_tai()
        df = doc_csv(self._duong_dan)
        return self.chuan_hoa_va_kt(df)

class NapDanhMucNganHang(BoNapDuLieu):
    """Nap du lieu danh muc ngan hang tu raw CSV"""

    def nap(self) -> pd.DataFrame:
        """Doc tep danh_muc_ngan_hang_icb va kiem tra"""
        self.kt_tep_ton_tai()
        df = doc_csv(self._duong_dan)
        return self.chuan_hoa_va_kt(df)

class NapBaoCaoTaiChinh(BoNapDuLieu):
    """Nap du lieu bao cao tai chinh tu raw CSV"""

    def nap(self) -> pd.DataFrame:
        """Doc tep bao_cao_tai_chinh va kiem tra"""
        self.kt_tep_ton_tai()
        df = doc_csv(self._duong_dan)
        return self.chuan_hoa_va_kt(df)

class NapChiSoThiTruong(BoNapDuLieu):
    """Nap du lieu chi so thi truong raw CSV"""

    def nap(self) -> pd.DataFrame:
        """Doc tep chi_so_thi_truong va kiem tra"""
        self.kt_tep_ton_tai()
        df = doc_csv(self._duong_dan)
        return self.chuan_hoa_va_kt(df)

def tao_bo_nap_tat_ca(cau_hinh: CauHinh) -> dict[str, BoNapDuLieu]:
    """Tao ra 4 bo nap du lieu tuong ung voi tung loai du lieu"""
    dd = cau_hinh.duong_dan
    cot = cau_hinh.cot_bat_buoc
    ax = cau_hinh.anh_xa_cot

    return {"gia_co_phieu": NapGiaCoPhieu(dd["gia_co_phieu"], cot["gia_co_phieu"], ax.get("gia_co_phieu")),
            "danh_muc_ngan_hang": NapDanhMucNganHang(dd["danh_muc_ngan_hang"], cot["danh_muc_ngan_hang"], ax.get("danh_muc_ngan_hang")),
            "bao_cao_tai_chinh": NapBaoCaoTaiChinh(dd["bao_cao_tai_chinh"], cot["bao_cao_tai_chinh"], ax.get("bao_cao_tai_chinh")),
            "chi_so_thi_truong": NapChiSoThiTruong(dd["chi_so_thi_truong"], cot["chi_so_thi_truong"], ax.get("chi_so_thi_truong"))}

def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Nhan vao mot duong dan tep va tu dong chon lop nap cho tep do"""
    cfg = CauHinh.tu_tep()
    tep = Path(duong_dan)

    if not tep.exists():
        raise LoiDuLieuError(f"tep {str(duong_dan)} ko ton tai")

    df_raw = doc_csv(tep)
    if df_raw.empty:
        raise LoiDuLieuError(f"Khong co du lieu {str(duong_dan)}")

    cot_co = {str(c).strip() for c in df_raw.columns}
    if "kind" in cot_co:
        bo_nap = NapDanhMucNganHang(tep, cfg.cot_bat_buoc["danh_muc_ngan_hang"], cfg.anh_xa_cot.get("danh_muc_ngan_hang"))
    elif "index_change" in cot_co:
        bo_nap = NapChiSoThiTruong(tep, cfg.cot_bat_buoc["chi_so_thi_truong"], cfg.anh_xa_cot.get("chi_so_thi_truong"))
    elif "quarter" in cot_co:
        bo_nap = NapBaoCaoTaiChinh(tep, cfg.cot_bat_buoc["bao_cao_tai_chinh"], cfg.anh_xa_cot.get("bao_cao_tai_chinh"))
    else:
        bo_nap = NapGiaCoPhieu(tep, cfg.cot_bat_buoc["gia_co_phieu"], cfg.anh_xa_cot.get("gia_co_phieu"))
    return bo_nap.nap()
