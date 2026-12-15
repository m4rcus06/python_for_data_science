from abc import ABC, abstractmethod
from pathlib import Path
import pandas as pd

class LoiDuAnError(Exception):
    """Ngoai le goc cho moi loi chu dong cua ctrinh"""
    pass

class LoiCauHinhError(LoiDuAnError):
    """Dung khi thieu hoac sai cu phap cua file yaml"""
    pass

class ThieuCotError(LoiDuAnError):
    """Dung khi bang thieu cot bat buoc"""
    pass

class LoiDuLieuError(LoiDuAnError):
    "Dung khi tep khong ton tai, bang rong, cot quan trong toan la gi tri NaN"
    pass

class BoNapDuLieu(ABC):
    """Dung cho viec doc va kiem tra luoc do cot cua 4 nguon du lieu"""

    """
    Tham so:
        + duong_dan: str hoac Path
        + cot_bat_buoc: mot list cac str
        + anh_xa_cot: dict: str -> str
    Tra ve: None
    """
    def __init__(self, duong_dan: str | Path, cot_bat_buoc: list[str], anh_xa_cot: dict[str, str] | None = None):
        self._duong_dan = Path(duong_dan)
        self._cot_bat_buoc = list(cot_bat_buoc)
        self._anh_xa_cot = dict(anh_xa_cot) if anh_xa_cot is not None else {}
        self._so_dong = 0 #kieu int

    @property
    def duong_dan(self) -> Path:
        """Tra ve duong dan cua thu muc dang lam viec""" 
        return self._duong_dan

    @abstractmethod
    def nap(self) -> pd.DataFrame:
        """Dung de nap du lieu tu 4 nguon, viet rieng cho tung lop con"""

    def kt_tep_ton_tai(self) -> None:
        """Kiem tra duong dan nguon va bao LoiDuLieuError neu duong dan khong ton tai."""
        if not self._duong_dan.exists():
            raise LoiDuLieuError(f"Duong dan {str(self._duong_dan)} khong ton tai.")

    def chuan_hoa_va_kt(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chuan hoa va anh xa ten cot sang cac cot bat buoc, neu thieu cot thi raise ThieuCotError"""
        if df.empty:
            raise LoiDuLieuError(f"tep {self._duong_dan} khong ton tai (Raise tu BoNapDuLieu/chuan_hoa_va_kt).")
        kq = df.copy()
        kq.columns = [str(c).strip().lower() for c in kq.columns]
        
        if self._anh_xa_cot:
            kq = kq.rename(columns=self._anh_xa_cot)

        cot_thieu = [c for c in self._cot_bat_buoc if c not in kq.columns]
        if cot_thieu:
            raise ThieuCotError(f"{self._duong_dan} Thieu cot: {', '.join(cot_thieu)}")
        self._so_dong = len(kq)
        return kq

    def __len__(self) -> int:
        """Tra ve do dai la so dong"""
        return self._so_dong
    def __repr__(self) -> str:
        """Mo ta class"""
        return f"{self.__class__.__name__}((duong dan = {self._duong_dan}, (so dong = {len(self)}))"
    
        