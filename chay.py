import argparse
import logging
import sys
import time
import pandas as pd

from pathlib import Path

from src.co_phieu_ngan_hang.bieu_do import BoVeBieuDo
from src.co_phieu_ngan_hang.cau_hinh import CauHinh
from src.co_phieu_ngan_hang.lam_sach import BoHopNhatDuLieu, BoLamSachDuLieu
from src.co_phieu_ngan_hang.lop_co_so import LoiDuAnError, LoiDuLieuError
from src.co_phieu_ngan_hang.nap import nap_du_lieu
from src.co_phieu_ngan_hang.phan_tich import BoPhanTichNganHang, BoTinhChiSoTaiChinh, BoXuatKetQua


CAC_NGUON = ("gia_co_phieu", "danh_muc_ngan_hang", "bao_cao_tai_chinh", "chi_so_thi_truong")

def thiet_lap_nhat_ky(duong_dan_log: Path) -> logging.Logger:
    """Cau hinh ghi nhat ky vao tep ket_qua/nhat_ky.log."""
    duong_dan_log.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("co_phieu_ngan_hang")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    handler = logging.FileHandler(duong_dan_log, mode="a", encoding="utf-8")
    handler.setFormatter(
        logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    )
    logger.addHandler(handler)
    return logger


def chay_lam_sach(cfg: CauHinh, logger: logging.Logger) -> None:
    """Nap, lam sach, hop nhat va xuat 6 tep CSV vao data/processed/."""
    logger.info("Bat dau giai doan lam-sach")
    raw = {k: nap_du_lieu(cfg.duong_dan[k]) for k in CAC_NGUON}

    ls = BoLamSachDuLieu(cfg)
    gia = ls.lam_sach_gia(raw["gia_co_phieu"])
    dm = ls.lam_sach_danh_muc(raw["danh_muc_ngan_hang"])
    bctc = ls.lam_sach_bctc(raw["bao_cao_tai_chinh"])
    tt = ls.lam_sach_thi_truong(raw["chi_so_thi_truong"])

    hn = BoHopNhatDuLieu(ls, cfg)
    df_gop = hn.hop_nhat(gia, dm, bctc, tt)

    thu_muc_ra = Path(cfg.duong_dan.get("thu_muc_processed", "data/processed"))
    thu_muc_ra.mkdir(parents=True, exist_ok=True)

    # 1-4. Xuat 4 tep sach rieng le
    gia.to_csv(thu_muc_ra / "gia_co_phieu_ngan_hang_sach.csv", index=False, encoding="utf-8-sig")
    dm.to_csv(thu_muc_ra / "danh_muc_ngan_hang_icb_sach.csv", index=False, encoding="utf-8-sig")
    bctc.to_csv(thu_muc_ra / "bao_cao_tai_chinh_sach.csv", index=False, encoding="utf-8-sig")
    tt.to_csv(thu_muc_ra / "chi_so_thi_truong_sach.csv", index=False, encoding="utf-8-sig")

    # 5. Xuat 1 tep hop nhat tong hop
    df_gop.to_csv(thu_muc_ra / "du_lieu_tong_hop_2020_2024.csv", index=False, encoding="utf-8-sig")

    # 6. Xuat 1 tep bao cao thong ke lam sach & dong loi
    bang_map = [
        ("gia_co_phieu", raw["gia_co_phieu"], gia),
        ("danh_muc_ngan_hang", raw["danh_muc_ngan_hang"], dm),
        ("bao_cao_tai_chinh", raw["bao_cao_tai_chinh"], bctc),
        ("chi_so_thi_truong", raw["chi_so_thi_truong"], tt),
    ]
    dong_bao_cao = []
    for ten_bang, truoc, sau in bang_map:
        tk = ls.thong_ke(truoc, sau)
        dong_bao_cao.append(
            {
                "bang": ten_bang,
                "so_dong_vao": len(truoc),
                "so_dong_ra": len(sau),
                "so_dong_bi_loai": len(truoc) - len(sau),
                **tk,
            }
        )

    # Bo sung chi tiet tung nhom dong loi tu ls.dong_loi
    for ten_loi, df_loi in ls.dong_loi.items():
        dong_bao_cao.append(
            {
                "bang": f"chi_tiet_loi:{ten_loi}",
                "so_dong_vao": 0,
                "so_dong_ra": 0,
                "so_dong_bi_loai": len(df_loi),
                "gia_tri_thieu": 0,
                "ban_ghi_trung": 0,
                "kieu_sai": 0,
                "danh_muc_chuan_hoa": 0,
            }
        )

    pd.DataFrame(dong_bao_cao).to_csv(
        thu_muc_ra / "bao_cao_thong_ke_lam_sach.csv",
        index=False,
        encoding="utf-8-sig",
    )

    logger.info(
        "Hoan tat lam-sach | Tong hop: %s | Khong khop khoa: %s",
        df_gop.shape,
        hn.thong_ke_khop,
    )
    print("[successful] lam-sach")

def chay_nap(cfg: CauHinh, logger: logging.Logger) -> None:
    """Doc 4 tep tho trong data/raw/, kiem tra cot va luu tam vao data/interim/."""
    logger.info("Bat dau giai doan nap")
    thu_muc_interim = Path(cfg.duong_dan.get("thu_muc_interim", "data/interim"))
    thu_muc_interim.mkdir(parents=True, exist_ok=True)

    for ten_nguon in CAC_NGUON:
        df = nap_du_lieu(cfg.duong_dan[ten_nguon])
        logger.info("Da nap %s: %d dong, %d cot", ten_nguon, len(df), len(df.columns))
        df.to_csv(
            thu_muc_interim / f"{ten_nguon}_tho.csv",
            index=False,
            encoding="utf-8-sig",
        )

    print("[successful] nap")

def chay_phan_tich(cfg: CauHinh, logger: logging.Logger) -> None:
    """Tinh chi so, phan tich 4 nhanh va xuat bang CSV + tom_tat.json."""
    bat_dau = time.perf_counter()
    logger.info("Bat dau giai doan phan-tich")

    thu_muc_proc = Path(cfg.duong_dan.get("thu_muc_processed", "data/processed"))
    tep_tong_hop = thu_muc_proc / "du_lieu_tong_hop_2020_2024.csv"
    if not tep_tong_hop.exists():
        raise LoiDuLieuError(
            f"Khong tim thay {tep_tong_hop}. Hay chay '--giai-doan lam-sach' truoc."
        )

    df_gop = pd.read_csv(tep_tong_hop, low_memory=False)
    bo_tinh = BoTinhChiSoTaiChinh(cfg)
    bo_phan_tich = BoPhanTichNganHang(bo_tinh, cfg)
    ket_qua = bo_phan_tich.tra_loi_cau_hoi(df_gop)

    bo_xuat = BoXuatKetQua(cfg)
    ds_bang = bo_xuat.xuat_bang_csv(ket_qua)

    # Doc them thong ke tu bao_cao_thong_ke_lam_sach.csv (neu co) de dien tom_tat.json
    so_dong_tho = 0
    so_dong_sach = len(df_gop)
    thong_ke_ls = {
        "gia_tri_thieu": 0,
        "ban_ghi_trung": 0,
        "kieu_sai": 0,
        "danh_muc_chuan_hoa": 0,
    }
    tep_tk = thu_muc_proc / "bao_cao_thong_ke_lam_sach.csv"
    if tep_tk.exists():
        df_tk = pd.read_csv(tep_tk)
        bang_goc = df_tk[~df_tk["bang"].str.startswith("chi_tiet_loi:", na=False)]
        so_dong_tho = int(bang_goc["so_dong_vao"].sum())
        for khoa in thong_ke_ls:
            if khoa in bang_goc.columns:
                thong_ke_ls[khoa] = int(bang_goc[khoa].sum())

    thoi_gian = time.perf_counter() - bat_dau
    tep_json = bo_xuat.xuat_tom_tat_json(
        ket_qua=ket_qua,
        ds_bang=ds_bang,
        so_dong_tho=so_dong_tho,
        so_dong_sach=so_dong_sach,
        thong_ke_ls=thong_ke_ls,
        thoi_gian_giay=thoi_gian,
    )

    logger.info(
        "Hoan tat phan-tich | Xuat %d bang CSV va %s | Tom tat: %s",
        len(ds_bang),
        tep_json,
        ket_qua["tom_tat_so"],
    )
    print("[xong] phan-tich")


def chay_bieu_do(cfg: CauHinh, logger: logging.Logger) -> None:
    """Doc du lieu da lam sach, ve bieu do va ghi tom_tat.json."""
    bat_dau = time.perf_counter()
    logger.info("Bat dau giai doan bieu-do")
    thu_muc_proc = Path(cfg.duong_dan.get("thu_muc_processed", "data/processed"))
    tep_tong_hop = thu_muc_proc / "du_lieu_tong_hop_2020_2024.csv"
    if not tep_tong_hop.exists():
        raise LoiDuLieuError(
            f"Khong tim thay {tep_tong_hop}. Hay chay '--giai-doan lam-sach' truoc."
        )

    df_gop = pd.read_csv(tep_tong_hop, low_memory=False)
    bo_tinh = BoTinhChiSoTaiChinh(cfg)
    bo_phan_tich = BoPhanTichNganHang(bo_tinh, cfg)
    ket_qua = bo_phan_tich.tra_loi_cau_hoi(df_gop)

    thu_muc_hinh = Path(cfg.duong_dan.get("thu_muc_hinh", "ket_qua/hinh"))
    ds_hinh = BoVeBieuDo(cfg).xuat_hinh(ket_qua, thu_muc_hinh)

    bo_xuat = BoXuatKetQua(cfg)
    ds_bang = bo_xuat.xuat_bang_csv(ket_qua)
    thong_ke_ls = {
        "gia_tri_thieu": 0,
        "ban_ghi_trung": 0,
        "kieu_sai": 0,
        "danh_muc_chuan_hoa": 0,
    }
    so_dong_tho = 0
    tep_tk = thu_muc_proc / "bao_cao_thong_ke_lam_sach.csv"
    if tep_tk.exists():
        df_tk = pd.read_csv(tep_tk)
        bang_goc = df_tk[
            ~df_tk["bang"].str.startswith("chi_tiet_loi:", na=False)
        ]
        so_dong_tho = int(bang_goc["so_dong_vao"].sum())
        for khoa in thong_ke_ls:
            if khoa in bang_goc.columns:
                thong_ke_ls[khoa] = int(bang_goc[khoa].sum())

    tep_tom_tat = bo_xuat.xuat_tom_tat_json(
        ket_qua=ket_qua,
        ds_bang=ds_bang,
        ds_hinh=ds_hinh,
        so_dong_tho=so_dong_tho,
        so_dong_sach=len(df_gop),
        thong_ke_ls=thong_ke_ls,
        thoi_gian_giay=time.perf_counter() - bat_dau,
    )

    logger.info(
        "Hoan tat bieu-do | Dau vao: %d dong | Xuat: %d hinh vao %s",
        len(df_gop), len(ds_hinh), thu_muc_hinh,
    )
    logger.info("Da ghi tep tom tat: %s", tep_tom_tat)
    print("[xong] bieu-do")


def main() -> None:
    """Phan tich tham so dong lenh va dieu phoi cac giai doan."""
    parser = argparse.ArgumentParser(description="Chay pipeline phan tich co phieu ngan hang.")
    parser.add_argument(
        "--giai-doan",
        required=True,
        choices=["nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca"],
        help="Giai doan can chay.",
    )
    parser.add_argument(
        "--cau-hinh",
        default="cau_hinh.yaml",
        help="Duong dan toi tep cau hinh YAML.",
    )
    args = parser.parse_args()

    try:
        cfg = CauHinh.tu_tep(args.cau_hinh)
        thu_muc_kq = Path(cfg.duong_dan.get("thu_muc_ket_qua", "ket_qua"))
        logger = thiet_lap_nhat_ky(thu_muc_kq / "nhat_ky.log")

        if args.giai_doan == "lam-sach":
            chay_lam_sach(cfg, logger)
        elif args.giai_doan == "nap":
            chay_nap(cfg, logger)
        elif args.giai_doan == "phan-tich":
            chay_phan_tich(cfg, logger)
        elif args.giai_doan == "bieu-do":
            chay_bieu_do(cfg, logger)
        else:
            chay_nap(cfg, logger)
            chay_lam_sach(cfg, logger)
            chay_phan_tich(cfg, logger)
            chay_bieu_do(cfg, logger)
            print("[xong] tat-ca")
    except (LoiDuAnError, OSError, pd.errors.ParserError, pd.errors.EmptyDataError) as err:
        print(f"[loi] {err}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
