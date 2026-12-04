"""P5 – Đồng bộ các bảng ghi chép bị cũ với recipe đã đóng băng. Chỉ CPU, không train, không đổi recipe/OOF.

    C:\\Python314\\python.exe scripts/p5_sync_tables.py [--apply]

Mặc định chỉ in thay đổi. --apply: sao lưu vào outputs/audit/<ngày>-p5/before/ rồi
1. validated_results.csv = load_results() (mọi dòng completed_valid của master, gồm các dòng diễn tập P8.2);
2. summary_table.csv sinh lại bằng đúng logic nhóm của scripts/run_p3_selection.py, thêm nhóm DeBERTa P7 và diễn tập;
3. p8_verdict.csv: giữ cột cũ, thêm cột "quyết định cuối" theo điều kiện chặt ngày 26/10 (≥ 0,005 và 5/5 fold).
"""
import json
import shutil
import sys
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from sqe.results import load_results  # noqa: E402
from sqe.selection import SCOPE  # noqa: E402

FILES = ["outputs/results/validated_results.csv", "outputs/results/summary_table.csv",
         "outputs/p8_stacking/p8_verdict.csv"]


def summary_rows(res):
    rows = []
    for task in "AB":
        r = res[res.subtask.eq(task)]
        groups = [(r.model.eq("majority"), "majority"),
                  (r.model.eq("tfidf_lr"), "TF-IDF"),
                  (r.notebook.eq("03") & r.model.eq("roberta-base"), "RoBERTa comment"),
                  (r.notebook.eq("04") & r.model.eq("roberta-base"), "best context tried"),
                  (r.notebook.eq("04") & ~r.model.eq("roberta-base"), "best encoder tried"),
                  (r.notebook.eq("05"), "best 05 variant tried"),
                  (r.notebook.eq("P7"), "DeBERTa-v3 (P7)"),
                  (r.notebook.eq("06"), "Qwen fold 0 only"),
                  (r.notebook.eq("08") & r.evaluation_scope.eq(SCOPE), "selected recipe (frozen 2026-12-04)"),
                  (r.notebook.eq("P8.2") & r.experiment.eq("rehearsal_pseudo_fold0_v2"),
                   "rehearsal v2 (fold 0 held-out)")]
        for mask, stage in groups:
            if not mask.any():
                continue
            best = r[mask].sort_values("macro_f1", ascending=False, kind="stable").iloc[0]
            row = best.to_dict()
            row["stage"] = stage
            rows.append(row)
    return pd.DataFrame(rows)


def verdict(v):
    v = v.copy()
    strict = []
    for _, r in v.iterrows():
        wins = int(str(r["thắng"]).split("/")[0])
        ok = float(r["Δ"]) >= 0.005 and wins == 5
        strict.append("✅ nhận (đã triển khai P8.2a)" if ok else "❌ không nhận (điều kiện chặt 26/10: ≥ 0,005 và 5/5)")
    v["quyết định cuối"] = strict
    return v


def main(apply):
    recipe = json.loads((ROOT / "outputs/submissions/recipe.json").read_text(encoding="utf-8"))
    if "freeze" not in recipe:
        raise SystemExit("Recipe chưa đóng băng – chạy p82_decide_freeze.py trước.")
    res = load_results()
    old_v = pd.read_csv(ROOT / FILES[0])
    summ = summary_rows(res)
    sel = summ[summ.stage.str.startswith("selected")][["subtask", "model", "macro_f1"]]
    for t in "AB":
        m = sel[sel.subtask.eq(t)].model.iloc[0]
        if not m.endswith(recipe[t]["strategy"]):
            raise SystemExit(f"summary {t} = {m!r} không khớp recipe {recipe[t]['strategy']!r} – dừng.")
    ver = verdict(pd.read_csv(ROOT / FILES[2]))
    print(f"validated_results: {len(old_v)} → {len(res)} dòng")
    print("summary_table (dòng recipe):\n" + sel.to_string(index=False))
    print(ver.to_string(index=False))
    if not apply:
        print("Xem trước: không ghi gì. Thêm --apply.")
        return
    backup = ROOT / "outputs" / "audit" / f"{date.today().isoformat()}-p5" / "before"
    if (backup / FILES[0]).exists():
        raise SystemExit(f"Đã có bản sao lưu trong {backup} – kiểm tra trước khi chạy lại.")
    for rel in FILES:
        (backup / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / rel, backup / rel)
    res.to_csv(ROOT / FILES[0], index=False)
    summ.to_csv(ROOT / FILES[1], index=False, encoding="utf-8-sig")
    ver.to_csv(ROOT / FILES[2], index=False, encoding="utf-8-sig")
    print("Đã ghi; bản cũ ở", backup)


if __name__ == "__main__":
    main("--apply" in sys.argv)
