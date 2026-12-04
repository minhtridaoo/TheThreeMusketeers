"""Đóng gói cho diễn tập P8.2/P6 trên Kaggle: code, script dự đoán, recipe, cấu hình các run, dữ liệu EN."""
import hashlib
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]  # thư mục "Đồ án", tự tìm theo vị trí file
PROJECT = ROOT / "SemEval2027_Task8"


def build(target=ROOT / "kaggle" / "sqe_p82_bundle.zip"):
    recipe = json.loads((PROJECT / "outputs/submissions/recipe.json").read_text(encoding="utf-8"))
    paths = sorted((PROJECT / "src" / "sqe").glob("*.py"))
    paths += [PROJECT / "scripts" / "predict_test.py", PROJECT / "data" / "splits" / "folds_en.csv",
              PROJECT / "outputs" / "submissions" / "recipe.json",
              ROOT / "StereoQueerEval_SemEval-2027" / "StereoQueerEval_training" / "StereoQueerEval_EN_training.tsv"]
    names = {n for t in "AB" for n in recipe[t]["components"] if not n.startswith("tfidf_")}
    for n in sorted(names):
        paths += [p for p in (PROJECT / "outputs" / "runs").glob(f"{n}_*.json") if p.stem[len(n) + 1:] in ("A", "B", "AB")]
    paths = sorted(set(paths))
    entries = {str(p.relative_to(ROOT)).replace("\\", "/"): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    manifest = {"format": "sqe_p82_v1", "recipe_strategy": {t: recipe[t]["strategy"] for t in "AB"},
                "files_sha256": entries}
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for p in paths:
            z.write(p, p.relative_to(ROOT))
        z.writestr("p82_bundle_manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2))
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None
        for name, digest in entries.items():
            assert hashlib.sha256(z.read(name)).hexdigest() == digest
    print(target, "| file:", len(paths), "| MB:", round(target.stat().st_size / 1e6, 2))


if __name__ == "__main__":
    build()
