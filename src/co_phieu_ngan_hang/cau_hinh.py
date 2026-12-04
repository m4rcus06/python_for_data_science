from pathlib import Path
from typing import Any
import yaml
from .lop_co_so import LoiCauHinhError

class CauHinh:
    _KHOA_BAT_BUOC = ("thong_tin_nhom", "nguon_du_lieu", "duong_dan", "cot_bat_buoc", "lam_sach", "phan_tich")

    def __init__(self, du_lieu: dict[str, Any]):
        self._kiem_tra_hop_le(du_lieu)
        self._du_lieu = du_lieu

    def _kiem_tra_hop_le(self, du_lieu: dict[str, Any]) -> None:
        """Kiem tra tinh hop le, neu du lieu khong hop le thi raise LoiCauHinhError"""
        thieu = [k for k in self._KHOA_BAT_BUOC if k not in du_lieu]
        if thieu:
            raise LoiCauHinhError(f"Thieu khoa bat buoc: {', '.join(thieu)}")

    @classmethod
    def tu_tep(cls, duong_dan: str | Path = "cau_hinh.yaml") -> "CauHinh":
        """Tao mot CauHinh tu tep duong_dan"""
        tep = Path(duong_dan)
        if not tep.exists():
            raise LoiCauHinhError(f"Tep khong ton tai: {str(tep)}")

        try:
            with tep.open("r", encoding="utf-8") as f:
                du_lieu = yaml.safe_load(f)
        except yaml.YAMLError as e:
            raise LoiCauHinhError(f"Loi cu phap yaml trong {tep}: {e}") from e

        if not isinstance(du_lieu, dict):
            raise LoiCauHinhError("Du lieu bat buoc la dict")
        
        return cls(du_lieu)

    @property
    def duong_dan(self) -> dict[str, Path]:
        """Tra ve tu dien cac duong dan tuong doi dang Path.
        Tham so:
            Khong co.
        Tra ve:
            Tu dien anh xa ten nguon hoac thu muc sang doi tuong Path.
        Ngoai le:
            Khong phat ngoai le.
        """
        return {
            khoa: Path(gia_tri)
            for khoa, gia_tri in self._du_lieu["duong_dan"].items()
        }

    @property
    def cot_bat_buoc(self) -> dict[str, list[str]]:
        """Tra ve danh sach cot bat buoc cho tung nguon du lieu.
        Tham so:
            Khong co.
        Tra ve:
            Tu dien anh xa ten bang sang danh sach ten cot chuan.
        Ngoai le:
            Khong phat ngoai le.
        """
        return self._du_lieu["cot_bat_buoc"]

    @property
    def anh_xa_cot(self) -> dict[str, dict[str, str]]:
        """Tra ve quy tac doi ten cot cho tung nguon du lieu.
        Tham so:
            Khong co.
        Tra ve:
            Tu dien anh xa ten bang sang quy tac doi ten cot.
        Ngoai le:
            Khong phat ngoai le.
        """
        return self._du_lieu.get("anh_xa_cot", {})

    @property
    def lam_sach(self) -> dict[str, Any]:
        """Tra ve cac tham so va nguong lam sach du lieu.
        Tham so:
            Khong co.
        Tra ve:
            Tu dien chua tham so lam sach.
        Ngoai le:
            Khong phat ngoai le.
        """
        return self._du_lieu["lam_sach"]

    @property
    def phan_tich(self) -> dict[str, Any]:
        """Tra ve cac tham so phan tich va ve bieu do.
        Tham so:
            Khong co.
        Tra ve:
            Tu dien chua tham so phan tich.
        Ngoai le:
            Khong phat ngoai le.
        """
        return self._du_lieu["phan_tich"]

    @property
    def thong_tin_nhom(self) -> dict[str, Any]:
        """Tra ve thong tin nhom de xuat vao tom_tat.json.
        Tham so:
            Khong co.
        Tra ve:
            Tu dien chua so nhom, danh sach MSSV va cau hoi phan tich.
        Ngoai le:
            Khong phat ngoai le.
        """
        return self._du_lieu["thong_tin_nhom"]

    @property
    def nguon_du_lieu(self) -> list[dict[str, str]]:
        """Tra ve danh sach mo ta cac nguon du lieu tho.
        Tham so:
            Khong co.
        Tra ve:
            Danh sach tu dien chua ten, loai va duong dan tung nguon.
        Ngoai le:
            Khong phat ngoai le.
        """
        return self._du_lieu["nguon_du_lieu"]

    @property
    def seed(self) -> int:
        """Tra ve gia tri seed co dinh de dam bao tinh tai lap.
        Tham so:
            Khong co.
        Tra ve:
            So nguyen seed.
        Ngoai le:
            Khong phat ngoai le.
        """
        return int(self._du_lieu["phan_tich"]["seed"])

    def __repr__(self) -> str:
        """Bieu dien chuoi ngan gon cua doi tuong CauHinh.
        Tham so:
            Khong co.
        Tra ve:
            Chuoi mo ta so nhom va gia tri seed.
        Ngoai le:
            Khong phat ngoai le.
        """
        nhom = self.thong_tin_nhom.get("nhom", "")
        return f"CauHinh(nhom='{nhom}', seed={self.seed})"
