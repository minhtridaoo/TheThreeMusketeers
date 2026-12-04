"""Package only the EN data, frozen recipe/configs and P4 code; do not touch old notebooks."""
import hashlib
import json
import zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / "SemEval2027_Task8"

def build():
    paths = list((PROJECT / "src/sqe").glob("*.py"))
    paths += [PROJECT / "scripts/run_p4.py", PROJECT / "data/splits/folds_en.csv",
              PROJECT / "outputs/submissions/recipe.json",
              ROOT / "StereoQueerEval_SemEval-2027/StereoQueerEval_training/StereoQueerEval_EN_training.tsv"]
    recipe = json.loads((PROJECT / "outputs/submissions/recipe.json").read_text(encoding="utf-8"))
    for task in "AB":
        paths += [PROJECT / spec["path"] for spec in recipe[task]["component_configs"].values()]
    paths = sorted(set(paths))
    entries = {str(p.relative_to(ROOT)).replace("\\", "/"): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    manifest = {"format": "sqe_p4_v1", "recipe_sha256": entries["SemEval2027_Task8/outputs/submissions/recipe.json"],
                "files_sha256": entries}
    target = ROOT / "kaggle/sqe_p4_bundle.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for p in paths: z.write(p, p.relative_to(ROOT))
        z.writestr("p4_bundle_manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2))
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None
        for name, digest in entries.items(): assert hashlib.sha256(z.read(name)).hexdigest() == digest
    print(target, "files:", len(paths), "MiB:", round(target.stat().st_size / 1024**2, 2))

if __name__ == "__main__": build()
