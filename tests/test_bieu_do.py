"""Kiem thu mo-dun ve va xuat bieu do PNG."""

from pathlib import Path

import pandas as pd
import pytest
from PIL import Image

from src.co_phieu_ngan_hang.bieu_do import ve_bieu_do
from src.co_phieu_ngan_hang.lop_co_so import LoiDuLieuError, ThieuCotError


def _tao_df_bieu_do_mau() -> pd.DataFrame:
    """Tao bang da ghep cua ba ngan hang tren hai san."""
    return pd.DataFrame(
        {
            "ticker": ["VCB"] * 3 + ["ACB"] * 3 + ["PGB"] * 3,
            "trading_date": ["2023-01-03", "2023-01-04", "2023-01-05"] * 3,
            "close": [80.0, 81.0, 80.0, 20.0, 21.0, 20.0, 12.0, 13.0, 11.0],
            "total_assets": [300_000.0] * 3 + [200_000.0] * 3 + [100_000.0] * 3,
            "roe": [0.15] * 3 + [0.10] * 3 + [0.05] * 3,
            "roa": [0.03] * 3 + [0.02] * 3 + [0.01] * 3,
            "exchange": ["HOSE"] * 6 + ["UPCOM"] * 3,
            "index_close": [1000.0, 1010.0, 1000.0] * 2 + [70.0, 70.5, 70.0],
        }
    )


def test_ve_bieu_do_binh_thuong(tmp_path: Path) -> None:
    """Xuat du bay hinh theo thu tu H1 den H7 va mo duoc tung tep PNG."""
    thu_muc_hinh = tmp_path / "hinh"
    print(" ---------- ", thu_muc_hinh)
    ten_hinh = [
        "h1_bien_dong_theo_nam.png",
        "h2_bien_dong_theo_quy_mo.png",
        "h3_tong_tai_san.png",
        "h4_roe_roa.png",
        "h5_so_sanh_thi_truong.png",
        "h6_xep_hang_ngan_hang.png",
        "h7_ty_suat_sinh_loi.png",
    ]

    ds_hinh = ve_bieu_do(_tao_df_bieu_do_mau(), thu_muc_hinh)

    assert ds_hinh == [thu_muc_hinh / ten for ten in ten_hinh]
    for tep in ds_hinh:
        with Image.open(tep) as hinh:
            assert hinh.format == "PNG"
            hinh.verify()


def test_ve_bieu_do_bang_rong(tmp_path: Path) -> None:
    """Bang rong phat ngoai le LoiDuLieuError."""
    df_rong = _tao_df_bieu_do_mau().iloc[:0]

    with pytest.raises(LoiDuLieuError):
        ve_bieu_do(df_rong, tmp_path)


def test_ve_bieu_do_thieu_cot(tmp_path: Path) -> None:
    """Thieu cot tong tai san phat ngoai le ThieuCotError."""
    df_thieu = _tao_df_bieu_do_mau().drop(columns="total_assets")

    with pytest.raises(ThieuCotError, match="total_assets"):
        ve_bieu_do(df_thieu, tmp_path)


def test_ve_bieu_do_cot_toan_thieu(tmp_path: Path) -> None:
    """Cot chi so thi truong toan gia tri thieu phat LoiDuLieuError."""
    df_thieu = _tao_df_bieu_do_mau().assign(index_close=None)

    with pytest.raises(LoiDuLieuError, match="index_close"):
        ve_bieu_do(df_thieu, tmp_path)
