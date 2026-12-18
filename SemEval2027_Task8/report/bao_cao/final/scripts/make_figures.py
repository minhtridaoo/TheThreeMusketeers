# -*- coding: utf-8 -*-
"""Vẽ các biểu đồ cho báo cáo (bản cuối) từ số liệu thật của dự án.

Chạy từ bất kỳ đâu:  python make_figures.py
Chỉ ĐỌC các file trong outputs/ và report/phan_tich_65_mau/; chỉ GHI vào report/bao_cao/final/figures/.
"""
from pathlib import Path
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]            # .../SemEval2027_Task8
OUT = HERE.parent / "figures"
OUT.mkdir(exist_ok=True)
RES = ROOT / "outputs" / "results"
OOF = ROOT / "outputs" / "oof"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9.5, "axes.spines.top": False,
    "axes.spines.right": False, "axes.titlesize": 10.5, "axes.titleweight": "bold",
    "legend.frameon": False, "savefig.bbox": "tight", "savefig.dpi": 250, "pdf.fonttype": 42,
})
C_A, C_B = "#2b6cb0", "#dd6b20"
C_NO, C_IM, C_EX = "#2f855a", "#d69e2e", "#c53030"
GREY = "#a0aec0"


def vn(x, d=4):
    """Định dạng số kiểu Việt Nam (dấu phẩy thập phân)."""
    return f"{x:.{d}f}".replace(".", ",")


def save(fig, name):
    fig.savefig(OUT / f"{name}.pdf")
    fig.savefig(OUT / f"{name}.png")
    plt.close(fig)
    print("đã ghi", name)


# ---------------------------------------------------------------- dữ liệu
vr = pd.read_csv(RES / "validated_results.csv", encoding="utf-8-sig")


def row(subtask, model=None, inp="comment", experiment=None, nb=None):
    d = vr[vr.subtask == subtask]
    if model is not None:
        d = d[d.model == model]
    if inp is not None:
        d = d[d.input == inp]
    if experiment is not None:
        d = d[d.experiment == experiment]
    if nb is not None:
        d = d[d.notebook == nb]
    assert len(d) >= 1, (subtask, model, inp, experiment, nb)
    return d.iloc[0]


TW = "cardiffnlp/twitter-roberta-base-hate-latest"
systems = [  # (nhãn hiển thị, hàm lấy dòng theo subtask)
    ("Random", lambda s: row(s, "random")),
    ("Majority", lambda s: row(s, "majority")),
    ("TF-IDF + LR\n(comment + title)", lambda s: row(s, "tfidf_lr", "comment_title")),
    ("TF-IDF + LR", lambda s: row(s, "tfidf_lr")),
    ("RoBERTa-base", lambda s: row(s, "roberta-base", nb="03")),
    ("Twitter-RoBERTa-hate", lambda s: row(s, TW, nb="04")),
    ("Multi-task\nTwitter-RoBERTa-hate", lambda s: row(s, TW, experiment="mt_twhate_comment")),
    ("DeBERTa-v3-base", lambda s: row(s, "microsoft/deberta-v3-base")),
    ("Hệ thống cuối", lambda s: row(s, None, None, experiment="selected_recipe")),
]

# ---------------------------------------------------------------- Hình 1: so sánh macro-F1 A/B
fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2), sharey=True)
labels = [s[0] for s in systems]
y = np.arange(len(labels))
for ax, sub, col in zip(axes, "AB", (C_A, C_B)):
    vals = [f(sub).macro_f1 for _, f in systems]
    errs = [f(sub).macro_f1_std for _, f in systems]
    colors = [GREY if i < 2 else col for i in range(len(vals))]
    colors[-1] = "#1a202c"
    ax.barh(y, vals, xerr=errs, color=colors, height=0.62, capsize=2.5,
            error_kw={"elinewidth": 0.8, "ecolor": "#4a5568"})
    for yi, v, e in zip(y, vals, errs):
        ax.text(v + e + 0.015, yi, vn(v), va="center", fontsize=8.5)
    ax.set_xlim(0, 0.95)
    ax.set_title(f"Subtask {sub} — macro-F1 (trung bình ± std, 5 fold)")
    ax.axvline(vals[3], color="#718096", ls=":", lw=0.8)
    ax.grid(axis="x", alpha=0.25)
axes[0].set_yticks(y, labels)
axes[0].invert_yaxis()
fig.text(0.5, -0.02, "Đường chấm: mức TF-IDF + LR (comment). Thanh đen: hệ thống cuối "
         "(A: stacking 10 mô hình; B: trung bình 3 mô hình + bias).", ha="center", fontsize=8.5)
save(fig, "fig_macro_f1_models")

# ---------------------------------------------------------------- Hình 2: F1 từng lớp B
per = [("TF-IDF\n+ LR", row("B", "tfidf_lr")),
       ("RoBERTa-base", row("B", "roberta-base", nb="03")),
       ("Twitter-\nRoBERTa-hate", row("B", TW, nb="04")),
       ("Multi-task\nTwitter-RoBERTa-hate", row("B", TW, experiment="mt_twhate_comment")),
       ("DeBERTa-v3-base", row("B", "microsoft/deberta-v3-base")),
       ("Hệ thống\ncuối B", row("B", None, None, experiment="selected_recipe"))]
fig, ax = plt.subplots(figsize=(9.5, 3.6))
x = np.arange(len(per))
w = 0.26
for k, (col, name, c) in enumerate([("f1_no", "no", C_NO), ("f1_yes_implicit", "yes_implicit", C_IM),
                                     ("f1_yes_explicit", "yes_explicit", C_EX)]):
    vals = [r[col] for _, r in per]
    ax.bar(x + (k - 1) * w, vals, w, color=c, label=name)
    for xi, v in zip(x, vals):
        ax.text(xi + (k - 1) * w, v + 0.01, vn(v, 2), ha="center", fontsize=7.2)
ax.set_xticks(x, [p[0] for p in per])
ax.set_ylim(0, 0.88)
ax.set_ylabel("F1 theo lớp")
ax.set_title("Subtask B — F1 từng lớp (OOF 5 fold): lớp implicit luôn thấp nhất")
ax.legend(ncol=3, loc="upper left")
ax.grid(axis="y", alpha=0.25)
save(fig, "fig_perclass_B")

# ---------------------------------------------------------------- Hình 3: bậc thang chọn hệ thống
p3 = pd.read_csv(RES / "p3_strategies.csv", encoding="utf-8-sig")
p8 = pd.read_csv(ROOT / "outputs" / "p8_stacking" / "p8_results.csv", encoding="utf-8-sig")
p8 = p8.rename(columns={p8.columns[1]: "system"})


def s3(sub, strat):
    r = p3[(p3.subtask == sub) & (p3.strategy == strat)].iloc[0]
    return r.macro_f1, r.macro_f1_std


def s8(sub, sysname):
    r = p8[(p8.subtask == sub) & (p8.system == sysname)].iloc[0]
    return r.macro_f1, r["std"]


ladA = [("Best single", *s3("A", "best single"), False),
        ("Best single + bias", *s3("A", "best single + bias"), False),
        ("Top-3 mean", *s3("A", "top-3 mean"), False),
        ("Greedy + bias", *s3("A", "greedy + bias"), False),
        ("Stacking (LR)", *s8("A", "stack_A"), True)]
ladB = [("Best single", *s3("B", "best single"), False),
        ("Best single + bias", *s3("B", "best single + bias"), False),
        ("Top-3 mean", *s3("B", "top-3 mean"), False),
        ("Top-3 mean + bias", *s3("B", "top-3 mean + bias"), True),
        ("Stacking (LR)*", *s8("B", "stack_B"), False)]
fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.7))
for ax, lad, col, sub in zip(axes, (ladA, ladB), (C_A, C_B), "AB"):
    xs = np.arange(len(lad))
    vals = [l[1] for l in lad]
    errs = [l[2] for l in lad]
    cols = [col if l[3] else "#cbd5e0" for l in lad]
    edge = ["#1a202c" if l[3] else "none" for l in lad]
    ax.bar(xs, vals, yerr=errs, color=cols, edgecolor=edge, linewidth=1.2, capsize=3,
           error_kw={"elinewidth": 0.8})
    for xi, v, e in zip(xs, vals, errs):
        ax.text(xi, v + e + 0.002, vn(v), ha="center", fontsize=8)
    lo = min(vals) - 0.04
    ax.set_ylim(lo, max(vals) + 0.045)
    ax.set_xticks(xs, [l[0] for l in lad], rotation=18, ha="right", fontsize=8.3)
    ax.set_title(f"Subtask {sub}: từ mô hình đơn đến hệ thống được chọn")
    ax.grid(axis="y", alpha=0.25)
axes[0].set_ylabel("macro-F1 (OOF cross-fit)")
fig.text(0.5, -0.12, "Cột viền đen = phương án được nhận theo quy tắc đặt trước. (*) Stacking B: không nhận vì chỉ thắng 3/5 fold.\n"
         "A: các chiến lược trung bình dùng 9 ứng viên; stacking dùng 10 ứng viên (có DeBERTa-v3).",
         ha="center", fontsize=8.3)
save(fig, "fig_selection_ladder")

# ---------------------------------------------------------------- Hình 4: từng fold stacking A
pf = pd.read_csv(ROOT / "outputs" / "p8_stacking" / "p8_folds.csv", encoding="utf-8-sig")
fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.2))
for ax, sub, pairs in zip(axes, "AB", ((("recipe P3 (A)", "Greedy + bias (phương án trước)", "#a0aec0"),
                                       ("stack_A", "Stacking A (được nhận)", C_A)),
                                      (("recipe P3 (B)", "Top-3 mean + bias (được nhận)", C_B),
                                       ("stack_B", "Stacking B (không nhận)", "#a0aec0")))):
    for sysname, lab, c in pairs:
        d = pf[(pf.subtask == sub) & (pf.system == sysname)].sort_values("fold")
        ax.plot(d.fold, d.macro_f1, marker="o", color=c, label=lab, lw=1.6)
    ax.set_xticks(range(5), [f"fold {i}" for i in range(5)])
    ax.set_title(f"Subtask {sub}: macro-F1 theo từng fold")
    ax.legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2)
    ax.grid(alpha=0.25)
save(fig, "fig_folds_stacking")

# ---------------------------------------------------------------- Hình 5: ví dụ end-to-end
EX = "training_EN_2987"
compsA = [("tfidf_comment", "TF-IDF (comment)"), ("tfidf_comment_title", "TF-IDF (comment + title)"),
          ("roberta_comment", "RoBERTa C0"), ("roberta_pair_title", "RoBERTa C1"),
          ("roberta_pair_title_desc", "RoBERTa C2"), ("roberta_concat_tdc", "RoBERTa C3"),
          ("twhate_comment", "Twitter-RoBERTa-hate"), ("mt_twhate_comment", "Multi-task"),
          ("mtcw_twhate_comment", "Multi-task + cw"), ("deberta_p7_comment", "DeBERTa-v3")]
pa = []
for c, lab in compsA:
    r = pd.read_csv(OOF / f"{c}_A.csv").set_index("StereoQueerEval_id").loc[EX]
    pa.append((lab, float(r.p_yes)))
selA = pd.read_csv(ROOT / "outputs" / "selection" / "selected_A.csv").set_index("StereoQueerEval_id").loc[EX]
pa.append(("STACKING (hệ thống A)", float(selA.p_yes)))

compsB = [("tfidf_comment", "TF-IDF (comment)"), ("roberta_comment", "RoBERTa C0"),
          ("twhate_comment", "Twitter-RoBERTa-hate"), ("deberta_p7_comment", "DeBERTa-v3 *"),
          ("mt_twhate_comment", "Multi-task *"), ("mtcw_twhate_comment", "Multi-task + cw *")]
pb = []
for c, lab in compsB:
    r = pd.read_csv(OOF / f"{c}_B.csv").set_index("StereoQueerEval_id").loc[EX]
    pb.append((lab, float(r.p_no), float(r.p_yes_implicit), float(r.p_yes_explicit)))
selB = pd.read_csv(ROOT / "outputs" / "selection" / "selected_B.csv").set_index("StereoQueerEval_id").loc[EX]
pb.append(("TB 3 mô hình * + bias\n(hệ thống B)", float(selB.p_no), float(selB.p_yes_implicit),
           float(selB.p_yes_explicit)))

fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.4), gridspec_kw={"width_ratios": [1, 1.1], "wspace": 0.55})
ax = axes[0]
ys = np.arange(len(pa))
vals = [p[1] for p in pa]
cols = [C_A if v >= 0.5 else "#cbd5e0" for v in vals]
cols[-1] = "#1a202c"
ax.barh(ys, vals, color=cols, height=0.62)
ax.axvline(0.5, color="#c53030", ls="--", lw=0.9)
for yi, v in zip(ys, vals):
    if v > 0.85:
        ax.text(v - 0.02, yi, vn(v, 3), va="center", ha="right", fontsize=8, color="white")
    else:
        ax.text(v + 0.02, yi, vn(v, 3), va="center", fontsize=8)
ax.set_yticks(ys, [p[0] for p in pa])
ax.invert_yaxis()
ax.set_xlim(0, 1.0)
ax.set_xlabel("P(stereotype = yes)")
ax.set_title("Subtask A (gold: yes)")
ax = axes[1]
ys = np.arange(len(pb))
left = np.zeros(len(pb))
for k, (name, c) in enumerate([("no", C_NO), ("yes_implicit", C_IM), ("yes_explicit", C_EX)]):
    v = np.array([p[k + 1] for p in pb])
    ax.barh(ys, v, left=left, color=c, height=0.62, label=name)
    for yi, (l, vv) in enumerate(zip(left, v)):
        if vv > 0.08:
            ax.text(l + vv / 2, yi, vn(vv, 2), ha="center", va="center", fontsize=7.6, color="white")
    left += v
ax.set_yticks(ys, [p[0] for p in pb])
ax.invert_yaxis()
ax.set_xlim(0, 1)
ax.set_xlabel("Xác suất từng lớp")
ax.set_title("Subtask B (gold: yes_implicit)")
ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.13), fontsize=8)
fig.suptitle("Bình luận training_EN_2987: “Yeah.. super fair to all those REAL women.”",
             fontsize=10.5, y=1.0)
save(fig, "fig_e2e_example")

# ---------------------------------------------------------------- Hình 6: diễn tập toàn quy trình
r1 = json.load(open(ROOT / "outputs" / "p82_rehearsal" / "report.json", encoding="utf-8"))
r2 = json.load(open(ROOT / "outputs" / "p82_rehearsal_v2" / "report.json", encoding="utf-8"))
cats = ["Hệ thống nộp\n(lượt 1: TB rồi áp)", "Hệ thống nộp\n(lượt 2: áp theo fold)",
        "Trung bình đều\n(lượt 2)", "OOF recipe\ntrên fold 0 (mốc)"]
A_vals = [r1["pseudo_test_scores"]["A"]["macro_f1"], r2["pseudo_test_scores"]["A"]["macro_f1"],
          r2["pseudo_test_variants"]["A"]["mean_components"], 0.7523]
B_vals = [r1["pseudo_test_scores"]["B"]["macro_f1"], r2["pseudo_test_scores"]["B"]["macro_f1"],
          r2["pseudo_test_variants"]["B"]["mean_components"], 0.6322]
fig, ax = plt.subplots(figsize=(8.6, 3.4))
x = np.arange(len(cats))
w = 0.36
for off, vals, c, lab in ((-w / 2, A_vals, C_A, "Subtask A"), (w / 2, B_vals, C_B, "Subtask B")):
    ax.bar(x + off, vals, w, color=c, label=lab)
    for xi, v in zip(x, vals):
        ax.text(xi + off, v + 0.006, vn(v), ha="center", fontsize=8)
ax.set_xticks(x, cats, fontsize=8.5)
ax.set_ylim(0.55, 0.80)
ax.set_ylabel("macro-F1 trên fold 0 giấu nhãn")
ax.set_title("Diễn tập toàn quy trình trên fold 0 (599 mẫu, nhiễu ≈ ±0,02)")
ax.legend(loc="upper right", ncol=2)
ax.grid(axis="y", alpha=0.25)
save(fig, "fig_rehearsal")

# ---------------------------------------------------------------- Hình 7: Qwen vs fine-tune trên fold 0
lc = pd.read_csv(RES / "llm_comparison_fold0.csv", encoding="utf-8-sig")
order = [("majority_comment", "Majority"), ("tfidf_comment", "TF-IDF + LR"),
         ("roberta_comment", "RoBERTa-base"), ("twhate_comment", "Twitter-RoBERTa-hate"),
         ("mt_twhate_comment", "Multi-task TwR-hate"), ("Qwen zero_shot", "Qwen2.5-7B zero-shot"),
         ("Qwen few_shot", "Qwen2.5-7B few-shot")]
fig, ax = plt.subplots(figsize=(9.5, 3.4))
x = np.arange(len(order))
for off, sub, c in ((-w / 2, "A", C_A), (w / 2, "B", C_B)):
    vals = [lc[(lc.system == s) & (lc.subtask == sub)].iloc[0].macro_f1 for s, _ in order]
    cc = [c] * 5 + ["#805ad5"] * 2 if sub == "A" else [c] * 5 + ["#b794f4"] * 2
    ax.bar(x + off, vals, w, color=cc, label=f"Subtask {sub}")
    for xi, v in zip(x, vals):
        ax.text(xi + off, v + 0.01, vn(v, 3), ha="center", fontsize=7.3)
ax.set_xticks(x, [o[1] for o in order], fontsize=8.2, rotation=12)
ax.set_ylim(0, 0.85)
ax.set_ylabel("macro-F1 (fold 0)")
ax.set_title("Fold 0: mô hình fine-tune (chỉ comment) và Qwen2.5 (title + desc + comment, màu tím)")
ax.legend(loc="upper left", ncol=2)
ax.grid(axis="y", alpha=0.25)
save(fig, "fig_qwen_fold0")

# ---------------------------------------------------------------- Hình 8: ablation ngữ cảnh (Δ so với C0)
ctx = [("C1: cặp\n(comment, title)", "pair_title"), ("C2: cặp\n(comment, title+desc)", "pair_title_desc"),
       ("C3: ghép thẳng\nt + d + c", "concat_tdc")]
fig, ax = plt.subplots(figsize=(7.6, 3.1))
x = np.arange(len(ctx))
for off, sub, c in ((-w / 2, "A", C_A), (w / 2, "B", C_B)):
    base = row(sub, "roberta-base", "comment", nb="03").macro_f1
    vals = [row(sub, "roberta-base", inp).macro_f1 - base for _, inp in ctx]
    ax.bar(x + off, vals, w, color=c, label=f"Subtask {sub}")
    for xi, v in zip(x, vals):
        ax.text(xi + off, v + (0.0015 if v >= 0 else -0.0035), ("+" if v > 0 else "") + vn(v),
                ha="center", fontsize=8)
ax.axhline(0, color="black", lw=0.8)
ax.set_xticks(x, [c[0] for c in ctx], fontsize=8.5)
ax.set_ylabel("Δ macro-F1 so với C0 (chỉ comment)")
ax.set_title("Thêm ngữ cảnh video vào RoBERTa-base: không cải thiện ổn định")
ax.legend(loc="lower left")
ax.grid(axis="y", alpha=0.25)
save(fig, "fig_context_delta")

print("XONG")
