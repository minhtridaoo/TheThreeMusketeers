"""Đóng gói code + dữ liệu EN + OOF tham chiếu cho P7 (DeBERTa trên Kaggle). Không sửa gì trong dự án."""
import hashlib
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]  # thư mục "Đồ án", tự tìm theo vị trí file
PROJECT = ROOT / "SemEval2027_Task8"


def build(target=ROOT / "kaggle" / "sqe_p7_bundle.zip"):
    paths = sorted(p for p in (PROJECT / "src" / "sqe").glob("*.py"))
    paths += [PROJECT / "data" / "splits" / "folds_en.csv",
              ROOT / "StereoQueerEval_SemEval-2027" / "StereoQueerEval_training" / "StereoQueerEval_EN_training.tsv"]
    for ref in ["roberta_comment", "twhate_comment"]:
        for t in "AB":
            paths += [PROJECT / "outputs" / "oof" / f"{ref}_{t}.csv", PROJECT / "outputs" / "runs" / f"{ref}_{t}.json"]
    entries = {str(p.relative_to(ROOT)).replace("\\", "/"): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    manifest = {"format": "sqe_p7_v1", "files_sha256": entries}
    target.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for p in paths:
            z.write(p, p.relative_to(ROOT))
        z.writestr("p7_bundle_manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2))
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None
        for name, digest in entries.items():
            assert hashlib.sha256(z.read(name)).hexdigest() == digest
    print(target, "| file:", len(paths), "| MB:", round(target.stat().st_size / 1e6, 2))
    return target


if __name__ == "__main__":
    import sys
    build(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "kaggle" / "sqe_p7_bundle.zip")
