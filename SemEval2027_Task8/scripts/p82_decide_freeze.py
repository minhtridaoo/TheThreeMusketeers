"""P8.2c – Áp quy tắc quyết định đặt trước (ROADMAP 6.1, ngày 27/10) lên kết quả diễn tập 2, rồi đóng băng recipe.

    C:\\Python314\\python.exe scripts/p82_decide_freeze.py [thư_mục_diễn_tập] [--apply]

Mặc định đọc outputs/p82_rehearsal_v2/report.json (do kaggle/import_p82_rehearsal.py tạo) và CHỈ IN quyết định.
Thêm --apply để ghi: sao lưu recipe.json + selected_*.csv vào outputs/audit/<ngày>-freeze/before/, sửa recipe theo
quyết định, ghi khối "freeze" vào recipe.json. Từ chối nếu recipe đã đóng băng hoặc report không phải v2 (per_fold).

Quy tắc (không đổi sau khi có kết quả):
- A: giữ stacking nếu điểm held-out của hệ thống nộp (stacking theo fold) >= mean_components - 0,01;
     nếu không -> A = trung bình đều các thành phần (không tham số học).
- B: giữ bias nếu điểm held-out có bias (theo fold) >= ensemble_no_bias - 0,01; nếu không -> bỏ bias.
"""
import hashlib
import json
import shutil
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

TOLERANCE = 0.01
RULE_DATE = "2026-10-27"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def decide(report, tol=TOLERANCE):
    """Trả về {task: {...}} từ report.json của diễn tập v2. Hàm thuần, không đọc/ghi file."""
    if report.get("apply_mode") != "per_fold":
        raise ValueError("report không phải diễn tập v2 (apply_mode != per_fold).")
    if str(report.get("mode", "")).endswith("SMOKE"):
        raise ValueError("report là SMOKE – không dùng để quyết định.")
    var, sub = report["pseudo_test_variants"], report["pseudo_test_scores"]
    a_sys, a_ref = float(sub["A"]["macro_f1"]), float(var["A"]["mean_components"])
    b_sys, b_ref = float(sub["B"]["macro_f1"]), float(var["B"]["ensemble_no_bias"])
    # làm tròn 4 chữ số như report để tránh sai số dấu phẩy động ở đúng ngưỡng
    keep_a = round(a_sys - a_ref, 4) >= -tol
    keep_b = round(b_sys - b_ref, 4) >= -tol
    return {
        "A": {"keep": keep_a, "system": a_sys, "reference_name": "mean_components", "reference": a_ref,
              "margin": round(a_sys - a_ref, 4),
              "decision": "giữ stacking" if keep_a else "đổi sang trung bình đều các thành phần"},
        "B": {"keep": keep_b, "system": b_sys, "reference_name": "ensemble_no_bias", "reference": b_ref,
              "margin": round(b_sys - b_ref, 4),
              "decision": "giữ bias" if keep_b else "bỏ bias (trung bình đều top-3)"},
    }


def new_recipe(recipe, decision, rehearsal_info, dev_scores=None):
    """Recipe mới (bản sao) theo quyết định. dev_scores: {task: macro-F1 OOF phát triển của phương án mới}."""
    if "freeze" in recipe:
        raise ValueError("recipe đã đóng băng – không sửa lại.")
    r = json.loads(json.dumps(recipe))
    for t in "AB":
        if decision[t]["keep"]:
            continue
        old = r[t]
        prev = {k: old[k] for k in ("strategy", "components", "bias", "development_macro_f1") if k in old}
        r[t] = {**{k: v for k, v in old.items() if k not in ("stacker", "selection_rule", "previous_recipe")},
                "strategy": "mean of components" if t == "A" else "top-3 mean",
                "components": {n: 1.0 for n in old["components"]}, "bias": [0.0] * len(old["labels"]),
                "development_macro_f1": None if dev_scores is None else dev_scores.get(t),
                "parameters_fit_scope": "không có tham số học (trung bình đều)",
                "selection_rule": {"rule": f"quy tắc diễn tập 2 đặt ngày {RULE_DATE} (ROADMAP 6.1)",
                                   **{k: decision[t][k] for k in ("system", "reference_name", "reference", "margin")}},
                "previous_recipe": prev}
    r["freeze"] = {"date": date.today().isoformat(), "rule_date": RULE_DATE, "tolerance": TOLERANCE,
                   "decisions": {t: dict(decision[t]) for t in "AB"}, "rehearsal": rehearsal_info,
                   "note": "Recipe đóng băng: sau mốc này không đổi model/ngưỡng; chỉ sửa lỗi quy trình."}
    return r


def dev_score(task, components):
    """OOF phát triển (mean 5 fold) của trung bình đều các thành phần, không bias."""
    from sqe.data import TASKS
    from sqe.decision import average
    from sqe.metrics import fold_scores
    from sqe.results import load_oof
    oof = average([load_oof(n, task) for n in components], TASKS[task][1])
    return oof, float(fold_scores(oof, TASKS[task][1]).macro_f1.mean())


def main(argv):
    apply = "--apply" in argv
    args = [a for a in argv if not a.startswith("--")]
    src = Path(args[0]).resolve() if args else ROOT / "outputs" / "p82_rehearsal_v2"
    report_path = src / "report.json"
    if not report_path.exists():
        raise SystemExit(f"Chưa có {report_path}. Nhập diễn tập 2 bằng kaggle/import_p82_rehearsal.py trước.")
    report = json.loads(report_path.read_text(encoding="utf-8"))
    dec = decide(report)
    for t in "AB":
        d = dec[t]
        print(f"{t}: hệ thống nộp {d['system']:.4f} | {d['reference_name']} {d['reference']:.4f} | "
              f"chênh {d['margin']:+.4f} (ngưỡng -{TOLERANCE}) -> {d['decision']}")

    recipe_path = ROOT / "outputs" / "submissions" / "recipe.json"
    recipe = json.loads(recipe_path.read_text(encoding="utf-8"))
    dev, oofs = {}, {}
    for t in "AB":
        if not dec[t]["keep"]:
            oofs[t], dev[t] = dev_score(t, list(recipe[t]["components"]))
            print(f"{t}: OOF phát triển của phương án mới = {dev[t]:.4f} "
                  f"(trước: {recipe[t]['development_macro_f1']:.4f})")
    info = {"path": str(src.relative_to(ROOT)).replace("\\", "/") if src.is_relative_to(ROOT) else str(src),
            "report_sha256": sha(report_path), "mode": report.get("mode"),
            "gpu": report.get("environment", {}).get("gpu"), "minutes_total": report.get("minutes_total")}
    out = new_recipe(recipe, dec, info, dev)
    if not apply:
        print("Chế độ xem trước: không ghi gì. Thêm --apply để đóng băng.")
        return dec
    backup = ROOT / "outputs" / "audit" / f"{date.today().isoformat()}-freeze" / "before"
    if backup.exists():
        raise SystemExit(f"Đã có {backup} – kiểm tra trước khi chạy lại.")
    for rel in ["outputs/submissions/recipe.json", "outputs/selection/selected_A.csv",
                "outputs/selection/selected_B.csv"]:
        (backup / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / rel, backup / rel)
    for t, oof in oofs.items():
        oof.to_csv(ROOT / "outputs" / "selection" / f"selected_{t}.csv", index=False)
    recipe_path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Đã sao lưu vào", backup, "và đóng băng recipe.json")
    return dec


if __name__ == "__main__":
    main(sys.argv[1:])
