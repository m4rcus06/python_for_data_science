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

def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Nhan vao mot duong dan tep va tu dong chon lop nap cho tep do"""
    cfg = CauHinh.tu_tep()
    tep = Path(duong_dan)

    if not tep.exists():
        raise LoiDuLieuError(f"tep {str(duong_dan)} ko ton tai")

    df_raw = doc_csv(tep)
    if df_raw.empty:
        raise LoiDuLieuError(f"Khong co du lieu {str(tep)}")

    cot_co = {str(c).strip().lower() for c in df_raw.columns}
    if {"symbol", "bank_name", "icb_level4", "icb_code"} & cot_co:
        ten_bang = "danh_muc_ngan_hang"
        lop_nap: type[BoNapDuLieu] = NapDanhMucNganHang
    elif {"index_ticker", "date", "index_close"} & cot_co:
        ten_bang = "chi_so_thi_truong"
        lop_nap = NapChiSoThiTruong
    elif {"quarter", "total_assets", "total_equity"} & cot_co:
        ten_bang = "bao_cao_tai_chinh"
        lop_nap = NapBaoCaoTaiChinh
    else:
        ten_bang = "gia_co_phieu"
        lop_nap = NapGiaCoPhieu

    bo_nap = lop_nap(
        tep,
        cfg.cot_bat_buoc[ten_bang],
        cfg.anh_xa_cot.get(ten_bang),
    )
    return bo_nap.nap()
