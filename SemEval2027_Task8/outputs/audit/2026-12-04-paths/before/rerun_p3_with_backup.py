"""Chạy lại P3 (CPU) sau khi nhập ứng viên mới, có sao lưu trước và so sánh recipe cũ/mới.

    C:\\Python314\\python.exe rerun_p3_with_backup.py

1. Sao lưu recipe.json, outputs/selection/, các bảng P3 và all_results.csv vào
   outputs/audit/<ngày>-p3-rerun/before/.
2. Chạy scripts/run_p3_selection.py (không train, chỉ dùng OOF).
3. In bảng so sánh recipe cũ và mới cho A, B.
Muốn quay lại recipe cũ: chép ngược các file trong thư mục before/ về chỗ cũ.
Lưu ý: checkpoint P4 (kaggle/results/sqe_p4_final.zip) gắn với recipe CŨ. Nếu recipe đổi
thành phần thì cần train lại thành phần mới (hoặc để P6.2 lo khi có test).
"""
import json
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

PROJECT = Path(r"C:\Users\Public\Documents\NĂM 3\NLP\Đồ án\SemEval2027_Task8")
FILES = ["outputs/submissions/recipe.json", "outputs/results/p3_strategies.csv", "outputs/results/p3_folds.csv",
         "outputs/results/p3_candidates.csv", "outputs/results/summary_table.csv",
         "outputs/results/validated_results.csv", "outputs/results/all_results.csv"]

backup = PROJECT / "outputs" / "audit" / f"{date.today().isoformat()}-p3-rerun" / "before"
if backup.exists():
    raise SystemExit(f"Đã có bản sao lưu {backup} – đổi tên/xoá thủ công nếu muốn chạy lại.")
backup.mkdir(parents=True)
for rel in FILES:
    dst = backup / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(PROJECT / rel, dst)
shutil.copytree(PROJECT / "outputs" / "selection", backup / "outputs" / "selection")
print("Đã sao lưu vào", backup)

old = json.loads((backup / "outputs/submissions/recipe.json").read_text(encoding="utf-8"))
subprocess.run([sys.executable, str(PROJECT / "scripts" / "run_p3_selection.py")], check=True, cwd=PROJECT)
new = json.loads((PROJECT / "outputs/submissions/recipe.json").read_text(encoding="utf-8"))

for t in "AB":
    o, n = old[t], new[t]
    print(f"\n=== Subtask {t} ===")
    print(f"  CŨ : {o['strategy']:<22} {o['development_macro_f1']:.4f}  {o['components']}")
    print(f"  MỚI: {n['strategy']:<22} {n['development_macro_f1']:.4f}  {n['components']}")
    print(f"  Δ  : {n['development_macro_f1'] - o['development_macro_f1']:+.4f}"
          + ("  (thành phần ĐỔI → checkpoint P4 không còn khớp)" if o["components"] != n["components"] else "  (thành phần giữ nguyên)"))
