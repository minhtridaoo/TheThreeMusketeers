"""Build the two notebook entry points and a minimal private Kaggle input bundle."""
import hashlib
import json
import textwrap
import zipfile
from pathlib import Path

import nbformat as nbf

BASE = Path(__file__).resolve().parents[2]
PROJECT = BASE / "SemEval2027_Task8"
KAGGLE = BASE / "kaggle"


def code(text):
    return nbf.v4.new_code_cell(textwrap.dedent(text).strip())


def markdown(text):
    return nbf.v4.new_markdown_cell(textwrap.dedent(text).strip())


cells = [
markdown('''
# Notebook 06 — Qwen2.5-7B: zero-shot / few-shot trên English fold 0

**Không fine-tune.** Chấm A và B trên đúng 599 mẫu fold 0. Few-shot dùng 2 ví dụ/lớp,
chọn cố định từ fold 1–4. Model: Ollama `qwen2.5:7b-instruct-q4_K_M`, temperature 0,
seed 42, JSON schema. Đây là bản 4-bit với prompt của dự án, không phải tái lập chính xác
baseline BTC. Tính lặp lại không bảo đảm tuyệt đối giữa GPU/phiên bản khác nhau.

Chạy trên Kaggle bằng `kaggle_runner_06.ipynb`: runner cài server và tải model trước.
Trên máy nhà: cần server Ollama sẵn sàng và đã tải đúng tag model.

`smoke`: đo 20 mẫu/cấu hình, không ghi điểm chính thức. `full`: kiểm tra lại smoke từ cache,
sau đó chạy đủ 4 × 599 = 2.396 dự đoán. Cache có fingerprint model/prompt/dữ liệu.
Lỗi API/JSON được ghi và retry, sau 3 lần vẫn lỗi thì dừng; không đổi lỗi thành nhãn `no`.
'''),
code('''
import os
import sys
from pathlib import Path

ROOT = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p / "src/sqe").exists())
sys.path.insert(0, str(ROOT / "src"))
import numpy as np
import pandas as pd
from IPython.display import display
from sqe.data import load_en, TASKS
from sqe.llm_eval import (MODEL, OPTIONS, OllamaClient, EvaluationRun, prepare_data,
                          atomic_json, export_results, compare_baselines, merge_results)

MODE = os.environ.get("SQE06_MODE", "smoke")  # runner truyền smoke hoặc full
NUM_CTX = int(os.environ.get("SQE06_NUM_CTX", "4096"))
SMOKE_N = 20
assert MODE in {"smoke", "full"}
df = load_en()
evaluation, shots = prepare_data(df)
print(f"MODE={MODE}; fold 0={len(evaluation)} mẫu; few-shot A={len(shots['A'])}, B={len(shots['B'])}")
'''),
markdown('''
## 1. Model, GPU và độ dài prompt

Đo độ dài bằng tokenizer Qwen trước mọi lượt. Nếu prompt vượt context, dừng và tăng
`NUM_CTX` một cách tường minh; không tự cắt mất comment. GPU phải được Ollama nhận diện.
'''),
code('''
import importlib.metadata
from transformers import AutoTokenizer

client = OllamaClient(options={**OPTIONS, "num_ctx": NUM_CTX})
identity = client.identity()
gpu = client.warmup_and_check_gpu()
print("Model:", identity)
print("GPU allocation:", gpu)
tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-7B-Instruct")
runs = [EvaluationRun(evaluation, task, mode, shots, client, identity)
        for mode in ["zero_shot", "few_shot"] for task in ["A", "B"]]
lengths = [{"experiment": r.mode, "subtask": r.task,
            "max_prompt_tokens": r.check_context(tokenizer)} for r in runs]
display(pd.DataFrame(lengths))
atomic_json(ROOT / "outputs/llm_cache/environment.json", {
    "model": identity, "gpu_allocation": gpu, "num_ctx": NUM_CTX,
    "python": sys.version,
    "packages": {name: importlib.metadata.version(name)
                 for name in ["transformers", "pandas", "numpy", "scikit-learn", "requests"]},
    "tokenizer": tokenizer.name_or_path,
    "tokenizer_commit": tokenizer.init_kwargs.get("_commit_hash"),
    "run_fingerprints": [r.fingerprint for r in runs]})
'''),
markdown('''
## 2. Chạy thử 20 mẫu cho mỗi cấu hình và ước tính thời gian

Chỉ kiểm tra định dạng, bộ nhớ và tốc độ; không chọn prompt theo điểm của 20 mẫu này.
Các dự đoán hợp lệ được dùng lại ở bước full nếu fingerprint khớp.
Ước tính thời gian từ mẫu nhỏ, chưa gồm tải model và có thể lệch theo độ dài văn bản.
'''),
code('''
smoke_ids = evaluation.sample(SMOKE_N, random_state=42).StereoQueerEval_id.tolist()
timings = []
for run in runs:
    frame = run.run(smoke_ids, phase="smoke")
    seconds = frame.seconds.mean()
    timings.append({"experiment": run.mode, "subtask": run.task, "n": len(frame),
                    "seconds_per_request": seconds,
                    "estimated_full_minutes": len(evaluation) * seconds / 60,
                    "cached_total": len(run.records)})
benchmark = pd.DataFrame(timings)
folder = ROOT / "outputs/results"
folder.mkdir(parents=True, exist_ok=True)
benchmark.to_csv(folder / "llm_smoke_benchmark.csv", index=False, encoding="utf-8-sig")
display(benchmark.round(2))
print(f"Ước tính 4 lượt đầy đủ: {benchmark.estimated_full_minutes.sum()/60:.2f} giờ, chưa gồm setup.")
'''),
markdown('''
## 3. Chạy đủ 599 mẫu và xuất bốn dòng kết quả riêng

Lưu nhãn vào `outputs/llm_predictions`, không đặt trong `outputs/oof` vì không có xác suất
từng lớp. `macro_f1_std` để trống: chỉ chấm một fold, không phải độ lệch chuẩn 5 fold.
'''),
code('''
if MODE == "full":
    for run in runs:
        run.run(phase="full")
    llm_table = export_results(runs)
    merge_results()  # chỉ ghép vào bảng trong bản làm việc này
    display(llm_table[["experiment", "subtask", "n_eval", "macro_f1", "failed_attempts"]])
else:
    print("SMOKE hoàn thành. Đổi MODE='full' trong runner rồi chạy để lấy điểm chính thức.")
'''),
markdown('''
## 4. So sánh trên cùng fold 0 và xem confusion matrix

Các baseline dưới đây được định trước, không chọn model dựa trên điểm riêng fold 0.
Qwen dùng title + description + comment, các baseline hiển thị dùng comment: đây là
so sánh cấu hình hệ thống, không phải thí nghiệm chỉ thay kiến trúc. Các model fine-tune
đã được phát triển bằng CV của dự án; fold 0 không phải test độc lập cuối cùng.
'''),
code('''
if MODE == "full":
    comparison = compare_baselines(evaluation, llm_table)
    display(comparison[["system", "subtask", "input", "evaluation_scope", "n_eval", "macro_f1"]])
    import matplotlib.pyplot as plt
    from sklearn.metrics import ConfusionMatrixDisplay
    fig, axes = plt.subplots(2, 2, figsize=(12, 9))
    for ax, run in zip(axes.flat, runs):
        frame = run.frame()
        ConfusionMatrixDisplay.from_predictions(frame.y_true, frame.y_pred, labels=run.labels,
            normalize="true", values_format=".2f", ax=ax, cmap="Blues", colorbar=False)
        ax.set_title(f"{run.mode} / {run.task} — fold 0")
        ax.tick_params(axis="x", rotation=20)
    plt.tight_layout()
    plt.savefig(ROOT / "outputs/results/llm_confusion_fold0.png", dpi=150)
    plt.show()
'''),
markdown('''
## 5. Kết luận (điền sau lượt full)

- Zero-shot và few-shot khác nhau bao nhiêu trên A và B?
- Few-shot có cải thiện F1 implicit không? Có giảm lỗi hate → no không?
- So với TF-IDF và transformer trên đúng fold 0, Qwen đứng ở đâu?
- Ghi rõ giới hạn: model Q4_K_M, prompt tự xây dựng, chỉ fold 0 và input khác baseline.

Đầu ra: `llm_results_fold0.csv`, `llm_comparison_fold0.csv`, hình confusion matrix,
4 file dự đoán và cache. Không gọi đây là điểm test của BTC.
''')]
nb = nbf.v4.new_notebook(cells=cells)
nb.metadata.kernelspec = {"display_name": "Python 3", "language": "python", "name": "python3"}
nb.metadata.language_info = {"name": "python", "version": "3.11"}
nbf.validate(nb)
nbf.write(nb, PROJECT / "notebooks/06_llm_zero_few_shot.ipynb")

runner = nbf.v4.new_notebook(cells=[
markdown('''
# Kaggle runner riêng cho notebook 06 — Qwen 7B, T4

**Settings:** GPU T4, Internet On; notebook và dataset đều Private.
**Input:** upload `sqe_nb06_bundle.zip` thành dataset mới, rồi Add Input.

Lần đầu: `MODE="smoke"` chạy 20 mẫu × 4 cấu hình, đo tốc độ. Sau đó đổi `MODE="full"`
để chạy đủ 599 mẫu × 4. Có thể Save Version → Save & Run All để chạy nền.
Runner chỉ gọi notebook 06, không train lại các notebook khác.

Chạy phiên mới: muốn tiếp tục cache thì upload `checkpoint_nb06.zip` hoặc
`ket_qua_nb06_kaggle.zip` từ phiên trước thành dataset Private, Add Input và điền
`RESUME_INPUT` bằng đường dẫn thư mục dataset đó. Checkpoint được cập nhật mỗi phút
trong khi notebook đang chạy. Muốn tiếp tục được phải lưu/tải checkpoint trước khi phiên bị mất.
'''),
code('''
MODE = "smoke"   # chạy thử trước; đổi thành "full" để chạy đủ 2.396 lượt
NUM_CTX = 4096
RESUME_INPUT = ""  # ví dụ đường dẫn dataset checkpoint trong /kaggle/input/...
assert MODE in {"smoke", "full"}
'''),
code('''
import sys
import subprocess
from pathlib import Path

assert Path("/kaggle/input").exists(), "Notebook này dành cho Kaggle."
subprocess.run([sys.executable, "-m", "pip", "install", "-q",
                "requests", "pandas", "numpy", "scikit-learn", "matplotlib",
                "nbformat", "nbclient", "ipykernel", "zstandard", "transformers>=4.37,<6"], check=True)
manifests = list(Path("/kaggle/input").rglob("sqe06_manifest.json"))
if not manifests:
    import zipfile
    archives = list(Path("/kaggle/input").rglob("sqe_nb06_bundle.zip"))
    assert len(archives) == 1, "Add Input dataset chứa sqe_nb06_bundle.zip."
    extracted = Path("/kaggle/temp/sqe06_input").resolve()
    extracted.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archives[0]) as archive:
        assert all((extracted / item.filename).resolve().is_relative_to(extracted)
                   for item in archive.infolist()), "ZIP chứa đường dẫn không an toàn"
        archive.extractall(extracted)
    manifests = list(extracted.rglob("sqe06_manifest.json"))
assert len(manifests) == 1, "Add Input đúng một dataset sqe_nb06_bundle mới."
source = manifests[0].parent
sys.path.insert(0, str(source / "nb06_tools"))
from kaggle_support import stage_bundle, start_ollama, pull_model, execute_and_export

project, source = stage_bundle(input_root=source, resume_input=RESUME_INPUT)
print("Dự án:", project)
environment = start_ollama("/kaggle/working/nb06_logs")
pull_model("qwen2.5:7b-instruct-q4_K_M")
'''),
code('''
status = execute_and_export(project, source, MODE, NUM_CTX)
status
'''),
markdown('''
## Đọc trạng thái và tải kết quả

- `smoke_complete`: chạy thử thành công; xem bảng thời gian trong notebook 06 đã xuất.
- `complete` với mode `full`: đủ 4 cấu hình × 599 mẫu.
- `failed`: chưa hoàn thành; xem `nb06_logs/notebook06.log`, vẫn tải ZIP để giữ cache.

Tab Output: tải **`ket_qua_nb06_kaggle.zip`**. Runner giữ lỗi trong status thay vì
làm mất cơ hội lấy cache; trạng thái xanh của giao diện Kaggle không thay cho `complete`.
ZIP chỉ gồm notebook 06, code hỗ trợ và output LLM, không gồm bảng tổng hợp cũ hay các
notebook 03–05/07–08. Theo `HUONG_DAN_KAGGLE_06.md` để ghép 4 dòng vào kết quả trên máy.
''')])
runner.metadata.kernelspec = nb.metadata.kernelspec
runner.metadata.language_info = nb.metadata.language_info
nbf.validate(runner)
nbf.write(runner, KAGGLE / "kaggle_runner_06.ipynb")

files = {}
def add(path, name):
    files[name] = path.read_bytes()

for name in ["__init__.py", "data.py", "llm.py", "llm_eval.py"]:
    add(PROJECT / "src/sqe" / name, f"SemEval2027_Task8/src/sqe/{name}")
add(PROJECT / "notebooks/06_llm_zero_few_shot.ipynb", "SemEval2027_Task8/notebooks/06_llm_zero_few_shot.ipynb")
add(PROJECT / "data/splits/folds_en.csv", "SemEval2027_Task8/data/splits/folds_en.csv")
for task in "AB":
    for name in ["majority_comment", "tfidf_comment", "roberta_comment", "twhate_comment", "mt_twhate_comment"]:
        path = PROJECT / "outputs/oof" / f"{name}_{task}.csv"
        add(path, f"SemEval2027_Task8/outputs/oof/{path.name}")
add(PROJECT / "outputs/results/all_results.csv", "SemEval2027_Task8/outputs/results/all_results.csv")
add(BASE / "StereoQueerEval_SemEval-2027/StereoQueerEval_training/StereoQueerEval_EN_training.tsv",
    "StereoQueerEval_SemEval-2027/StereoQueerEval_training/StereoQueerEval_EN_training.tsv")
for name in ["kaggle_support.py", "execute_06.py"]:
    add(KAGGLE / "nb06_tools" / name, f"nb06_tools/{name}")
manifest = {"bundle": "sqe_nb06", "schema_version": 1,
            "files": {name: hashlib.sha256(blob).hexdigest() for name, blob in files.items()}}
target = KAGGLE / "sqe_nb06_bundle.zip"
with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED) as archive:
    for name, blob in files.items():
        archive.writestr(name, blob)
    archive.writestr("sqe06_manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2))
print(f"Built {target.name}: {len(files)} files, {target.stat().st_size/1e6:.2f} MB")
