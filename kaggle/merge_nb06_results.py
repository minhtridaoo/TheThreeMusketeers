"""Import only validated notebook-06 outputs; never replace other notebooks/results."""
import argparse
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
PROJECT = BASE / "SemEval2027_Task8"
sys.path.insert(0, str(PROJECT / "src"))
from sqe.data import TASKS, load_en
from sqe.llm_eval import merge_results, score_frame


def import_results(source, destination=PROJECT):
    source, destination = Path(source).resolve(), Path(destination).resolve()
    if (source / "SemEval2027_Task8").is_dir():
        source = source / "SemEval2027_Task8"
    if source == destination:
        raise ValueError("Chọn thư mục tải về đã giải nén, không chọn thư mục dự án hiện tại.")
    status = json.loads((source / "outputs/llm_cache/execution_status.json").read_text(encoding="utf-8"))
    if status.get("status") != "complete" or status.get("mode") != "full":
        raise ValueError(f"Chưa phải kết quả full hoàn thành: {status}")
    table = pd.read_csv(source / "outputs/results/llm_results_fold0.csv", dtype={"notebook": str})
    expected = {("zero_shot", "A"), ("zero_shot", "B"), ("few_shot", "A"), ("few_shot", "B")}
    assert len(table) == 4 and set(zip(table.experiment, table.subtask)) == expected
    assert table.n_eval.eq(599).all() and table.evaluation_scope.eq("fold0").all()
    assert table.notebook.str.zfill(2).eq("06").all()
    truth = load_en().query("fold == 0").set_index("StereoQueerEval_id")
    selected_predictions = []
    for row in table.to_dict("records"):
        filename = f"qwen7b_{row['experiment']}_{row['subtask']}_{row['run_fingerprint'][:16]}.csv"
        path = source / "outputs/llm_predictions" / filename
        pred = pd.read_csv(path)
        column, labels = TASKS[row["subtask"]]
        assert len(pred) == 599 and pred.StereoQueerEval_id.is_unique
        assert set(pred.StereoQueerEval_id) == set(truth.index)
        assert pred.fold.eq(0).all() and set(pred.y_pred) <= set(labels)
        assert pred.run_fingerprint.eq(row["run_fingerprint"]).all()
        assert np.array_equal(pred.y_true, truth.loc[pred.StereoQueerEval_id, column])
        scores = score_frame(pred, row["subtask"])
        assert all(np.isclose(value, row[key]) for key, value in scores.items())
        selected_predictions.append(path)
    files = selected_predictions + [p for p in (source / "outputs/llm_cache").rglob("*") if p.is_file()]
    files += [p for p in (source / "outputs/results").glob("llm_*") if p.is_file()]
    notebook = source / "notebooks/06_llm_zero_few_shot.ipynb"
    nb = json.loads(notebook.read_text(encoding="utf-8"))
    assert not any(o.get("output_type") == "error" for c in nb["cells"] for o in c.get("outputs", []))
    assert all(c.get("execution_count") is not None for c in nb["cells"] if c["cell_type"] == "code")
    files.append(notebook)
    backup = BASE / "kaggle/nb06_backups" / datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    for path in files:
        relative = path.relative_to(source)
        target = destination / relative
        if target.exists() and target.read_bytes() != path.read_bytes():
            saved = backup / relative
            saved.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(target, saved)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
    master = destination / "outputs/results/all_results.csv"
    if master.exists():
        backup.mkdir(parents=True, exist_ok=True)
        shutil.copy2(master, backup / "all_results_before_merge.csv")
    merged = merge_results(destination / "outputs")
    print(f"Đã kiểm tra và nhập 4 cấu hình × 599 mẫu. Bảng chung: {len(merged)} dòng.")
    print("Giữ nguyên các notebook khác và kết quả train; không cần chạy lại notebook 08.")
    if backup.exists():
        print("Bản sao trước khi nhập:", backup)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, help="Thư mục ZIP notebook 06 đã giải nén")
    args = parser.parse_args()
    import_results(args.source)
