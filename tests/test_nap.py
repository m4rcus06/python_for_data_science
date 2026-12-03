"""Kiem thu don vi cho mo-dun nap du lieu (src/co_phieu_ngan_hang/nap.py)."""

from pathlib import Path

import pandas as pd
import pytest

from src.co_phieu_ngan_hang.cau_hinh import CauHinh
from src.co_phieu_ngan_hang.lop_co_so import LoiDuLieuError, ThieuCotError
from src.co_phieu_ngan_hang.nap import (
    NapChiSoThiTruong,
    NapDanhMucNganHang,
    NapGiaCoPhieu,
    nap_du_lieu,
)


def test_nap_du_lieu_binh_thuong(tmp_path: Path) -> None:
    """Nap tep CSV gia co phieu hop le tra ve DataFrame du dong va cot."""
    tep = tmp_path / "gia_mau.csv"
    tep.write_text(
        "ticker,trading_date,open,high,low,close,adjusted_close,volume\n"
        "VCB,2023-01-03,80.0,82.0,79.5,81.5,81.5,1200000\n"
        "ACB,2023-01-03,22.0,22.5,21.8,22.3,22.3,950000\n",
        encoding="utf-8",
    )

    df = nap_du_lieu(tep)

    assert isinstance(df, pd.DataFrame)
    assert len(df) == 2
    assert list(df["ticker"]) == ["VCB", "ACB"]


def test_nap_du_lieu_thieu_cot(tmp_path: Path) -> None:
    """Ca bien 1: tep thieu cot bat buoc phat ngoai le ThieuCotError."""
    tep = tmp_path / "gia_thieu_cot.csv"
    tep.write_text(
        "ticker,trading_date,open,close\n"
        "VCB,2023-01-03,80.0,81.5\n",
        encoding="utf-8",
    )

    with pytest.raises(ThieuCotError):
        nap_du_lieu(tep)


def test_nap_du_lieu_bang_rong(tmp_path: Path) -> None:
    """Ca bien 2: tep chi co dong tieu de (0 dong) phat LoiDuLieuError."""
    tep = tmp_path / "gia_rong.csv"
    tep.write_text(
        "ticker,trading_date,open,high,low,close,adjusted_close,volume\n",
        encoding="utf-8",
    )

    with pytest.raises(LoiDuLieuError):
        nap_du_lieu(tep)


def test_nap_danh_muc_va_chi_so_doi_ten_cot(tmp_path: Path) -> None:
    """Kiem tra lop con nap danh muc va chi so tu dong anh xa ten cot chuan."""
    cfg = CauHinh.tu_tep()

    tep_dm = tmp_path / "danh_muc.csv"
    tep_dm.write_text(
        "symbol,exchange,icb_level4,icb_name2,name,listing_date\n"
        "VCB,HOSE,8355,Ngan hang,Vietcombank,2009-06-30\n",
        encoding="utf-8",
    )
    bo_nap_dm = NapDanhMucNganHang(
        tep_dm,
        cfg.cot_bat_buoc["danh_muc_ngan_hang"],
        cfg.anh_xa_cot["danh_muc_ngan_hang"],
    )
    df_dm = bo_nap_dm.nap()
    assert len(bo_nap_dm) == 1
    assert {"ticker", "bank_name", "icb_code", "icb_level_2"}.issubset(
        df_dm.columns
    )

    tep_cs = tmp_path / "chi_so.csv"
    tep_cs.write_text(
        "ticker,date,open,high,low,close,volume\n"
        "VNINDEX,2023-01-03,1007.0,1045.0,1007.0,1043.9,520000000\n",
        encoding="utf-8",
    )
    bo_nap_cs = NapChiSoThiTruong(
        tep_cs,
        cfg.cot_bat_buoc["chi_so_thi_truong"],
        cfg.anh_xa_cot["chi_so_thi_truong"],
    )
    df_cs = bo_nap_cs.nap()
    assert len(bo_nap_cs) == 1
    assert {
        "index_ticker",
        "trading_date",
        "index_close",
        "index_volume",
    }.issubset(df_cs.columns)