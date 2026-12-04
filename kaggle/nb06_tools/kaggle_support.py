"""Kaggle-only setup and durable exports for notebook 06."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tarfile
import time
import zipfile
from pathlib import Path

import requests

OLLAMA_VERSION = "0.40.3"
OLLAMA_SHA256 = "ce6f8b671a699bf1ebafb28d60dbbabf4f37b30b499145fa308a8ba72de021d6"


def stage_bundle(input_root="/kaggle/input", work="/kaggle/temp/sqe06_work", resume_input=""):
    root = Path(input_root)
    manifests = list(root.rglob("sqe06_manifest.json"))
    if len(manifests) != 1:
        raise RuntimeError(f"Cần đúng 1 dataset sqe_nb06_bundle mới; thấy {len(manifests)} manifest.")
    source = manifests[0].parent
    manifest = json.loads(manifests[0].read_text(encoding="utf-8"))
    work = Path(work)
    work.mkdir(parents=True, exist_ok=True)
    for relative, expected in manifest["files"].items():
        path = source / relative
        dest = work / relative
        if not path.resolve().is_relative_to(source.resolve()) or not dest.resolve().is_relative_to(work.resolve()):
            raise ValueError(f"Manifest chứa đường dẫn ngoài bundle: {relative}")
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"File input khác manifest: {relative}")
        # Code/input baselines may be refreshed; live LLM results are never bundled here.
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dest)
    project = work / "SemEval2027_Task8"
    if resume_input:
        restore_cache(Path(resume_input), project)
    return project, source


def restore_cache(source, project):
    source = source.resolve()
    input_root = Path("/kaggle/input").resolve()
    if not source.is_relative_to(input_root):
        raise ValueError("RESUME_INPUT phải là đường dẫn dataset trong /kaggle/input.")
    if not source.exists():
        raise FileNotFoundError(source)
    found = 0
    for folder in source.rglob("llm_cache"):
        if not folder.is_dir():
            continue
        for src in folder.glob("*"):
            if not src.is_file() or not src.name.startswith("qwen7b_"):
                continue
            dest = project / "outputs/llm_cache" / src.name
            dest.parent.mkdir(parents=True, exist_ok=True)
            if not dest.exists():
                shutil.copy2(src, dest)
                found += 1
            elif dest.read_bytes() != src.read_bytes():
                # Prefer the longer journal only if it extends the shorter exactly.
                a, b = dest.read_bytes(), src.read_bytes()
                if b.startswith(a):
                    shutil.copy2(src, dest)
                elif not a.startswith(b):
                    raise ValueError(f"Hai cache khác nhau: {src.name}. Chỉ gắn một checkpoint mới nhất.")
    if not found and not list((project / "outputs/llm_cache").glob("qwen7b_*.jsonl")):
        raise RuntimeError("Không thấy cache trong RESUME_INPUT; upload bản ZIP checkpoint đã giải nén.")
    print(f"Đã khôi phục {found} file cache; fingerprint sẽ được kiểm tra trước khi dùng.", flush=True)


def start_ollama(log_dir):
    import zstandard
    if sys.platform != "linux":
        raise RuntimeError("Setup này chỉ chạy trong notebook Linux/Kaggle.")
    gpu = subprocess.check_output(["nvidia-smi", "--query-gpu=name,driver_version,memory.total",
                                   "--format=csv,noheader"], text=True).strip()
    print("GPU:", gpu, flush=True)
    runtime = Path("/kaggle/temp/sqe06_ollama")
    binary = runtime / "bin/ollama"
    marker = runtime / ".installed-version"
    if not (binary.exists() and marker.exists() and marker.read_text() == OLLAMA_VERSION):
        runtime.mkdir(parents=True, exist_ok=True)
        archive = runtime / "ollama.tar.zst"
        url = f"https://github.com/ollama/ollama/releases/download/v{OLLAMA_VERSION}/ollama-linux-amd64.tar.zst"
        print(f"Tải Ollama {OLLAMA_VERSION} (~1,44 GB)...", flush=True)
        hasher, downloaded, last = hashlib.sha256(), 0, time.monotonic()
        with requests.get(url, stream=True, timeout=(30, 120)) as response:
            response.raise_for_status()
            with archive.open("wb") as stream:
                for chunk in response.iter_content(8 * 1024 * 1024):
                    stream.write(chunk)
                    hasher.update(chunk)
                    downloaded += len(chunk)
                    if time.monotonic() - last >= 15:
                        print(f"  Ollama: {downloaded / 1e6:.0f} MB", flush=True)
                        last = time.monotonic()
        if hasher.hexdigest() != OLLAMA_SHA256:
            raise ValueError("Checksum Ollama không khớp; dừng trước khi giải nén/chạy.")
        with archive.open("rb") as compressed:
            with zstandard.ZstdDecompressor().stream_reader(compressed) as unpacked:
                with tarfile.open(fileobj=unpacked, mode="r|") as tar:
                    tar.extractall(runtime, filter="data")
        archive.unlink()
        marker.write_text(OLLAMA_VERSION)
    env = dict(os.environ, OLLAMA_HOST="127.0.0.1:11434", OLLAMA_MODELS="/kaggle/temp/sqe06_models",
               OLLAMA_NUM_PARALLEL="1", OLLAMA_MAX_LOADED_MODELS="1", CUDA_VISIBLE_DEVICES="0")
    log_dir = Path(log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)
    url = "http://127.0.0.1:11434"
    try:
        ready = requests.get(url + "/api/version", timeout=2)
        ready.raise_for_status()
    except requests.RequestException:
        log_file = (log_dir / "ollama_server.log").open("a", encoding="utf-8")
        proc = subprocess.Popen([str(binary), "serve"], env=env, stdout=log_file, stderr=subprocess.STDOUT)
        log_file.close()
        deadline = time.monotonic() + 120
        while True:
            if proc.poll() is not None:
                raise RuntimeError("Ollama không khởi động. Xem ollama_server.log.")
            try:
                ready = requests.get(url + "/api/version", timeout=2)
                ready.raise_for_status()
                break
            except requests.RequestException:
                if time.monotonic() > deadline:
                    raise TimeoutError("Ollama chưa sẵn sàng sau 120 giây.")
                time.sleep(1)
    version = ready.json()["version"]
    if version != OLLAMA_VERSION:
        raise RuntimeError(f"Server có sẵn dùng Ollama {version}, cần {OLLAMA_VERSION}. Restart Session.")
    print("Ollama sẵn sàng:", version, flush=True)
    return {"gpu": gpu, "ollama_version": version, "ollama_archive_sha256": OLLAMA_SHA256}


def pull_model(model):
    print("Tải/kiểm tra model:", model, "(~4,7 GB khi chưa có)", flush=True)
    last, status = 0, None
    with requests.post("http://127.0.0.1:11434/api/pull", json={"model": model, "stream": True},
                       stream=True, timeout=(20, 300)) as response:
        response.raise_for_status()
        for line in response.iter_lines():
            if not line:
                continue
            row = json.loads(line)
            if row.get("error"):
                raise RuntimeError(row["error"])
            now = time.monotonic()
            if row.get("status") != status or now - last >= 15:
                pct = f" {100 * row.get('completed', 0) / row['total']:.0f}%" if row.get("total") else ""
                print("  " + row.get("status", "") + pct, flush=True)
                last, status = now, row.get("status")


def pack_results(project, destination, status=None):
    project, destination = Path(project), Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    if status is not None:
        status_path = project / "outputs/llm_cache/execution_status.json"
        status_path.parent.mkdir(parents=True, exist_ok=True)
        status_path.write_text(json.dumps(status, ensure_ascii=False, indent=2), encoding="utf-8")
    files = [project / "notebooks/06_llm_zero_few_shot.ipynb"]
    for directory in ["outputs/llm_cache", "outputs/llm_predictions"]:
        files.extend(p for p in (project / directory).rglob("*") if p.is_file())
    files.extend(p for p in (project / "outputs/results").glob("llm_*") if p.is_file())
    # Include only code needed for merging; never ship the old master or other notebooks.
    for name in ["__init__.py", "data.py", "llm.py", "llm_eval.py"]:
        files.append(project / "src/sqe" / name)
    temporary = destination.with_suffix(".tmp")
    with zipfile.ZipFile(temporary, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for path in files:
            if path.exists() and not path.name.endswith(".tmp"):
                z.write(path, str(Path("SemEval2027_Task8") / path.relative_to(project)))
    temporary.replace(destination)
    return destination


def execute_and_export(project, source, mode, num_ctx, resume_input=""):
    project = Path(project)
    working = Path("/kaggle/working")
    log_dir = working / "nb06_logs"
    log_dir.mkdir(exist_ok=True)
    env = dict(os.environ, SQE06_MODE=mode, SQE06_NUM_CTX=str(num_ctx), PYTHONUNBUFFERED="1")
    status_path = project / "outputs/llm_cache/execution_status.json"
    status_path.parent.mkdir(parents=True, exist_ok=True)
    status_path.write_text(json.dumps({"status": "running", "mode": mode}), encoding="utf-8")
    progress = project / "outputs/llm_cache/progress.json"
    if progress.exists():
        progress.unlink()
    command = [sys.executable, "-u", str(source / "nb06_tools/execute_06.py"), str(project)]
    with (log_dir / "notebook06.log").open("w", encoding="utf-8") as stream:
        proc = subprocess.Popen(command, cwd=project / "notebooks", env=env,
                                stdout=stream, stderr=subprocess.STDOUT)
    started, last_pack = time.monotonic(), 0
    checkpoint = working / "checkpoint_nb06.zip"
    while proc.poll() is None:
        time.sleep(15)
        minutes = (time.monotonic() - started) / 60
        try:
            p = json.loads(progress.read_text(encoding="utf-8"))
            eta = f", còn ~{p['eta_minutes']:.1f} phút trong lượt này" if p.get("eta_minutes") is not None else ""
            print(f"[{minutes:.1f} phút] {p['phase']} {p['experiment']}/{p['subtask']}: "
                  f"{p['done']}/{p['total']} ({p['status']}){eta}", flush=True)
        except (OSError, ValueError):
            print(f"[{minutes:.1f} phút] Đang kiểm tra tokenizer/GPU hoặc chuẩn bị notebook...", flush=True)
        if time.monotonic() - last_pack >= 60:
            pack_results(project, checkpoint)
            last_pack = time.monotonic()
    status = json.loads(status_path.read_text(encoding="utf-8")) if status_path.exists() else {"status": "failed"}
    if proc.returncode != 0:
        status["status"] = "failed"
        print((log_dir / "notebook06.log").read_text(encoding="utf-8", errors="replace")[-5000:], flush=True)
    final = working / "ket_qua_nb06_kaggle.zip"
    pack_results(project, final, status)
    pack_results(project, checkpoint)
    print("\nTRẠNG THÁI:", status["status"], "| MODE:", mode, flush=True)
    print("Tải:", final, flush=True)
    benchmark_path = project / "outputs/results/llm_smoke_benchmark.csv"
    if status["status"] in {"smoke_complete", "complete"} and benchmark_path.exists():
        import pandas as pd
        benchmark = pd.read_csv(benchmark_path)
        print(benchmark.to_string(index=False), flush=True)
        print(f"Ước tính 4 lượt đầy đủ: {benchmark.estimated_full_minutes.sum()/60:.2f} giờ "
              "(ước lượng từ smoke, chưa gồm setup).", flush=True)
    if status["status"] == "failed":
        print("Chưa hoàn thành. ZIP vẫn giữ cache để sửa lỗi và chạy tiếp; xem notebook06.log.", flush=True)
    return status
