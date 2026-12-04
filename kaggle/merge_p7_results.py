"""Nhập kết quả P7 từ Kaggle (ket_qua_p7_deberta.zip) vào dự án.

    python merge_p7_results.py <đường dẫn zip>            # kiểm tra + nhập
    python merge_p7_results.py <đường dẫn zip> --dry-run  # chỉ kiểm tra, không ghi gì

- Từ chối kết quả SMOKE.
- Kiểm tra OOF (đủ 2989 ID, nhãn/fold/video khớp, xác suất hợp lệ) bằng validate_oof.
- KHÔNG ghi đè file đã có (deberta_comment_* cũ bị lỗi NaN được giữ nguyên làm bằng chứng).
- Ghi 2 dòng vào outputs/results/all_results.csv (notebook "P7", experiment "deberta_p7_comment").
- Không chạy lại P3: làm bước đó riêng bằng scripts/run_p3_selection.py.
Chạy bằng C:\\Python314\\python.exe hoặc kernel sqe (cả hai đều được phép ghi vào Documents).
"""
import json
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]  # thư mục "Đồ án", tự tìm theo vị trí file
PROJECT = ROOT / "SemEval2027_Task8"
sys.path.insert(0, str(PROJECT / "src"))

import pandas as pd  # noqa: E402

from sqe.data import TASKS, load_en  # noqa: E402
from sqe.metrics import fold_scores, paired_delta  # noqa: E402
from sqe.results import OOF_DIR, load_oof, log_result  # noqa: E402
from sqe.train import RUNS_DIR  # noqa: E402
from sqe.validation import validate_oof  # noqa: E402


def main(zip_path, dry_run=False):
    tmp = Path(tempfile.mkdtemp())
    try:
        with zipfile.ZipFile(zip_path) as z:
            assert z.testzip() is None, "ZIP hỏng"
            z.extractall(tmp)
        env = json.loads((tmp / "p7_kaggle_env.json").read_text(encoding="utf-8"))
        name = env["name"]
        if env["smoke"] or name.endswith("_SMOKE"):
            raise SystemExit(f"Đây là kết quả SMOKE ({name}) – không nhập. Chạy lại với SMOKE = False.")
        print(f"Thí nghiệm {name} | GPU {env['gpu']} | kiểu số {env['amp']} | transformers {env['transformers']} "
              f"| thời gian {env['minutes']} phút")
        df = load_en()
        oofs = {}
        for t in "AB":
            col, labels = TASKS[t]
            frame = pd.read_csv(tmp / "oof" / f"{name}_{t}.csv", dtype={"y_true": str, "y_pred": str})
            oofs[t] = validate_oof(frame, labels, df, col)
            meta = json.loads((tmp / "runs" / f"{name}_{t}.json").read_text(encoding="utf-8"))
            assert meta["cfg"].get("normalize") == "nfkc" and meta["cfg"]["model"] == "microsoft/deberta-v3-base"
            for f in [OOF_DIR / f"{name}_{t}.csv", RUNS_DIR / f"{name}_{t}.json"]:
                if f.exists():
                    raise SystemExit(f"Đã có {f} – không ghi đè. Xoá/đổi tên thủ công nếu chắc chắn muốn nhập lại.")
        print("OOF hợp lệ (2 subtask).")
        for t in "AB":
            labels = TASKS[t][1]
            sc = fold_scores(oofs[t], labels)
            msg = [f"{t}: {sc.macro_f1.mean():.4f} ± {sc.macro_f1.std(ddof=0):.4f}"]
            for ref in ["roberta_comment", "twhate_comment"]:
                d = paired_delta(sc, fold_scores(load_oof(ref, t), labels))
                msg.append(f"vs {ref} {d['delta_mean']:+.4f} ({d['wins']}/5)")
            print(" | ".join(msg))
        if dry_run:
            print("--dry-run: không ghi gì.")
            return
        for t in "AB":
            shutil.copy2(tmp / "oof" / f"{name}_{t}.csv", OOF_DIR / f"{name}_{t}.csv")
            shutil.copy2(tmp / "runs" / f"{name}_{t}.json", RUNS_DIR / f"{name}_{t}.json")
            log_result("P7", "microsoft/deberta-v3-base", "comment", t, fold_scores(oofs[t], TASKS[t][1]),
                       note=f"P7 Kaggle {env['gpu']}, {env['amp']}, nạp fp32 + NFKC, len128 ep4",
                       experiment=name, evaluation_scope="cv5_video", source_oof=f"{name}_{t}.csv")
        print("Đã nhập vào outputs/oof, outputs/runs và all_results.csv.")
        print("Bước tiếp: chạy lại P3 (CPU): python scripts/run_p3_selection.py  — rồi so recipe mới với recipe cũ.")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    main(sys.argv[1], dry_run="--dry-run" in sys.argv)
