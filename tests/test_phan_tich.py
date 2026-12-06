"""Kiem thu don vi cho mo-dun tinh chi so va phan tich ngan hang."""

from math import sqrt

import pandas as pd
import pytest

from src.co_phieu_ngan_hang.cau_hinh import CauHinh
from src.co_phieu_ngan_hang.lop_co_so import LoiDuLieuError, ThieuCotError
from src.co_phieu_ngan_hang.phan_tich import (
    BoTinhChiSoTaiChinh,
    tong_hop,
    tra_loi_cau_hoi,
)


def _tao_df_phan_tich_mau() -> pd.DataFrame:
    """Tao bang da ghep cua ba ngan hang, moi ma co ba phien giao dich."""
    return pd.DataFrame(
        {
            "ticker": ["VCB"] * 3 + ["ACB"] * 3 + ["PGB"] * 3,
            "trading_date": ["2023-01-03", "2023-01-04", "2023-01-05"] * 3,
            "close": [100.0, 100.0, 110.0, 100.0, 100.0, 120.0, 100.0, 100.0, 130.0],
            "total_assets": [300_000.0] * 3 + [200_000.0] * 3 + [100_000.0] * 3,
            "roe": [0.15] * 3 + [0.10] * 3 + [0.05] * 3,
            "roa": [0.03] * 3 + [0.02] * 3 + [0.01] * 3,
            "exchange": ["HOSE"] * 9,
            "index_close": [1000.0, 1000.0, 1050.0] * 3,
        }
    )


def test_tinh_lai_suat_ngay_binh_thuong() -> None:
    """Sap xep theo ngay va tinh lai suat tu gia dieu chinh theo tung ma."""
    df = pd.DataFrame(
        {
            "ticker": ["VCB", "ACB", "VCB", "ACB"],
            "trading_date": ["2023-01-04", "2023-01-03", "2023-01-03", "2023-01-04"],
            "close": [120.0, 50.0, 100.0, 50.0],
            "adjusted_close": [110.0, 50.0, 100.0, 45.0],
        }
    )
    ban_sao_ban_dau = df.copy()
    bo_tinh = BoTinhChiSoTaiChinh(CauHinh.tu_tep())

    kq = bo_tinh.tinh_lai_suat_ngay(df)

    pd.testing.assert_frame_equal(df, ban_sao_ban_dau)
    assert list(kq["ticker"]) == ["ACB", "ACB", "VCB", "VCB"]
    assert list(kq["year"]) == [2023] * 4
    assert list(kq["daily_return"].isna()) == [True, False, True, False]
    assert list(kq["daily_return"].dropna()) == pytest.approx([-0.10, 0.10])


def test_tong_hop_theo_nam_so_lieu_tinh_tay() -> None:
    """Doi chieu bien dong va ty suat nam voi ket qua tinh tay."""
    kq = tong_hop(_tao_df_phan_tich_mau(), theo=["year"])

    # Lai suat ngay cua ba ma lan luot la [0, 10%], [0, 20%], [0, 30%].
    # Do lech chuan mau cua [0, r] bang r / sqrt(2).
    assert list(kq["year"]) == [2023]
    assert kq.loc[0, "bien_dong_gia"] == pytest.approx(0.20 / sqrt(2))
    assert kq.loc[0, "ty_suat_nam"] == pytest.approx(0.20)
    assert kq.loc[0, "total_assets"] == pytest.approx(200_000.0)


def test_tra_loi_cau_hoi_binh_thuong() -> None:
    """Kiem tra xep hang, phan nhom quy mo, tuong quan va chi so thi truong."""
    kq = tra_loi_cau_hoi(_tao_df_phan_tich_mau())

    xep_hang = kq["bien_dong_gia"]["bang_xep_hang"]
    assert list(xep_hang["ticker"]) == ["PGB", "ACB", "VCB"]

    bang_nam = kq["bang_chi_so_nam"].set_index("ticker")
    assert bang_nam["nhom_quy_mo"].to_dict() == {
        "PGB": "Nho",
        "ACB": "Trung binh",
        "VCB": "Lon",
    }
    assert kq["tom_tat_so"]["tuong_quan_tong_tai_san"] == pytest.approx(-1.0)
    assert kq["sinh_loi"]["tuong_quan_roe"]["pearson"] == pytest.approx(-1.0)
    assert kq["sinh_loi"]["tuong_quan_roa"]["pearson"] == pytest.approx(-1.0)

    thi_truong = kq["thi_truong"]
    assert list(thi_truong["exchange"]) == ["HOSE"]
    assert thi_truong.iloc[0]["bien_dong_thi_truong_tb"] == pytest.approx(0.05 / sqrt(2))
    assert thi_truong.iloc[0]["ty_suat_thi_truong_tb"] == pytest.approx(0.05)


def test_tong_hop_bang_rong() -> None:
    """Bang rong phat ngoai le LoiDuLieuError."""
    df_rong = _tao_df_phan_tich_mau().iloc[:0]

    with pytest.raises(LoiDuLieuError):
        tong_hop(df_rong, theo=["year"])


def test_tra_loi_cau_hoi_thieu_cot() -> None:
    """Thieu cot gia dong cua phat ngoai le ThieuCotError."""
    df_thieu = _tao_df_phan_tich_mau().drop(columns="close")

    with pytest.raises(ThieuCotError, match="close"):
        tra_loi_cau_hoi(df_thieu)


def test_tong_hop_thieu_cot_nhom() -> None:
    """Cot dung de gom nhom phai co trong bang tong hop theo nam."""
    with pytest.raises(ThieuCotError, match="bank_name"):
        tong_hop(_tao_df_phan_tich_mau(), theo=["bank_name"])
