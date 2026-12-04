"""Nhập kết quả diễn tập P8.2 từ Kaggle (ket_qua_p82_rehearsal.zip) và so với điểm OOF cùng fold 0.

    C:\\Python314\\python.exe import_p82_rehearsal.py <zip> [--dry-run]

- Từ chối gói SMOKE. Kiểm tra file nộp A/B (599 ID của fold 0, nhãn hợp lệ) và tự chấm lại bằng nhãn thật.
- Lưu vào SemEval2027_Task8/outputs/p82_rehearsal/ (không ghi đè), ghi 2 dòng vào all_results.csv
  (notebook "P8.2", evaluation_scope "heldout_fold0_rehearsal").
"""
import json
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]  # thư mục "Đồ án", tự tìm theo vị trí file
PROJECT = ROOT / "SemEval2027_Task8"
sys.path.insert(0, str(PROJECT / "src"))
from sqe.data import TASKS, load_en  # noqa: E402
from sqe.metrics import fold_scores  # noqa: E402
from sqe.results import log_result  # noqa: E402
from sqe.submission import read_submission  # noqa: E402


def main(zip_path, dry_run=False):
    tmp = Path(tempfile.mkdtemp())
    try:
        with zipfile.ZipFile(zip_path) as z:
            assert z.testzip() is None
            z.extractall(tmp)
        env = json.loads((tmp / "kaggle_env.json").read_text(encoding="utf-8"))
        report = json.loads((tmp / "report.json").read_text(encoding="utf-8"))
        if env["smoke"] or report["mode"].endswith("SMOKE"):
            raise SystemExit("Đây là gói SMOKE – không nhập. Chạy lại với SMOKE = False.")
        df = load_en()
        fold0 = df[df.fold == 0].reset_index(drop=True)
        print(f"{report['mode']} | {env['gpu']} | {report['minutes_total']} phút | recipe {report['recipe_strategy']}")
        rows = {}
        for t in "AB":
            col, labels = TASKS[t]
            sub = read_submission(tmp / f"{t}.tsv", t)
            assert list(sub.StereoQueerEval_id) == list(fold0.StereoQueerEval_id) and set(sub.label) <= set(labels)
            frame = fold0[["StereoQueerEval_id", "video_id", "fold"]].assign(y_true=fold0[col].values, y_pred=sub.label.values)
            sc = fold_scores(frame, labels)
            ref = pd.read_csv(PROJECT / "outputs" / "selection" / f"selected_{t}.csv", dtype={"y_true": str, "y_pred": str})
            ref_sc = fold_scores(ref[ref.fold == 0], labels)
            rows[t] = sc
            print(f"{t}: diễn tập fold 0 = {sc.macro_f1.iloc[0]:.4f} | OOF recipe cùng fold 0 = {ref_sc.macro_f1.iloc[0]:.4f} "
                  f"| F1 lớp: { {c: round(float(sc[c].iloc[0]), 4) for c in sc.columns if c.startswith('f1_')} }")
        print("Điểm OOF mới trong phần train (4 fold):", report["system_fresh_oof"])
        if "pseudo_test_variants" in report:
            print("Biến thể trên fold 0 (tham khảo):", report["pseudo_test_variants"])
        dest = PROJECT / "outputs" / ("p82_rehearsal_v2" if report.get("apply_mode") == "per_fold" else "p82_rehearsal")
        if dry_run:
            print("--dry-run: không ghi gì.")
            return
        if dest.exists():
            raise SystemExit(f"Đã có {dest} – không ghi đè.")
        shutil.copytree(tmp, dest)
        for t in "AB":
            log_result("P8.2", f"final: {report['recipe_strategy'][t]}", "pseudo_test_fold0", t, rows[t],
                       note=f"Diễn tập toàn quy trình: train fold 1–4 (CV 4 fold), test fold 0; {env['gpu']}; "
                            "fold 0 từng dùng khi chọn recipe → hơi lạc quan",
                       experiment="rehearsal_pseudo_fold0" + ("_v2" if report.get("apply_mode") == "per_fold" else ""),
                       evaluation_scope="heldout_fold0_rehearsal", source_oof=str(dest.relative_to(PROJECT)))
        print("Đã lưu vào", dest, "và ghi 2 dòng vào all_results.csv")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    main(sys.argv[1], dry_run="--dry-run" in sys.argv)
