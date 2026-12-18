"""Vẽ biểu đồ kết quả từ số liệu THẬT (validated_results.csv, p3_strategies.csv, p8_results.csv)."""
import sys
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(sys.argv[1]); out = Path(sys.argv[2])
v = pd.read_csv(root / "outputs/results/validated_results.csv")
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": INK2,
                     "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK})

def row(sub, nb, model, inp, exp=None):
    d = v[(v.subtask == sub) & (v.notebook.astype(str) == nb) & (v.model == model) & (v.input == inp)]
    if exp is not None:
        d = d[d.experiment == exp]
    assert len(d) == 1, (sub, nb, model, inp, exp, len(d))
    return d.iloc[0]

TW = "cardiffnlp/twitter-roberta-base-hate-latest"
systems = [
    ("Majority", lambda s: row(s, "03", "majority", "comment")),
    ("Random", lambda s: row(s, "03", "random", "comment")),
    ("TF-IDF + LR", lambda s: row(s, "03", "tfidf_lr", "comment")),
    ("RoBERTa-base", lambda s: row(s, "03", "roberta-base", "comment")),
    ("Twitter-RoBERTa-hate", lambda s: row(s, "04", TW, "comment")),
    ("Đa nhiệm Twitter-RoBERTa", lambda s: row(s, "05", TW, "comment", "mt_twhate_comment")),
    ("DeBERTa-v3-base", lambda s: row(s, "P7", "microsoft/deberta-v3-base", "comment")),
    ("Hệ thống cuối", lambda s: v[(v.subtask == s) & (v.experiment == "selected_recipe")].iloc[0]),
]
fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.9), sharey=True)
names = [n for n, _ in systems][::-1]
for ax, sub, col, title in [(axes[0], "A", BLUE, "Subtask A (khuôn mẫu)"), (axes[1], "B", ORANGE, "Subtask B (thù ghét)")]:
    vals = [f(sub) for _, f in systems][::-1]
    m = [r.macro_f1 for r in vals]; sd = [r.macro_f1_std for r in vals]
    y = range(len(m))
    ax.barh(y, m, height=0.62, color=col, xerr=sd, error_kw={"ecolor": INK2, "elinewidth": 1, "capsize": 2})
    for yi, mi, si in zip(y, m, sd):
        ax.text(mi + si + 0.008, yi, f"{mi:.4f}".replace(".", ","), va="center", fontsize=8, color=INK)
    ax.set_yticks(list(y)); ax.set_yticklabels(names)
    ax.set_xlim(0, 0.86); ax.set_title(title, fontsize=10, color=INK, loc="left", fontweight="bold")
    ax.set_xlabel("macro-F1 (trung bình ± độ lệch chuẩn, 5 fold theo video)")
    ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True)
    for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
fig.tight_layout()
fig.savefig(out / "ketqua_macro_f1.png", dpi=200); fig.savefig(out / "ketqua_macro_f1.pdf")

# F1 từng lớp của B
sysB = systems[2:]
fig, ax = plt.subplots(figsize=(9.2, 3.6))
import numpy as np
x = np.arange(len(sysB)); w = 0.26
for i, (lab, colname, c) in enumerate([("no", "f1_no", BLUE), ("yes_implicit", "f1_yes_implicit", ORANGE), ("yes_explicit", "f1_yes_explicit", AQUA)]):
    vals = [f("B")[colname] for _, f in sysB]
    ax.bar(x + (i - 1) * w, vals, width=w - 0.02, color=c, label=lab)
    for xi, vi in zip(x + (i - 1) * w, vals):
        ax.text(xi, vi + 0.01, f"{vi:.2f}".replace(".", ","), ha="center", fontsize=6.8, color=INK)
ax.set_xticks(x); ax.set_xticklabels([n.replace("Twitter-RoBERTa-hate", "Twitter-\nRoBERTa-hate").replace("Đa nhiệm Twitter-RoBERTa", "Đa nhiệm\nTwitter-RoBERTa") for n, _ in sysB], fontsize=8)
ax.set_ylabel("F1 theo lớp (OOF 5 fold)"); ax.set_ylim(0, 0.85)
ax.legend(frameon=False, ncol=3, loc="upper left")
ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
fig.tight_layout(); fig.savefig(out / "f1_tung_lop_B.png", dpi=200); fig.savefig(out / "f1_tung_lop_B.pdf")

# Chọn hệ thống: các chiến lược + stacking
p3 = pd.read_csv(root / "outputs/results/p3_strategies.csv")
p8 = pd.read_csv(root / "outputs/p8_stacking/p8_results.csv")
fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.4))
for ax, sub, col in [(axes[0], "A", BLUE), (axes[1], "B", ORANGE)]:
    d = p3[p3.subtask == sub][["strategy", "macro_f1", "macro_f1_std"]].values.tolist()
    st = p8[(p8.subtask == sub) & p8["hệ thống"].str.startswith("stack")][["hệ thống", "macro_f1", "std"]].values.tolist()
    rows = d + st
    labels = [r[0].replace("best single", "best single").replace("top-3 mean", "top-3 mean") for r in rows][::-1]
    m = [r[1] for r in rows][::-1]; sd = [r[2] for r in rows][::-1]
    chosen = "stack_A" if sub == "A" else "top-3 mean + bias"
    colors = [col if l == chosen else "#b9c9dc" if sub == "A" else "#f6c3a6" for l in labels]
    y = np.arange(len(m))
    ax.barh(y, m, height=0.6, color=colors, xerr=sd, error_kw={"ecolor": INK2, "elinewidth": 1, "capsize": 2})
    for yi, mi, si in zip(y, m, sd):
        ax.text(mi + si + 0.002, yi, f"{mi:.4f}".replace(".", ","), va="center", fontsize=7.5, color=INK)
    lo = min(m) - 0.03
    ax.set_xlim(lo, max(m) + 0.04); ax.set_yticks(y); ax.set_yticklabels(labels, fontsize=8)
    ax.set_title(f"Subtask {sub} (đậm = hệ thống được chọn)", fontsize=9.5, loc="left", fontweight="bold", color=INK)
    ax.set_xlabel("macro-F1 (cross-fitting, 5 fold)")
    ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True)
    for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
fig.tight_layout(); fig.savefig(out / "chon_he_thong.png", dpi=200); fig.savefig(out / "chon_he_thong.pdf")
print("ok")
