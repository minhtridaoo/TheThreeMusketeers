import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("p82_decide_freeze", ROOT / "scripts" / "p82_decide_freeze.py")
fz = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fz)
RECIPE = ROOT / "outputs" / "submissions" / "recipe.json"


def report(a_sys, a_mean, b_sys, b_nobias, mode="pseudo_fold0", apply_mode="per_fold"):
    return {"mode": mode, "apply_mode": apply_mode,
            "pseudo_test_scores": {"A": {"macro_f1": a_sys}, "B": {"macro_f1": b_sys}},
            "pseudo_test_variants": {"A": {"mean_components": a_mean, "mean_then_stack": 0.7},
                                     "B": {"ensemble_no_bias": b_nobias, "mean_then_bias": 0.6}}}


def load_recipe():
    recipe = json.loads(RECIPE.read_text(encoding="utf-8"))
    if "freeze" in recipe:
        pytest.skip("recipe đã đóng băng")
    return recipe


def test_rule_boundaries():
    d = fz.decide(report(0.750, 0.760, 0.630, 0.640))          # đúng bằng ngưỡng -0,01 -> giữ
    assert d["A"]["keep"] and d["B"]["keep"]
    d = fz.decide(report(0.7458, 0.7595, 0.6365, 0.6402))      # số diễn tập 1: A thua 0,0137 -> đổi; B giữ
    assert not d["A"]["keep"] and d["B"]["keep"]
    d = fz.decide(report(0.76, 0.75, 0.60, 0.62))
    assert d["A"]["keep"] and not d["B"]["keep"]


def test_rejects_v1_and_smoke():
    with pytest.raises(ValueError):
        fz.decide(report(0.7, 0.7, 0.6, 0.6, apply_mode=None))
    with pytest.raises(ValueError):
        fz.decide(report(0.7, 0.7, 0.6, 0.6, mode="pseudo_fold0_SMOKE"))


def test_new_recipe_does_not_mutate_and_freezes():
    recipe = load_recipe()
    before = json.dumps(recipe, sort_keys=True)
    d = fz.decide(report(0.70, 0.76, 0.60, 0.62))               # đổi cả A và B
    out = fz.new_recipe(recipe, d, {"path": "x"}, {"A": 0.75, "B": 0.61})
    assert json.dumps(recipe, sort_keys=True) == before
    assert out["A"]["strategy"] == "mean of components" and set(out["A"]["components"].values()) == {1.0}
    assert out["B"]["strategy"] == "top-3 mean" and out["B"]["bias"] == [0.0, 0.0, 0.0]
    for t in "AB":   # phải đi đúng nhánh "trung bình đều, không bias" trong sqe.testtime
        s = out[t]["strategy"]
        assert not s.startswith("stacking") and not s.endswith("+ bias")
    assert out["A"]["previous_recipe"]["strategy"] == recipe["A"]["strategy"]
    assert "freeze" in out
    with pytest.raises(ValueError):
        fz.new_recipe(out, d, {}, None)
    kept = fz.new_recipe(recipe, fz.decide(report(0.76, 0.76, 0.64, 0.64)), {}, None)
    assert kept["A"] == recipe["A"] and kept["B"] == recipe["B"]


def test_dev_score_matches_roadmap():
    """OOF phát triển của phương án thay thế khớp số ở ROADMAP 6.1 (A 0,7536; B không bias 0,6145)."""
    recipe = load_recipe()
    _, a = fz.dev_score("A", list(recipe["A"]["components"]))
    _, b = fz.dev_score("B", list(recipe["B"]["components"]))
    assert abs(a - 0.7536) < 6e-4 and abs(b - 0.6145) < 6e-4, (a, b)
