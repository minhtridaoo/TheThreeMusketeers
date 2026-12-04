"""Execute notebook 06, preserving cell outputs even on failure."""
import json
import os
import sys
import traceback
from pathlib import Path

import nbformat
from nbclient import NotebookClient

project = Path(sys.argv[1]).resolve()
path = project / "notebooks/06_llm_zero_few_shot.ipynb"
status_path = project / "outputs/llm_cache/execution_status.json"
status_path.parent.mkdir(parents=True, exist_ok=True)
nb = nbformat.read(path, as_version=4)
status = {"mode": os.environ.get("SQE06_MODE", "smoke")}
try:
    client = NotebookClient(nb, timeout=None, startup_timeout=180, kernel_name="python3",
                            resources={"metadata": {"path": str(path.parent)}})
    client.execute()
    status["status"] = "complete" if status["mode"] == "full" else "smoke_complete"
except Exception as exc:
    traceback.print_exc()
    status.update(status="failed", error=f"{type(exc).__name__}: {exc}")
finally:
    nbformat.write(nb, path)
    status_path.write_text(json.dumps(status, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(status, ensure_ascii=False), flush=True)
sys.exit(0 if status["status"] != "failed" else 1)
