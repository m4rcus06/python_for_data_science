"""Kiem thu don vi cho mo-dun lam sach va hop nhat du lieu."""

import pandas as pd
import pytest

from src.co_phieu_ngan_hang.cau_hinh import CauHinh
from src.co_phieu_ngan_hang.lam_sach import (
    BoHopNhatDuLieu,
    BoLamSachDuLieu,
    lam_sach,
    thong_ke_lam_sach,
)
from src.co_phieu_ngan_hang.lop_co_so import LoiDuLieuError


def _tao_df_gia_mau() -> pd.DataFrame:
    """Tao bang gia co phieu mau nho phuc vu kiem thu."""
    return pd.DataFrame(
        {
            "ticker": [" vcb ", "VCB", "acb"],
            "trading_date": ["2023-01-03", "2023-01-03", "2023-01-04"],
            "open": [80000.0, 80.0, -5.0],
            "high": [82000.0, 82.0, 23.0],
            "low": [79500.0, 79.5, 21.0],
            "close": [81500.0, None, 22.0],
            "adjusted_close": [81500.0, 81.5, 22.0],
            "volume": [1200000, 1200000, 500000],
        }
    )


def test_lam_sach_binh_thuong() -> None:
    """Kiem tra chuan hoa ma, quy doi don vi, khu trung va giu nguyen df goc."""
    df_goc = _tao_df_gia_mau()
    ban_sao_ban_dau = df_goc.copy()

    df_sach = lam_sach(df_goc)

    # Dam bao khong sua doi DataFrame truyen vao
    pd.testing.assert_frame_equal(df_goc, ban_sao_ban_dau)
    # Dong ACB gia am bi loai; 2 dong VCB trung giu lai dong du du lieu hon
    assert len(df_sach) == 1
    assert df_sach.loc[0, "ticker"] == "VCB"
    assert df_sach.loc[0, "close"] == pytest.approx(81.5)


def test_lam_sach_bang_rong() -> None:
    """Ca bien 1: bang gia rong phat ngoai le LoiDuLieuError."""
    df_rong = pd.DataFrame(
        columns=[
            "ticker",
            "trading_date",
            "open",
            "high",
            "low",
            "close",
            "adjusted_close",
            "volume",
        ]
    )

    with pytest.raises(LoiDuLieuError):
        lam_sach(df_rong)


def test_lam_sach_cot_toan_thieu() -> None:
    """Ca bien 3: cot gia dong cua toan NaN phat ngoai le LoiDuLieuError."""
    df_thieu = pd.DataFrame(
        {
            "ticker": ["VCB", "ACB"],
            "trading_date": ["2023-01-03", "2023-01-04"],
            "open": [80.0, 22.0],
            "high": [82.0, 23.0],
            "low": [79.0, 21.0],
            "close": [None, None],
            "adjusted_close": [81.0, 22.5],
            "volume": [1000, 2000],
        }
    )

    with pytest.raises(LoiDuLieuError):
        lam_sach(df_thieu)


def test_lam_sach_bat_bien_goi_hai_lan() -> None:
    """Goi lam_sach(df) hai lan tren cung mot df cho hai ket qua bang nhau."""
    df_goc = _tao_df_gia_mau()
    kq1 = lam_sach(df_goc)
    kq2 = lam_sach(df_goc)

    pd.testing.assert_frame_equal(kq1, kq2)


def test_thong_ke_lam_sach_so_lieu_tinh_tay() -> None:
    """Kiem thu bat bien: doi chieu thong_ke_lam_sach voi so lieu tinh tay."""
    truoc = pd.DataFrame(
        {
            "ticker": [" vcb ", "VCB", "ACB", "ACB"],
            "trading_date": ["2023-01-03", "2023-01-03", "2023-01-04", "2023-01-04"],
            "open": [80.0, 80.0, 22.0, 22.0],
            "high": [82.0, 82.0, 23.0, 23.0],
            "low": [79.0, 79.0, 21.0, 21.0],
            "close": ["81.5", None, "loi_so", "22.5"],
            "adjusted_close": [81.5, 81.5, 22.0, 22.5],
            "volume": [1000, 1000, 2000, 2000],
        }
    )
    # Dap so tinh tay tren bang `truoc`:
    # - gia_tri_thieu = 1 (o close dong 2 la None)
    # - ban_ghi_trung = 1 (dong 4 trung khoa (ACB, 2023-01-04) voi dong 3)
    # - kieu_sai = 1 (chuoi "loi_so" o cot close dong 3)
    # - danh_muc_chuan_hoa = 1 (o " vcb " o cot ticker dong 1)
    sau = lam_sach(truoc)
    tk = thong_ke_lam_sach(truoc, sau)

    assert set(tk.keys()) == {
        "gia_tri_thieu",
        "ban_ghi_trung",
        "kieu_sai",
        "danh_muc_chuan_hoa",
    }
    assert tk["gia_tri_thieu"] == 1
    assert tk["ban_ghi_trung"] == 1
    assert tk["kieu_sai"] == 1
    assert tk["danh_muc_chuan_hoa"] == 1


def test_hop_nhat_ba_buoc() -> None:
    """Kiem tra BoLamSachDuLieu va BoHopNhatDuLieu ghep du 4 bang."""
    cfg = CauHinh.tu_tep()
    ls = BoLamSachDuLieu(cfg)
    hn = BoHopNhatDuLieu(ls, cfg)

    gia = ls.lam_sach_gia(
        pd.DataFrame(
            {
                "ticker": ["VPB"],
                "trading_date": ["2023-01-03"],
                "open": [18000.0],
                "high": [19000.0],
                "low": [17500.0],
                "close": [18500.0],
                "adjusted_close": [18500.0],
                "volume": [1000000],
            }
        )
    )
    dm = ls.lam_sach_danh_muc(
        pd.DataFrame(
            {
                "ticker": ["VPB"],
                "bank_name": ["  VPBank  "],
                "exchange": ["hose"],
                "icb_code": ["8355"],
                "icb_level_2": ["Ngan hang"],
                "listing_date": ["2017-08-17"],
            }
        )
    )
    bctc = ls.lam_sach_bctc(
        pd.DataFrame(
            {
                "ticker": ["VPB"],
                "year": [2023],
                "quarter": ["Q1"],
                "total_assets": [650000.0],
                "total_equity": [105000.0],
                "profit_after_tax": [3200.0],
                "roe": [6.22],
                "roa": [0.74],
            }
        )
    )
    tt = ls.lam_sach_thi_truong(
        pd.DataFrame(
            {
                "index_ticker": ["VNINDEX"],
                "trading_date": ["2023-01-03"],
                "index_close": [1043.9],
                "index_volume": [520000000],
            }
        )
    )

    df_gop = hn.hop_nhat(gia, dm, bctc, tt)
    assert len(df_gop) == 1
    assert df_gop.loc[0, "close"] == pytest.approx(18.5)
    assert df_gop.loc[0, "bank_name"] == "VPBank"
    assert df_gop.loc[0, "roe"] == pytest.approx(0.0622)
    assert df_gop.loc[0, "roa"] == pytest.approx(0.0074)
    assert df_gop.loc[0, "index_close"] == pytest.approx(1043.9)
