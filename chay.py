import argparse
import logging
import sys
from pathlib import Path

import pandas as pd

from src.co_phieu_ngan_hang.cau_hinh import CauHinh
from src.co_phieu_ngan_hang.lam_sach import BoHopNhatDuLieu, BoLamSachDuLieu
from src.co_phieu_ngan_hang.lop_co_so import LoiDuAnError
from src.co_phieu_ngan_hang.nap import tao_bo_nap_tat_ca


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
    raw = {k: v.nap() for k, v in tao_bo_nap_tat_ca(cfg).items()}

    ls = BoLamSachDuLieu(cfg)
    gia = ls.lam_sach_gia(raw["gia_co_phieu"])
    dm = ls.lam_sach_danh_muc(raw["danh_muc_ngan_hang"])
    bctc = ls.lam_sach_bctc(raw["bao_cao_tai_chinh"])
    tt = ls.lam_sach_thi_truong(raw["chi_so_thi_truong"])

    hn = BoHopNhatDuLieu(ls, cfg)
    df_gop = hn.hop_nhat(gia, dm, bctc, tt)

    thu_muc_ra = Path(cfg.duong_dan.get("processed", "data/processed"))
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
    print("[xong] lam-sach")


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
        thu_muc_kq = Path(cfg.duong_dan.get("ket_qua", "ket_qua"))
        logger = thiet_lap_nhat_ky(thu_muc_kq / "nhat_ky.log")

        if args.giai_doan == "lam-sach":
            chay_lam_sach(cfg, logger)
        else:
            print(f"[thong-bao] Giai doan '{args.giai_doan}' se duoc bo sung o buoc tiep theo.")
    except LoiDuAnError as err:
        print(f"[loi] {err}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()