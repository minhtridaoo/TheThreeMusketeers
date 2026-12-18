# -*- coding: utf-8 -*-
"""Dựng slide thuyết trình đồ án CS221 (SemEval-2027 Task 8, Subtask A + B, tiếng Anh).

Chạy từ bất kỳ đâu:
    C:/Python314/python.exe -X utf8 report/slides/build_slides.py
Sinh ra (chỉ trong report/slides/):
    figs/*.png                    biểu đồ vẽ lại từ CSV/OOF + hình cắt từ confusion_best.png
    Slide_CS221.pptx              bản PowerPoint chỉnh sửa được (có speaker notes)
    KICH_BAN_THUYET_TRINH.md      kịch bản nói + canh giờ + câu hỏi phản biện
Xuất PDF: xem export_pdf.ps1 (PowerPoint COM).

Mọi con số đọc trực tiếp từ outputs/ (CSV/JSON/OOF) hoặc chép từ report/BAO_CAO_P5_NHAP.md
(ghi rõ ở cột "Nguồn" trong KICH_BAN_THUYET_TRINH.md). Script chỉ ĐỌC outputs/ và dữ liệu gốc.
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image
from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

HERE = Path(__file__).resolve().parent            # report/slides
ROOT = HERE.parents[1]                            # SemEval2027_Task8
FIGS = HERE / "figs"
FIGS.mkdir(exist_ok=True)
sys.dont_write_bytecode = True  # không ghi __pycache__ vào src/
sys.path.insert(0, str(ROOT / "src"))
from sqe.decision import apply_bias              # noqa: E402  (chỉ đọc, tái tạo bias)
from sqe.stacking import features, fit_predict   # noqa: E402  (chỉ đọc, tái tạo stacker)

OUT = ROOT / "outputs"

# ---------------------------------------------------------------- bảng màu / chữ
DARK = "0F2D5C"      # xanh navy: chữ đậm, thanh footer trái (phong cách slide UIT)
BLUE = "1755A6"      # xanh UIT: tiêu đề, nền slide chuyển phần
PRIMARY = "1755A6"   # tiêu đề card, header bảng
VIOLET = "3D78C4"    # xanh sáng: cột biểu đồ
TINT = "EAF1FA"      # nền card
TINT2 = "FDEEE4"     # nền card nhấn (cam rất nhạt)
ACCENT = "F26B21"    # cam UIT: nhấn hệ thống cuối, gạch chân tiêu đề
TEAL = "1F7A63"      # đúng
RED = "B23A2E"       # sai
TEXT = "1E2633"
MUTED = "5E6673"
GRAY = "B5BBC4"
WHITE = "FFFFFF"
HEAD_FONT = "Calibri"
BODY_FONT = "Calibri"
ASSETS = HERE / "assets"
LOGO20 = ASSETS / "logo20.png"          # logo 20 năm UIT (trích từ slide mẫu CS114)
EMBLEM = ASSETS / "emblem_color.png"    # biểu tượng UIT màu, nền trắng
EMBLEM_W = ASSETS / "emblem.png"        # biểu tượng UIT trắng, nền trong suốt
FOOT_TEXT = "SemEval-2027 Task 8 StereoQueerEval · CS221.R12 Xử lý ngôn ngữ tự nhiên"

W_IN, H_IN = 13.333, 7.5
MX = 0.6                     # lề trái/phải
CW = W_IN - 2 * MX           # bề rộng vùng nội dung


def rgb(h):
    return RGBColor.from_string(h)


def vn(x, nd=4):
    """Số kiểu Việt Nam: dấu phẩy thập phân."""
    return f"{x:.{nd}f}".replace(".", ",")


# ---------------------------------------------------------------- dữ liệu
recipe = json.load(open(OUT / "submissions/recipe.json", encoding="utf-8"))
val = pd.read_csv(OUT / "results/validated_results.csv")
p3 = pd.read_csv(OUT / "results/p3_strategies.csv")
p8 = pd.read_csv(OUT / "p8_stacking/p8_results.csv")
llm = pd.read_csv(OUT / "results/llm_comparison_fold0.csv")
reh = json.load(open(OUT / "p82_rehearsal_v2/report.json", encoding="utf-8"))


def vrow(model, inp, sub, experiment=None):
    q = (val.model == model) & (val.input == inp) & (val.subtask == sub) & (val.evaluation_scope == "cv5_video")
    if experiment is not None:
        q &= val.experiment == experiment
    r = val[q]
    assert len(r) >= 1, (model, inp, sub, experiment)
    r = r.iloc[0]
    return float(r.macro_f1), float(r.macro_f1_std)


SYS = {  # tên hiển thị -> (A, B) mỗi cái (mean, std)
    "Majority": (vrow("majority", "comment", "A"), vrow("majority", "comment", "B")),
    "TF-IDF + LR": (vrow("tfidf_lr", "comment", "A"), vrow("tfidf_lr", "comment", "B")),
    "RoBERTa-base": (vrow("roberta-base", "comment", "A"), vrow("roberta-base", "comment", "B")),
    "Twitter-RoBERTa-hate": (vrow("cardiffnlp/twitter-roberta-base-hate-latest", "comment", "A", "twhate_comment"),
                             vrow("cardiffnlp/twitter-roberta-base-hate-latest", "comment", "B", "twhate_comment")),
    "Multi-task A+B": (vrow("cardiffnlp/twitter-roberta-base-hate-latest", "comment", "A", "mt_twhate_comment"),
                       vrow("cardiffnlp/twitter-roberta-base-hate-latest", "comment", "B", "mt_twhate_comment")),
    "DeBERTa-v3-base": (vrow("microsoft/deberta-v3-base", "comment", "A"), vrow("microsoft/deberta-v3-base", "comment", "B")),
}
finA = val[(val.experiment == "selected_recipe") & (val.subtask == "A")].iloc[0]
finB = val[(val.experiment == "selected_recipe") & (val.subtask == "B")].iloc[0]
SYS["Hệ thống cuối"] = ((float(finA.macro_f1), float(finA.macro_f1_std)), (float(finB.macro_f1), float(finB.macro_f1_std)))
assert abs(SYS["Hệ thống cuối"][0][0] - recipe["A"]["development_macro_f1"]) < 1e-9
assert abs(SYS["Hệ thống cuối"][1][0] - recipe["B"]["development_macro_f1"]) < 1e-9


def p3v(sub, strat, col="macro_f1"):
    return float(p3[(p3.subtask == sub) & (p3.strategy == strat)].iloc[0][col])


def p8v(sub, name, col="macro_f1"):
    return p8[(p8.subtask == sub) & (p8["hệ thống"] == name)].iloc[0][col]


def llmv(system, sub, col="macro_f1"):
    return float(llm[(llm.system == system) & (llm.subtask == sub)].iloc[0][col])


# ---------------------------------------------------------------- ví dụ end-to-end (xác suất OOF thật)
EX_ID = "training_EN_2987"
A_NAMES = {
    "deberta_p7_comment": "DeBERTa-v3 (comment)",
    "mt_twhate_comment": "Multi-task Tw-RoBERTa-hate",
    "mtcw_twhate_comment": "Multi-task + class weight",
    "roberta_comment": "RoBERTa C0 (comment)",
    "roberta_concat_tdc": "RoBERTa C3 (title.desc.comment)",
    "roberta_pair_title": "RoBERTa C1 (comment, title)",
    "roberta_pair_title_desc": "RoBERTa C2 (comment, title+desc)",
    "tfidf_comment": "TF-IDF + LR (comment)",
    "tfidf_comment_title": "TF-IDF + LR (comment + title)",
    "twhate_comment": "Twitter-RoBERTa-hate (comment)",
}
compsA = list(recipe["A"]["components"])
dfsA = [pd.read_csv(OUT / f"oof/{c}_A.csv") for c in compsA]
ids = dfsA[0].StereoQueerEval_id
assert all((d.StereoQueerEval_id == ids).all() for d in dfsA)
ix = int(np.where(ids == EX_ID)[0][0])
ex_fold = int(dfsA[0].fold[ix])
XA = features([d[["p_no", "p_yes"]].to_numpy() for d in dfsA])
yA, fA = dfsA[0].y_true.to_numpy(), dfsA[0].fold.to_numpy()
P_stack, _ = fit_predict(XA[fA != ex_fold], yA[fA != ex_fold], XA[[ix]], ["no", "yes"])
ex_stack = float(P_stack[0, 1])
selA = pd.read_csv(OUT / "selection/selected_A.csv").set_index("StereoQueerEval_id").loc[EX_ID]
assert abs(selA.p_yes - ex_stack) < 1e-6, "Stacker tái tạo không khớp selected_A.csv"
ex_pA = {c: float(d.p_yes[ix]) for c, d in zip(compsA, dfsA)}
ex_meanA = float(np.mean(list(ex_pA.values())))

compsB = list(recipe["B"]["components"])
BL = ["p_no", "p_yes_implicit", "p_yes_explicit"]
ex_pB = {c: pd.read_csv(OUT / f"oof/{c}_B.csv").set_index("StereoQueerEval_id").loc[EX_ID, BL].to_numpy(float) for c in compsB}
ex_meanB = np.mean(list(ex_pB.values()), axis=0)
fd = json.load(open(OUT / "selection/fold_decisions.json", encoding="utf-8"))
ex_biasB = [e for e in fd["B"] if e["strategy"] == "top-3 mean + bias" and e["score_fold"] == ex_fold][0]["bias"]
ex_biasedB = apply_bias(ex_meanB[None], np.array(ex_biasB))[0]
selB = pd.read_csv(OUT / "selection/selected_B.csv").set_index("StereoQueerEval_id").loc[EX_ID]
assert np.allclose(selB[BL].to_numpy(float), ex_biasedB, atol=1e-6), "Bias tái tạo không khớp selected_B.csv"
ex_recipe_biasedB = apply_bias(ex_meanB[None], np.array(recipe["B"]["bias"]))[0]
gold = pd.read_csv(OUT / "oof/deberta_p7_comment_B.csv").set_index("StereoQueerEval_id").loc[EX_ID, "y_true"]
assert gold == "yes_implicit" and selA.y_true == "yes"

# ---------------------------------------------------------------- biểu đồ (matplotlib)
plt.rcParams.update({"font.family": "Calibri", "font.size": 16, "axes.edgecolor": "#9AA3AF",
                     "axes.labelcolor": "#" + TEXT, "xtick.color": "#" + MUTED, "ytick.color": "#" + TEXT,
                     "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 200})


def fig_results():
    names = list(SYS)
    colors = ["#" + GRAY, "#" + GRAY] + ["#" + VIOLET] * 4 + ["#" + ACCENT]
    fig, axes = plt.subplots(1, 2, figsize=(8.4, 5.0), sharey=True)
    for k, (ax, sub) in enumerate(zip(axes, "AB")):
        m = [SYS[n][k][0] for n in names]
        s = [SYS[n][k][1] for n in names]
        y = np.arange(len(names))[::-1]
        ax.barh(y, m, color=colors, height=0.66, xerr=s, error_kw={"ecolor": "#555", "elinewidth": 1.2, "capsize": 3})
        for yi, mi, si in zip(y, m, s):
            ax.text(mi + si + 0.012, yi, vn(mi), va="center", fontsize=15, color="#" + TEXT)
        ax.set_xlim(0, 0.98)
        ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8])
        ax.set_xticklabels(["0", "0,2", "0,4", "0,6", "0,8"])
        ax.set_title(f"Subtask {sub} · macro-F1", fontsize=17, color="#" + TEXT, loc="left", fontweight="bold")
        ax.grid(axis="x", color="#E3E8EF", linewidth=0.8)
        ax.set_axisbelow(True)
        ax.tick_params(axis="y", length=0)
    axes[0].set_yticks(np.arange(len(names))[::-1])
    axes[0].set_yticklabels(names, fontsize=16)
    fig.tight_layout()
    p = FIGS / "ketqua_macroF1_AB.png"
    fig.savefig(p, facecolor="white")
    plt.close(fig)
    return p


def fig_qwen():
    rows = [("TF-IDF + LR", "tfidf_comment"), ("RoBERTa-base", "roberta_comment"),
            ("Multi-task A+B", "mt_twhate_comment"), ("Qwen zero-shot", "Qwen zero_shot"), ("Qwen few-shot", "Qwen few_shot")]
    colors = ["#" + GRAY, "#" + VIOLET, "#" + VIOLET, "#" + ACCENT, "#" + ACCENT]
    fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.9), sharey=True)
    for ax, sub in zip(axes, "AB"):
        m = [llmv(s, sub) for _, s in rows]
        y = np.arange(len(rows))[::-1]
        ax.barh(y, m, color=colors, height=0.62)
        for yi, mi in zip(y, m):
            ax.text(mi + 0.012, yi, vn(mi), va="center", fontsize=15, color="#" + TEXT)
        ax.set_xlim(0, 0.95)
        ax.set_xticks([0, 0.4, 0.8])
        ax.set_xticklabels(["0", "0,4", "0,8"])
        ax.set_title(f"{sub} · macro-F1 (fold 0)", fontsize=16, loc="left", fontweight="bold", color="#" + TEXT)
        ax.grid(axis="x", color="#E3E8EF", linewidth=0.8)
        ax.set_axisbelow(True)
        ax.tick_params(axis="y", length=0)
    axes[0].set_yticks(np.arange(len(rows))[::-1])
    axes[0].set_yticklabels([r for r, _ in rows], fontsize=16)
    fig.tight_layout()
    p = FIGS / "qwen_fold0.png"
    fig.savefig(p, facecolor="white")
    plt.close(fig)
    return p


def fig_example_A():
    labels = [A_NAMES[c] for c in compsA] + ["Stacking (hồi quy logistic)"]
    vals = [ex_pA[c] for c in compsA] + [ex_stack]
    colors = ["#" + VIOLET if v >= 0.5 else "#" + GRAY for v in vals[:-1]] + ["#" + ACCENT]
    fig, ax = plt.subplots(figsize=(6.6, 4.55))
    y = np.arange(len(vals))[::-1].astype(float)
    y[-1] -= 0.35  # tách thanh stacking khỏi 10 thành phần
    ax.barh(y, vals, color=colors, height=0.68)
    for yi, v in zip(y, vals):
        ax.text(v + 0.015, yi, vn(v, 2), va="center", fontsize=14, color="#" + TEXT, bbox=dict(facecolor="white", edgecolor="none", pad=0.5), zorder=6)
    ax.axvline(0.5, color="#" + TEXT, linestyle="--", linewidth=1.1)
    ax.text(0.5, y[0] + 0.75, "ngưỡng 0,5", ha="center", fontsize=13, color="#" + MUTED, bbox=dict(facecolor="white", edgecolor="none", pad=1.5), zorder=6)
    ax.set_xlim(0, 1.12)
    ax.set_ylim(y[-1] - 0.6, y[0] + 1.1)
    ax.set_xticks([0, 0.5, 1])
    ax.set_xticklabels(["0", "0,5", "1"])
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=14)
    ax.get_yticklabels()[-1].set_fontweight("bold")
    ax.set_xlabel("P(stereotype = yes) – xác suất OOF", fontsize=14)
    ax.tick_params(axis="y", length=0)
    fig.tight_layout()
    p = FIGS / "vidu_endtoend_A.png"
    fig.savefig(p, facecolor="white")
    plt.close(fig)
    return p


def fig_confusion_crop():
    src = OUT / "error_analysis/p3/cb5eac3ee1b2/confusion_best.png"
    im = Image.open(src)
    w, h = im.size  # 2250 x 630: 3 panel; panel giữa = B số lượng
    crop = im.crop((int(w * 0.335), 0, int(w * 0.632), h))
    p = FIGS / "confusion_B_counts.png"
    crop.save(p)
    return p


F_RES, F_QWEN, F_EXA, F_CONF = fig_results(), fig_qwen(), fig_example_A(), fig_confusion_crop()
F_PIPE = ROOT / "report/figures/pipeline.png"
F_LABEL = OUT / "eda/figures/01_label_distribution_en.png"
F_AB = OUT / "eda/figures/03_AB_crosstab_en.png"
F_LOGODDS = OUT / "eda/figures/08_logodds_implicit_vs_explicit_en.png"
F_CTX = OUT / "results/context_ablation.png"

# ---------------------------------------------------------------- tiện ích pptx
prs = Presentation()
prs.slide_width, prs.slide_height = Inches(W_IN), Inches(H_IN)
LAYOUT = prs.slide_layouts[5]  # Title Only: giữ placeholder tiêu đề (outline, trợ năng)


def no_effects(shape):
    spPr = shape._element.spPr
    if spPr.find(qn("a:effectLst")) is None:
        etree.SubElement(spPr, qn("a:effectLst"))


def set_bullet(p, char="•", indent=0.28, color=PRIMARY):
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", str(int(Inches(indent))))
    pPr.set("indent", str(-int(Inches(indent))))
    for tag in ("a:buClr", "a:buFont", "a:buChar", "a:buNone"):
        for el in pPr.findall(qn(tag)):
            pPr.remove(el)
    buClr = etree.SubElement(pPr, qn("a:buClr"))
    etree.SubElement(buClr, qn("a:srgbClr")).set("val", color)
    etree.SubElement(pPr, qn("a:buFont")).set("typeface", "Arial")
    etree.SubElement(pPr, qn("a:buChar")).set("char", char)


def style_run(r, size=20, color=TEXT, bold=False, italic=False, font=BODY_FONT):
    r.font.size = Pt(size)
    r.font.color.rgb = rgb(color)
    r.font.bold = bold
    r.font.italic = italic
    r.font.name = font
    rPr = r._r.get_or_add_rPr()
    rPr.set("lang", "vi-VN")


def fill_tf(tf, paras, size=20, color=TEXT, bold=False, align=PP_ALIGN.LEFT, font=BODY_FONT,
            space_after=6, bullet=False, line_spacing=None):
    """paras: list; mỗi phần tử là str hoặc list[(text, dict)] hoặc dict{'runs':..., 'bullet':bool, 'size':..}."""
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    first = True
    for para in paras:
        opts = {}
        if isinstance(para, dict):
            opts = para
            runs = para["runs"]
        else:
            runs = para
        if isinstance(runs, str):
            runs = [(runs, {})]
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = opts.get("align", align)
        p.space_after = Pt(opts.get("space_after", space_after))
        if line_spacing:
            p.line_spacing = line_spacing
        for text, ro in runs:
            r = p.add_run()
            r.text = text
            style_run(r, size=ro.get("size", opts.get("size", size)), color=ro.get("color", opts.get("color", color)),
                      bold=ro.get("bold", opts.get("bold", bold)), italic=ro.get("italic", False),
                      font=ro.get("font", font))
        if opts.get("bullet", bullet):
            set_bullet(p)
    return tf


def tb(slide, x, y, w, h, paras, anchor=MSO_ANCHOR.TOP, margin=0.05, name=None, **kw):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        box.name = name
    tf = box.text_frame
    tf.vertical_anchor = anchor
    for side in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, side, Inches(margin))
    fill_tf(tf, paras, **kw)
    return box


def card(slide, x, y, w, h, fill=TINT, line=None, radius=0.06, name=None, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        s.name = name
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = radius
    s.fill.solid()
    s.fill.fore_color.rgb = rgb(fill)
    if line:
        s.line.color.rgb = rgb(line)
        s.line.width = Pt(1.25)
    else:
        s.line.fill.background()
    no_effects(s)
    s.text_frame.text = ""
    return s


def shape_text(s, paras, anchor=MSO_ANCHOR.MIDDLE, margin=0.12, **kw):
    tf = s.text_frame
    tf.vertical_anchor = anchor
    for side in ("margin_left", "margin_right"):
        setattr(tf, side, Inches(margin))
    tf.margin_top = tf.margin_bottom = Inches(0.04)
    fill_tf(tf, paras, **kw)
    return s


def pill(slide, x, y, text, fill=PRIMARY, color=WHITE, size=16, w=None, h=0.38):
    w = w or max(0.75, 0.2 + 0.105 * len(text) * size / 16)
    s = card(slide, x, y, w, h, fill=fill, radius=0.5)
    shape_text(s, [text], size=size, color=color, bold=True, align=PP_ALIGN.CENTER, margin=0.04, space_after=0)
    return s, w


def circle(slide, x, y, d, text, fill=PRIMARY, size=20):
    s = card(slide, x, y, d, d, fill=fill, shape=MSO_SHAPE.OVAL)
    shape_text(s, [text], size=size, color=WHITE, bold=True, align=PP_ALIGN.CENTER, margin=0, space_after=0)
    return s


def pic(slide, path, x, y, w=None, h=None, name=None):
    iw, ih = Image.open(path).size
    if w is not None and h is not None:  # fit vào hộp, căn giữa
        r = min(w / iw, h / ih)
        pw, ph = iw * r, ih * r
        x, y, w, h = x + (w - pw) / 2, y + (h - ph) / 2, pw, ph
    elif w is not None:
        h = w * ih / iw
    else:
        w = h * iw / ih
    p = slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        p.name = name
    return p, (x, y, w, h)


def table(slide, x, y, w, data, col_w, row_h=0.46, size=18, header_fill=PRIMARY, highlight=(), hl_fill=TINT2,
          align_right_from=1, bold_rows=(), name=None):
    rows, cols = len(data), len(data[0])
    gt = slide.shapes.add_table(rows, cols, Inches(x), Inches(y), Inches(w), Inches(row_h * rows))
    if name:
        gt.name = name
    t = gt.table
    tblPr = t._tbl.tblPr
    for attr in ("bandRow", "firstRow"):
        tblPr.set(attr, "0")
    for el in tblPr.findall(qn("a:tableStyleId")):
        tblPr.remove(el)
    for j, cw in enumerate(col_w):
        t.columns[j].width = Inches(cw)
    for i in range(rows):
        t.rows[i].height = Inches(row_h)
        for j in range(cols):
            c = t.cell(i, j)
            c.margin_left = c.margin_right = Inches(0.08)
            c.margin_top = c.margin_bottom = Inches(0.03)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.fill.solid()
            if i == 0:
                c.fill.fore_color.rgb = rgb(header_fill)
            elif i in highlight:
                c.fill.fore_color.rgb = rgb(hl_fill)
            else:
                c.fill.fore_color.rgb = rgb(WHITE if i % 2 else "F4F7FB")
            tcPr = c._tc.get_or_add_tcPr()
            for tag in reversed(("a:lnL", "a:lnR", "a:lnT", "a:lnB")):
                ln_ = etree.Element(qn(tag), w="9525")
                etree.SubElement(etree.SubElement(ln_, qn("a:solidFill")), qn("a:srgbClr")).set("val", "D3DCE8")
                tcPr.insert(0, ln_)
            val_ = data[i][j]
            runs = val_ if isinstance(val_, list) else [(str(val_), {})]
            tf = c.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.RIGHT if (j >= align_right_from and i > 0) else (PP_ALIGN.CENTER if i == 0 and j >= align_right_from else PP_ALIGN.LEFT)
            for text, ro in runs:
                r = p.add_run()
                r.text = text
                style_run(r, size=ro.get("size", size), color=WHITE if i == 0 else ro.get("color", TEXT),
                          bold=(i == 0) or (i in bold_rows) or ro.get("bold", False))
    return gt


def rect(slide, x, y, w, h, color):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = rgb(color)
    s.line.fill.background()
    no_effects(s)
    return s


SECTION = ""   # nhãn phần hiện tại (chữ cam nhỏ phía trên tiêu đề)


def header(slide, kicker=""):
    """Trang trí đầu slide theo mẫu UIT: thanh xanh trên cùng, tên trường + biểu tượng góc phải."""
    rect(slide, 0, 0, W_IN, 0.1, BLUE)
    tb(slide, W_IN - 5.15, 0.3, 3.85, 0.55, [
        {"runs": "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN", "space_after": 0},
        {"runs": "ĐẠI HỌC QUỐC GIA TP. HỒ CHÍ MINH", "space_after": 0},
    ], size=11, bold=True, color=MUTED, align=PP_ALIGN.RIGHT, margin=0, name="TenTruong")
    pic(slide, EMBLEM, W_IN - 1.25, 0.2, h=0.75, name="LogoUIT")
    if kicker:
        tb(slide, MX, 0.36, 7.5, 0.3, [kicker.upper()], size=13, bold=True, color=ACCENT, margin=0, name="NhanPhan")


def add_title(slide, text, dark=False, y=0.64, size=28):
    t = slide.shapes.title
    t.left, t.top, t.width, t.height = Inches(MX), Inches(y), Inches(8.3), Inches(0.62)
    tf = t.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
    tf.text = ""
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    r = p.add_run()
    r.text = text.upper()
    if len(text) > 36:
        size = min(size, 24)
    style_run(r, size=size, color=WHITE if dark else BLUE, bold=True, font=HEAD_FONT)
    rect(slide, MX, y + 0.68, 1.25, 0.05, ACCENT)
    return t


def footer(slide, n, dark=False):
    """Thanh footer 3 đoạn: navy | xanh (tên đề tài · môn) | cam (số trang)."""
    y, h = H_IN - 0.3, 0.3
    rect(slide, 0, y, 4.0, h, DARK)
    mid = rect(slide, 4.0, y, W_IN - 5.6, h, BLUE)
    rect(slide, W_IN - 1.6, y, 1.6, h, ACCENT)
    tb(slide, 4.0, y, W_IN - 5.6, h, [FOOT_TEXT], size=11, color=WHITE, align=PP_ALIGN.CENTER, margin=0,
       anchor=MSO_ANCHOR.MIDDLE, name="Footer")
    box = slide.shapes.add_textbox(Inches(W_IN - 1.6), Inches(y), Inches(1.6), Inches(h))
    box.name = "SlideNumber"
    tf = box.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    fld = etree.SubElement(p._p, qn("a:fld"))
    fld.set("id", "{B6F15528-21DE-4FAA-801E-634DDDAF4B2B}")
    fld.set("type", "slidenum")
    rPr = etree.SubElement(fld, qn("a:rPr"))
    rPr.set("lang", "vi-VN")
    rPr.set("sz", "1200")
    rPr.set("b", "1")
    sf = etree.SubElement(rPr, qn("a:solidFill"))
    etree.SubElement(sf, qn("a:srgbClr")).set("val", WHITE)
    etree.SubElement(rPr, qn("a:latin")).set("typeface", BODY_FONT)
    etree.SubElement(fld, qn("a:t")).text = str(n)


def bg(slide, color):
    f = slide.background.fill
    f.solid()
    f.fore_color.rgb = rgb(color)


SCRIPT = []  # (số, tiêu đề, người nói, giây, lời nói, nguồn số liệu)


def section_slide(num, title, subtitle, speaker, seconds=4):
    """Slide chuyển phần: nền xanh UIT, số thứ tự, gạch cam, tên phần, biểu tượng trắng."""
    global SECTION
    SECTION = title
    s = prs.slides.add_slide(LAYOUT)
    n = len(prs.slides)
    bg(s, BLUE)
    tb(s, MX + 0.05, 2.85, 4, 0.7, [f"{num:02d}"], size=32, bold=True, color=WHITE, margin=0, anchor=MSO_ANCHOR.BOTTOM)
    rect(s, MX + 0.05, 3.62, 1.85, 0.09, ACCENT)
    t = s.shapes.title
    t.left, t.top, t.width, t.height = Inches(MX + 0.05), Inches(3.9), Inches(10), Inches(0.8)
    tf = t.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
    tf.text = ""
    tf.paragraphs[0].alignment = PP_ALIGN.LEFT
    r = tf.paragraphs[0].add_run()
    r.text = title.upper()
    style_run(r, size=34, color=WHITE, bold=True, font=HEAD_FONT)
    tb(s, MX + 0.05, 4.75, 10, 0.45, [subtitle], size=18, color="D6E2F3", margin=0)
    pic(s, EMBLEM_W, W_IN - 1.95, H_IN - 1.75, h=1.25, name="LogoUIT")
    notes = f"Chuyển sang phần {num}: {title.lower()} ({subtitle.lower()})."
    s.notes_slide.notes_text_frame.text = f"[Người nói: {speaker} · khoảng {seconds} giây]\n" + notes
    SCRIPT.append((n, f"Phần {num:02d} – {title}", speaker, seconds, notes, "—"))
    return s


def new_slide(title, speaker, seconds, notes, sources, dark=False, title_size=32):
    s = prs.slides.add_slide(LAYOUT)
    n = len(prs.slides)
    if dark:
        bg(s, DARK)
    header(s, SECTION)
    add_title(s, title, dark=dark)
    footer(s, n, dark=dark)
    s.notes_slide.notes_text_frame.text = f"[Người nói: {speaker} · khoảng {seconds} giây]\n" + notes
    SCRIPT.append((n, title, speaker, seconds, notes, sources))
    return s


def src_line(slide, text, y=H_IN - 0.82, dark=False):
    tb(slide, MX, y, CW, 0.32, [text], size=12, color="CFC7DB" if dark else MUTED, margin=0, name="Nguon")


# =============================================================== SLIDE 1: Bìa (mẫu UIT)
s = prs.slides.add_slide(LAYOUT)
pic(s, LOGO20, 0.75, 0.5, h=1.45, name="LogoUIT20")
tb(s, W_IN - 6.1, 0.62, 5.45, 0.95, [
    {"runs": "ĐẠI HỌC QUỐC GIA TP. HỒ CHÍ MINH", "space_after": 1},
    {"runs": "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN", "space_after": 1},
    {"runs": "KHOA KHOA HỌC MÁY TÍNH", "space_after": 1},
], size=14, bold=True, color=MUTED, align=PP_ALIGN.RIGHT, margin=0)
tb(s, 0.75, 2.3, 10, 0.4, ["BÁO CÁO ĐỒ ÁN"], size=20, bold=True, color=ACCENT, margin=0)
t = s.shapes.title
t.left, t.top, t.width, t.height = Inches(0.75), Inches(2.72), Inches(W_IN - 1.5), Inches(1.2)
t.text_frame.word_wrap = True
t.text_frame.auto_size = MSO_AUTO_SIZE.NONE
t.text_frame.vertical_anchor = MSO_ANCHOR.TOP
t.text_frame.margin_left = t.text_frame.margin_right = t.text_frame.margin_top = Inches(0)
t.text_frame.text = ""
p = t.text_frame.paragraphs[0]
p.alignment = PP_ALIGN.LEFT
r = p.add_run()
r.text = "PHÁT HIỆN KHUÔN MẪU VÀ NGÔN TỪ THÙ GHÉT VỀ LGBTQIA+ TRONG BÌNH LUẬN YOUTUBE"
style_run(r, size=34, color=BLUE, bold=True, font=HEAD_FONT)
tb(s, 0.75, 3.98, W_IN - 1.5, 0.45, ["SemEval-2027 Task 8 StereoQueerEval · Subtask A (khuôn mẫu) và Subtask B (thù ghét) · tiếng Anh"],
   size=20, color=TEXT, margin=0)
tb(s, 0.75, 4.6, 8.5, 1.9, [
    {"runs": [("Giảng viên hướng dẫn", {"bold": True, "italic": False}), (": TS. Nguyễn Trọng Chỉnh", {})], "space_after": 2},
    {"runs": [("Sinh viên thực hiện", {"bold": True}), (":", {})], "space_after": 2},
    {"runs": "-   Đào Xuân Minh Trí – 24521826", "space_after": 1},
    {"runs": "-   Hoàng Minh Triết – 24521847", "space_after": 1},
    {"runs": "-   Phan Minh Trí – 24521843", "space_after": 1},
], size=18, color=DARK, margin=0)
tb(s, W_IN - 8.15, 6.12, 7.5, 0.3, ["Bài trình bày có trích bình luận xúc phạm (đã che một phần), chỉ nhằm mục đích phân tích."],
   size=12, color=MUTED, align=PP_ALIGN.RIGHT, margin=0)
rect(s, 0, H_IN - 0.98, W_IN, 0.08, ACCENT)
rect(s, 0, H_IN - 0.9, W_IN, 0.9, BLUE)
tb(s, 0.75, H_IN - 0.9, 5, 0.9, ["TP. Hồ Chí Minh, 01/2027"], size=16, color=WHITE, margin=0, anchor=MSO_ANCHOR.MIDDLE)
tb(s, W_IN - 6.75, H_IN - 0.9, 6.0, 0.9, ["CS221.R12 – Xử lý ngôn ngữ tự nhiên"], size=16, color=WHITE, margin=0,
   anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.RIGHT)
s.notes_slide.notes_text_frame.text = ("[Người nói: Đào Xuân Minh Trí · khoảng 35 giây]\n"
    "Kính chào thầy và các bạn. Nhóm em gồm Đào Xuân Minh Trí, Hoàng Minh Triết và Phan Minh Trí. Đề tài của nhóm là phát hiện khuôn mẫu "
    "và ngôn từ thù ghét nhắm vào cộng đồng LGBTQIA+ trong bình luận YouTube, theo SemEval-2027 Task 8 StereoQueerEval, "
    "làm Subtask A và B trên dữ liệu tiếng Anh. Em là Đào Xuân Minh Trí, sẽ trình bày bài toán và ngữ liệu; bạn Hoàng Minh Triết trình bày phương pháp; bạn Phan Minh Trí trình bày thực nghiệm, kết quả và kết luận. Xin lưu ý: một số ví dụ có từ ngữ xúc phạm, nhóm đã che một phần và chỉ trích để phân tích.")
SCRIPT.append((1, "Bìa", "Đào Xuân Minh Trí", 35, s.notes_slide.notes_text_frame.text.split("\n", 1)[1],
               "Tên nhóm, MSSV, GV, lớp: user cung cấp 18/12/2026"))

# =============================================================== Nội dung trình bày
AGENDA = [("GIỚI THIỆU BÀI TOÁN", "Bối cảnh, phát biểu bài toán, thách thức"),
          ("NGỮ LIỆU", "Thống kê, phân tích thủ công 65 mẫu, EDA"),
          ("PHƯƠNG PHÁP", "Thiết lập đánh giá, mô hình thành phần, kết hợp mô hình"),
          ("THỰC NGHIỆM VÀ KẾT QUẢ", "Kết quả, ngữ cảnh video, phân tích lỗi, diễn tập"),
          ("KẾT LUẬN", "Kết quả đạt được, hạn chế, hướng phát triển")]
s = new_slide("Nội dung trình bày", "Đào Xuân Minh Trí", 15,
    "Bài trình bày gồm năm phần: giới thiệu bài toán, ngữ liệu, phương pháp, thực nghiệm và kết quả, cuối cùng là kết luận.",
    "—")
for k, (h_, sub_) in enumerate(AGENDA):
    y_ = 1.55 + k * 0.98
    tb(s, MX + 0.05, y_, 0.7, 0.5, [f"{k + 1}."], size=24, bold=True, color=BLUE, margin=0)
    tb(s, MX + 0.75, y_, 9, 0.5, [h_], size=24, bold=True, color=DARK, margin=0)
    tb(s, MX + 0.75, y_ + 0.47, 9, 0.35, [sub_], size=15, color=MUTED, margin=0)

section_slide(1, "Giới thiệu bài toán", "Bối cảnh, phát biểu bài toán và thách thức", "Đào Xuân Minh Trí")
# =============================================================== SLIDE 2: Bối cảnh
s = new_slide("Bối cảnh và động lực", "Đào Xuân Minh Trí", 45,
    "Bình luận YouTube dưới các video về LGBTQIA+ chứa nhiều khuôn mẫu và lời thù ghét. Khó ở chỗ thù ghét thường không nói thẳng: "
    "mỉa mai, ẩn ý, hoặc phải đọc cùng tiêu đề video mới hiểu. Trên tập train tiếng Anh, 70,3% bình luận thù ghét không chứa từ chỉ "
    "danh tính như gay hay trans, nên lọc theo từ khoá là không đủ. SemEval-2027 Task 8 StereoQueerEval cung cấp dữ liệu và thước đo "
    "chung cho bài toán này, với bốn ngôn ngữ. Nhóm chọn tiếng Anh, làm Subtask A và B. Mục tiêu: xây hệ thống tốt nhất có thể, "
    "đánh giá trung thực trên các video chưa thấy, và sẵn sàng nộp Codabench.",
    "70,3%: eda_summary.json (pct_hateful_without_identity_term_en) qua BAO_CAO_P5_NHAP.md mục 2.4; 2.989/243: mục 2.1; 4 ngôn ngữ EN/IT/NL/FA: KE_HOACH mục 1")
rows = [
    ("1", "Khuôn mẫu và thù ghét về LGBTQIA+ phổ biến trong bình luận YouTube", "Kiểm duyệt cần công cụ tự động, phân biệt được mức độ"),
    ("2", "Thù ghét thường ngầm: mỉa mai, ẩn ý, cần ngữ cảnh video", "Lọc theo từ khoá danh tính bỏ sót phần lớn"),
    ("3", "SemEval-2027 Task 8 StereoQueerEval: dữ liệu + thước đo chung", "Nhóm làm tiếng Anh, Subtask A + B"),
]
for i, (num, head, sub) in enumerate(rows):
    y0 = 1.55 + i * 1.32
    circle(s, MX, y0 + 0.08, 0.62, num)
    tb(s, MX + 0.85, y0, 6.9, 1.2, [{"runs": head, "bold": True, "size": 21, "space_after": 4},
                                      {"runs": sub, "size": 19, "color": MUTED}], margin=0)
c = card(s, 8.85, 1.5, 3.88, 3.75, fill=TINT2)
tb(s, 9.05, 1.7, 3.5, 3.4, [
    {"runs": [("70,3%", {"size": 60, "bold": True, "color": ACCENT, "font": HEAD_FONT})], "space_after": 2},
    {"runs": "bình luận thù ghét (EN) không chứa từ chỉ danh tính", "size": 20, "space_after": 10},
    {"runs": "→ cần mô hình hiểu ngữ nghĩa, không chỉ bắt từ khoá", "size": 18, "color": MUTED},
], margin=0)
card(s, MX, 5.6, CW, 0.75, fill=TINT)
tb(s, MX + 0.25, 5.6, CW - 0.5, 0.75, [[("Mục tiêu: ", {"bold": True, "color": PRIMARY}),
    ("hệ thống A + B mạnh · đánh giá trung thực trên video chưa thấy · sẵn sàng nộp Codabench", {})]],
   size=19, anchor=MSO_ANCHOR.MIDDLE, margin=0)

# =============================================================== SLIDE 3: Bài toán
s = new_slide("Phát biểu bài toán", "Đào Xuân Minh Trí", 45,
    "Mỗi mẫu là bộ ba: tiêu đề video, mô tả video và bình luận; bình luận là đối tượng cần gán nhãn. Subtask A là phân loại nhị phân: "
    "bình luận có chứa khuôn mẫu hay không, khuôn mẫu là niềm tin khái quát, đơn giản hoá về một nhóm người. Subtask B có ba lớp: no là "
    "không thù ghét; yes_implicit là thù ghét gián tiếp, hàm ý hoặc mã hoá; yes_explicit là thù ghét trực tiếp, có lời miệt thị. "
    "Thước đo chính thức là macro-F1, nghĩa là mỗi lớp đóng góp như nhau, lớp hiếm implicit cũng quan trọng như lớp no. "
    "Ban tổ chức cho ba baseline: random, majority và Qwen2.5-7B zero-shot.",
    "Định nghĩa nhãn, macro-F1, baseline BTC: BAO_CAO_P5_NHAP.md mục 1.2–1.3 (Guidelines v1)")
c = card(s, MX, 1.5, 3.9, 3.75, fill=TINT)
tb(s, MX + 0.25, 1.62, 3.45, 3.5, [
    {"runs": "Đầu vào", "bold": True, "size": 22, "color": PRIMARY, "space_after": 10},
    {"runs": [("yt_title", {"bold": True}), (" – tiêu đề video", {})], "bullet": True},
    {"runs": [("yt_description", {"bold": True}), (" – mô tả", {})], "bullet": True},
    {"runs": [("yt_comment", {"bold": True}), (" – bình luận cần gán nhãn", {})], "bullet": True, "space_after": 16},
    {"runs": "Guideline: đọc bình luận cùng tiêu đề và mô tả video", "size": 18, "color": MUTED},
], size=19, margin=0)
arr = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(4.7), Inches(3.05), Inches(0.75), Inches(0.6))
arr.fill.solid(); arr.fill.fore_color.rgb = rgb(PRIMARY); arr.line.fill.background(); no_effects(arr)
c = card(s, 5.75, 1.5, 6.98, 1.7, fill=WHITE, line=VIOLET)
tb(s, 6.0, 1.6, 6.5, 1.5, [
    {"runs": [("Subtask A", {"bold": True, "color": PRIMARY}), (" – khuôn mẫu (stereotype)", {"bold": True})], "size": 21, "space_after": 6},
    {"runs": "Niềm tin khái quát, đơn giản hoá về một nhóm người", "size": 18, "color": MUTED},
], margin=0)
pill(s, 10.35, 2.62, "yes", fill=VIOLET, w=0.95)
pill(s, 11.45, 2.62, "no", fill=GRAY, color=TEXT, w=0.95)
c = card(s, 5.75, 3.45, 6.98, 1.8, fill=WHITE, line=ACCENT)
tb(s, 6.0, 3.55, 6.5, 1.0, [
    {"runs": [("Subtask B", {"bold": True, "color": PRIMARY}), (" – thù ghét (hate_speech)", {"bold": True})], "size": 21, "space_after": 6},
    {"runs": "Ngầm: hàm ý, mã hoá · Trực tiếp: miệt thị, xúc phạm", "size": 18, "color": MUTED},
], margin=0)
x0 = 6.0
for txt, f, col in (("no", GRAY, TEXT), ("yes_implicit", ACCENT, WHITE), ("yes_explicit", RED, WHITE)):
    _, w = pill(s, x0, 4.62, txt, fill=f, color=col)
    x0 += w + 0.2
card(s, MX, 5.6, CW, 0.75, fill=TINT)
tb(s, MX + 0.25, 5.6, CW - 0.5, 0.75, [[("Độ đo: ", {"bold": True, "color": PRIMARY}), ("macro-F1 (các lớp có trọng số như nhau)   ", {}),
    ("Baseline BTC: ", {"bold": True, "color": PRIMARY}), ("random, majority, Qwen2.5-7B zero-shot", {})]],
   size=19, anchor=MSO_ANCHOR.MIDDLE, margin=0)

# =============================================================== SLIDE 4: Thách thức
fi_lo = min(SYS[n][1][0] for n in ["RoBERTa-base"])
s = new_slide("Vì sao bài toán khó", "Đào Xuân Minh Trí", 50,
    "Có bốn khó khăn chính. Một, lớp implicit trên bề mặt rất giống lớp no: người viết dùng mỉa mai, dùng từ tích cực với nghĩa ngược lại; "
    "ở các mô hình transformer đơn, F1 của lớp implicit chỉ khoảng 0,42 đến 0,44. Hai, nhiều bình luận phải đọc cùng tiêu đề video: câu "
    "'Respect to Turkish police' nghe trung tính, nhưng dưới video cảnh sát giải tán diễu hành Pride thì là tán thành đàn áp, nên được "
    "gán implicit. Ba, thô tục không đồng nghĩa với thù ghét: chửi những người kỳ thị vẫn là no, phải xác định đúng đối tượng bị công kích. "
    "Bốn, nhãn phụ thuộc mạnh vào video: chỉ cần dùng tỉ lệ nhãn của các bình luận khác cùng video đã đạt macro-F1 A 0,615 và B 0,485, "
    "nên nếu chia dữ liệu ngẫu nhiên, điểm sẽ cao giả tạo.",
    "F1 implicit 0,42–0,44: BAO_CAO_P5_NHAP.md mục 5.1; ví dụ Turkish police: samples_65.csv #17 (training_EN_2457); homophobes: #9 (training_EN_0547); video-prior 0,615/0,485: mục 3.2")
items = [
    ("Implicit gần giống no", "Mỉa mai, từ tích cực bị đảo nghĩa; F1 implicit chỉ ≈ 0,42–0,44 ở các transformer"),
    ("Cần ngữ cảnh video", "“Respect to Turkish police.” dưới video cảnh sát giải tán diễu hành Pride → yes_implicit"),
    ("Thô tục ≠ thù ghét", "Chửi “homophobes” (người kỳ thị) vẫn là no → phải xác định đúng đích công kích"),
    ("Nhãn phụ thuộc video", "Chỉ dùng tỉ lệ nhãn cùng video đã đạt macro-F1 A 0,615 / B 0,485 → phải chia theo video"),
]
for k, (head, body) in enumerate(items):
    cx = MX + (k % 2) * (CW / 2 + 0.15)
    cy = 1.5 + (k // 2) * 2.05
    cw = CW / 2 - 0.15
    card(s, cx, cy, cw, 1.85, fill=TINT)
    circle(s, cx + 0.25, cy + 0.28, 0.55, str(k + 1), fill=ACCENT if k == 0 else PRIMARY)
    tb(s, cx + 1.0, cy + 0.22, cw - 1.2, 1.55, [{"runs": head, "bold": True, "size": 22, "space_after": 6},
                                                  {"runs": body, "size": 19}], margin=0)
card(s, MX, 5.75, CW, 0.62, fill=TINT2)
tb(s, MX + 0.25, 5.75, CW - 0.5, 0.62, [[("Hệ quả thiết kế: ", {"bold": True, "color": ACCENT}),
    ("macro-F1 · chia fold theo video · thử đưa ngữ cảnh · phân tích lỗi thủ công", {})]], size=19, anchor=MSO_ANCHOR.MIDDLE, margin=0)

section_slide(2, "Ngữ liệu", "Thống kê, phân tích thủ công 65 mẫu và EDA", "Đào Xuân Minh Trí")
# =============================================================== SLIDE 5: Ngữ liệu
s = new_slide("Ngữ liệu StereoQueerEval (tiếng Anh)", "Đào Xuân Minh Trí", 45,
    "Tập train tiếng Anh có 2.989 bình luận thuộc 243 video; trung vị mỗi video có 12 bình luận, mỗi bình luận dài khoảng 24 token. "
    "Tập test theo guideline có 743 mẫu, lấy từ các video khác. Về nhãn: Subtask A có 44,4% yes. Subtask B có 47,1% no, còn hai lớp thù "
    "ghét gần cân bằng: implicit 25,8% và explicit 27,1%. Dữ liệu không quá lệch, nhưng lớp implicit vừa ít hơn vừa khó hơn, "
    "nên dùng macro-F1 là hợp lý.",
    "2.989 / 243 / 12 / 24 token / 743: BAO_CAO_P5_NHAP.md mục 2.1 (eda_summary.json); phân phối nhãn: mục 2.2; hình outputs/eda/figures/01_label_distribution_en.png")
stats = [("2.989", "bình luận train"), ("243", "video"), ("12", "bình luận / video (trung vị)"), ("24", "token / bình luận (trung vị)")]
tw = (CW - 3 * 0.3) / 4
for k, (num, lab) in enumerate(stats):
    x = MX + k * (tw + 0.3)
    card(s, x, 1.45, tw, 1.55, fill=TINT)
    tb(s, x + 0.2, 1.5, tw - 0.4, 1.45, [{"runs": [(num, {"size": 40, "bold": True, "color": PRIMARY, "font": HEAD_FONT})], "space_after": 0},
                                         {"runs": lab, "size": 18, "color": MUTED}], margin=0, anchor=MSO_ANCHOR.MIDDLE)
pic(s, F_LABEL, MX, 3.2, w=CW, h=2.78)
src_line(s, "Test (theo guideline): 743 mẫu từ các video khác tập train · Nguồn: eda_summary.json, folds_en.csv", y=6.1)

# =============================================================== SLIDE 6: 65 mẫu
s65 = pd.read_csv(ROOT / "report/phan_tich_65_mau/samples_65.csv").set_index("stt")
s = new_slide("Phân tích ngữ liệu thủ công: 65 mẫu", "Đào Xuân Minh Trí", 60,
    "Nhóm đọc và ghi chú tay 65 mẫu, chọn có chủ đích theo sáu ô kết hợp nhãn A và B. Bốn ví dụ tiêu biểu: ví dụ thứ nhất có từ tục và chữ "
    "disgusting, nhưng đối tượng là những người kỳ thị, nội dung bênh vực người đồng tính, nên cả A và B đều là no. Ví dụ thứ hai nhắc lại "
    "khuôn mẫu 'song tính không có thật' để chế giễu nó, nên A là yes nhưng B là no. Ví dụ thứ ba chỉ có bốn từ khen cảnh sát, nhưng tiêu đề "
    "là cảnh sát giải tán diễu hành Pride, nên là implicit. Ví dụ thứ tư dùng slur trực tiếp, explicit rõ ràng. Tổng hợp: 31 trên 65 mẫu cần "
    "ngữ cảnh video mới gán nhãn chắc chắn. Vì chọn có chủ đích nên các tỉ lệ này chỉ mang tính minh hoạ.",
    "samples_65.csv: #9 training_EN_0547, #34 training_EN_0044, #17 training_EN_2457, #59 training_EN_0130; 31/65, 21+44: phan_tich_65_mau.tex mục 'Cách chọn 65 mẫu' và cột nguon")
ex = [
    (9, "“…You can't choose to be gay… F*ck all you disgusting homophobes.”", "Từ tục nhắm vào người kỳ thị, bênh vực người đồng tính"),
    (34, "“People: Bisexuality isn't real. Me: Well, I guess I'm a unicorn then”", "Nhắc lại khuôn mẫu để chế giễu nó; người viết là người song tính"),
    (17, "“Respect to Turkish police.”", "Video: cảnh sát giải tán diễu hành Pride → tán thành đàn áp"),
    (59, "“No f*g on woman sports 🎉”", "Slur trực tiếp + emoji ăn mừng"),
]
for k, (stt, quote, note) in enumerate(ex):
    r_ = s65.loc[stt]
    cx = MX + (k % 2) * (CW / 2 + 0.15)
    cy = 1.42 + (k // 2) * 2.2
    cw = CW / 2 - 0.15
    card(s, cx, cy, cw, 2.0, fill=TINT)
    x0 = cx + 0.22
    a_col = VIOLET if r_.stereotype == "yes" else GRAY
    _, w = pill(s, x0, cy + 0.16, f"A: {r_.stereotype}", fill=a_col, color=WHITE if r_.stereotype == "yes" else TEXT, size=16)
    bmap = {"no": (GRAY, TEXT), "yes_implicit": (ACCENT, WHITE), "yes_explicit": (RED, WHITE)}
    f_, c_ = bmap[r_.hate_speech]
    pill(s, x0 + w + 0.15, cy + 0.16, f"B: {r_.hate_speech}", fill=f_, color=c_, size=16)
    tb(s, cx + 0.22, cy + 0.62, cw - 0.44, 1.35, [{"runs": [(quote, {"italic": True})], "size": 19, "space_after": 6},
                                                  {"runs": note, "size": 18, "color": MUTED}], margin=0)
card(s, MX, 5.92, CW, 0.62, fill=TINT2)
tb(s, MX + 0.25, 5.92, CW - 0.5, 0.62, [[("31/65 mẫu cần ngữ cảnh video", {"bold": True, "color": ACCENT}),
    (" · chọn có chủ đích (21 từ phân tích lỗi + 44 mẫu mới), không đại diện thống kê · từ xúc phạm đã che một phần", {})]],
   size=17, anchor=MSO_ANCHOR.MIDDLE, margin=0)

# =============================================================== SLIDE 7: EDA
s = new_slide("EDA: quan hệ A × B và từ vựng phân biệt", "Hoàng Minh Triết", 50,
    "Hai nhãn liên quan chặt: hệ số Cramér's V giữa A và B là 0,528. Tỉ lệ bình luận có khuôn mẫu tăng dần theo mức thù ghét: 18,5% ở lớp no, "
    "53,9% ở implicit và 80,2% ở explicit. Nghĩa là tín hiệu khuôn mẫu giúp tách thù ghét khỏi không thù ghét, nhưng ít giúp tách implicit "
    "khỏi explicit. Biểu đồ bên phải là log-odds của từ: phía explicit có những từ miệt thị như disgusting, abomination; phía implicit lại là "
    "các từ rất bình thường như channel, of course, woke. Điều này giải thích vì sao mô hình dựa trên từ vựng khó nhận ra implicit.",
    "Cramér's V 0,528; 18,5/53,9/80,2%: BAO_CAO_P5_NHAP.md mục 2.3; hình 03_AB_crosstab_en.png, 08_logodds_implicit_vs_explicit_en.png")
pic(s, F_AB, MX, 1.45, w=6.15)
tb(s, MX, 4.05, 6.15, 2.2, [
    {"runs": [("Cramér's V(A, B) = 0,528", {"bold": True})], "bullet": True},
    {"runs": [("P(khuôn mẫu): no 18,5% · implicit 53,9% · explicit 80,2%", {})], "bullet": True},
    {"runs": [("→ A giúp tách hate khỏi no, ít giúp tách implicit khỏi explicit", {"color": PRIMARY, "bold": True})], "bullet": False},
], size=19, margin=0, space_after=8)
pic(s, F_LOGODDS, 7.05, 1.35, w=5.68, h=4.95)
src_line(s, "Phải: z-score log-odds của n-gram, implicit (cam) so với explicit (xanh) · Nguồn: outputs/eda/figures/")

section_slide(3, "Phương pháp", "Thiết lập đánh giá, mô hình thành phần và kết hợp mô hình", "Hoàng Minh Triết")
# =============================================================== SLIDE 8: Thiết lập đánh giá
s = new_slide("Thiết lập đánh giá: 5 fold theo video", "Hoàng Minh Triết", 55,
    "Vì test lấy từ các video khác, nhóm chia train thành 5 fold theo video: không video nào nằm ở hai fold, và tỉ lệ nhãn giữa các fold lệch "
    "không quá 0,0011. Bằng chứng cần chia theo video: với TF-IDF chỉ dùng tiêu đề và mô tả, chia ngẫu nhiên cho A 0,587, còn chia theo video "
    "chỉ 0,53; nghĩa là chia ngẫu nhiên làm điểm cao giả tạo. Nhóm báo cáo trung bình và độ lệch chuẩn của 5 fold. Mọi quyết định như chọn "
    "mô hình, trọng số, bias hay stacker đều học trên bốn fold rồi chấm trên fold còn lại, và phải qua quy tắc đặt trước: ensemble phải hơn "
    "mô hình đơn ít nhất 0,005; stacking phải hơn 0,005 và thắng cả 5 fold. Điểm này là điểm phát triển, không phải điểm test.",
    "Số video/fold 49/51/52/50/41, lệch 0,0011: BAO_CAO_P5_NHAP.md mục 2.5; rò rỉ 0,587/0,53/0,44/0,397: mục 3.2; quy tắc: mục 3.4–3.5, recipe.json selection_rule")
nv = [49, 51, 52, 50, 41]
bw = 1.05
for k in range(5):
    x = MX + k * (bw + 0.13)
    held = k == 2
    c = card(s, x, 1.5, bw, 1.25, fill=ACCENT if held else VIOLET, radius=0.1)
    shape_text(c, [{"runs": f"Fold {k}", "bold": True, "size": 19, "space_after": 0}, {"runs": f"{nv[k]} video", "size": 16}],
               color=WHITE, align=PP_ALIGN.CENTER, margin=0.02)
tb(s, MX, 2.85, 6.0, 0.4, [[("■ ", {"color": VIOLET}), ("fit (4 fold)   ", {}), ("■ ", {"color": ACCENT}), ("chấm (fold còn lại) → lặp 5 lần", {})]],
   size=17, margin=0)
table(s, MX, 3.45, 6.05, [
    ["TF-IDF + LR, chỉ title + desc", "Ngẫu nhiên", "Theo video"],
    ["Subtask A", "0,587", "0,530"],
    ["Subtask B", "0,440", "0,397"],
], col_w=[3.05, 1.5, 1.5], size=18)
tb(s, MX, 4.95, 6.05, 0.9, ["Chia ngẫu nhiên cho điểm cao giả tạo vì mô hình học thuộc ngữ cảnh của video"], size=18, color=MUTED, margin=0)
card(s, 7.05, 1.5, 5.68, 4.55, fill=TINT)
tb(s, 7.3, 1.62, 5.2, 4.35, [
    {"runs": "Quy tắc đặt trước", "bold": True, "size": 22, "color": PRIMARY, "space_after": 10},
    {"runs": "macro-F1, trung bình ± độ lệch chuẩn 5 fold, seed 42", "bullet": True},
    {"runs": "Chọn mô hình, trọng số, bias, stacker: fit trên 4 fold, chấm fold còn lại", "bullet": True},
    {"runs": [("Ensemble: nhận nếu hơn mô hình đơn ", {}), ("≥\u00a00,005", {"bold": True})], "bullet": True},
    {"runs": [("Stacking: ", {}), ("≥ 0,005 và thắng 5/5 fold", {"bold": True})], "bullet": True},
    {"runs": [("Điểm CV là ", {}), ("điểm phát triển", {"bold": True}), (", không phải điểm test", {})], "bullet": True},
], size=19, margin=0, space_after=8)

# =============================================================== SLIDE 9: Pipeline
s = new_slide("Tổng quan hệ thống", "Hoàng Minh Triết", 45,
    "Em xin trình bày phần phương pháp. Đây là toàn bộ pipeline. Dữ liệu được chia 5 fold theo video. Các mô hình thành phần, gồm TF-IDF, "
    "RoBERTa với bốn cách đưa ngữ cảnh, Twitter-RoBERTa-hate, mô hình đa nhiệm và DeBERTa-v3, đều được train theo 5 fold để có xác suất "
    "ngoài fold, gọi là OOF, và các file này được kiểm tra hợp lệ. Từ xác suất OOF, nhóm chọn cách kết hợp: A dùng stacking trên 10 mô hình, "
    "B lấy trung bình ba mô hình rồi cộng bias. Khi có test, mỗi thành phần dùng các mô hình fold, áp stacker hoặc bias cho từng fold rồi "
    "lấy trung bình, ghi ra file nộp Codabench. Qwen chỉ dùng để đối chiếu.",
    "Hình report/figures/pipeline.png; OOF 0,7587/0,6159: recipe.json")
pic(s, F_PIPE, MX, 1.4, w=CW)
steps = [("1", "Train 5 fold mỗi mô hình → xác suất OOF đã kiểm tra hợp lệ"),
         ("2", "Chọn cách kết hợp bằng quy tắc đặt trước (cross-fit)"),
         ("3", "Test: áp stacker / bias cho từng mô hình fold rồi lấy trung bình")]
sw = (CW - 2 * 0.3) / 3
for k, (n_, t_) in enumerate(steps):
    x = MX + k * (sw + 0.3)
    card(s, x, 5.3, sw, 1.15, fill=TINT)
    circle(s, x + 0.18, 5.55, 0.62, n_)
    tb(s, x + 0.95, 5.3, sw - 1.1, 1.15, [t_], size=18, anchor=MSO_ANCHOR.MIDDLE, margin=0)

# =============================================================== SLIDE 10: Mô hình nền
def ms(n, k):
    m, sd = SYS[n][k]
    return f"{vn(m)} ± {vn(sd)}"


s = new_slide("Các mô hình thành phần", "Hoàng Minh Triết", 55,
    "Bảng này là điểm CV 5 fold của các mô hình đơn, input chỉ là bình luận. TF-IDF kết hợp n-gram từ và ký tự với hồi quy logistic đạt A "
    "0,7002 và B 0,5249. Mọi transformer đều vượt TF-IDF rõ, nhất là ở B. Twitter-RoBERTa-hate được tiền huấn luyện trên tweet và dữ liệu hate. "
    "Mô hình đa nhiệm dùng chung encoder cho A và B, tăng B lên 0,6006. DeBERTa-v3 tốt nhất ở cả hai subtask: A 0,7404, B 0,6041. "
    "Một bài học kỹ thuật: lần đầu DeBERTa cho loss NaN từ epoch đầu; nguyên nhân là checkpoint lưu ở fp16 và bị train thẳng trên trọng số fp16. "
    "Nạp lại ở fp32 và thêm chuẩn hoá NFKC thì loss hữu hạn, giảm đều ở cả 10 lượt chạy.",
    "Toàn bộ điểm: outputs/results/validated_results.csv (BAO_CAO_P5_NHAP.md mục 5.1); lỗi NaN DeBERTa: mục 4.6")
data = [["Mô hình (input: comment)", "Điểm chính", "A macro-F1", "B macro-F1"],
        ["TF-IDF + LR", "n-gram từ 1–2 + ký tự 2–5", ms("TF-IDF + LR", 0), ms("TF-IDF + LR", 1)],
        ["RoBERTa-base", "fine-tune, len 128, 4 epoch", ms("RoBERTa-base", 0), ms("RoBERTa-base", 1)],
        ["Twitter-RoBERTa-hate", "tiền huấn luyện tweet + hate", ms("Twitter-RoBERTa-hate", 0), ms("Twitter-RoBERTa-hate", 1)],
        ["Multi-task A+B", "chung encoder, 2 đầu ra", ms("Multi-task A+B", 0), ms("Multi-task A+B", 1)],
        ["DeBERTa-v3-base", "nạp fp32 + chuẩn hoá NFKC", ms("DeBERTa-v3-base", 0), ms("DeBERTa-v3-base", 1)]]
table(s, MX, 1.45, CW, data, col_w=[3.3, 4.15, 2.3, 2.38], row_h=0.55, size=19, align_right_from=2, highlight=(5,), bold_rows=(5,))
card(s, MX, 5.0, CW, 1.3, fill=TINT)
circle(s, MX + 0.25, 5.33, 0.62, "!", fill=ACCENT)
tb(s, MX + 1.1, 5.0, CW - 1.35, 1.3, [
    {"runs": [("Bài học DeBERTa: ", {"bold": True, "color": PRIMARY}), ("checkpoint lưu fp16 → loss NaN từ epoch 1, dự đoán suy biến về majority", {})], "space_after": 4},
    {"runs": [("Sửa: ", {"bold": True, "color": PRIMARY}), ("nạp trọng số fp32 + NFKC → loss hữu hạn, giảm đều ở cả 10 lượt chạy", {})]},
], size=19, anchor=MSO_ANCHOR.MIDDLE, margin=0)

# =============================================================== SLIDE 11: Qwen
s = new_slide("LLM Qwen2.5-7B-Instruct: chỉ để đối chiếu", "Hoàng Minh Triết", 45,
    "Nhóm thử Qwen2.5-7B-Instruct, lượng tử hoá Q4, chạy cục bộ qua Ollama với temperature 0, theo hai kiểu zero-shot và few-shot, chỉ chấm "
    "trên fold 0 gồm 599 mẫu. Few-shot cải thiện rõ: B tăng từ 0,4612 lên 0,5187, F1 implicit tăng từ 0,1611 lên 0,3402. Nhưng Qwen few-shot vẫn "
    "thấp hơn cả TF-IDF trên cùng fold, và chỉ trả về nhãn chứ không có xác suất nên không đưa vào ensemble được. Vì vậy Qwen chỉ là thí nghiệm "
    "đối chiếu. Lưu ý so sánh không cùng điều kiện: Qwen được đọc cả tiêu đề, mô tả và bình luận, còn các mô hình khác chỉ đọc bình luận.",
    "outputs/results/llm_comparison_fold0.csv (BAO_CAO_P5_NHAP.md mục 5.7); cấu hình Qwen: mục 4.7")
pic(s, F_QWEN, MX, 1.45, w=7.2)
tb(s, 8.1, 1.5, 4.63, 4.4, [
    {"runs": "Zero/few-shot (A: 4, B: 6 ví dụ), temperature 0, Q4_K_M qua Ollama", "bullet": True},
    {"runs": [("Few-shot: B ", {}), (f"{vn(llmv('Qwen zero_shot', 'B'))} → {vn(llmv('Qwen few_shot', 'B'))}", {"bold": True})], "bullet": True},
    {"runs": [("F1 implicit ", {}), (f"{vn(llmv('Qwen zero_shot', 'B', 'f1_yes_implicit'))} → {vn(llmv('Qwen few_shot', 'B', 'f1_yes_implicit'))}", {"bold": True})], "bullet": True},
    {"runs": "Vẫn thấp hơn TF-IDF cùng fold; không có xác suất → không vào ensemble", "bullet": True},
], size=19, margin=0, space_after=10)
card(s, MX, 5.55, CW, 0.75, fill=TINT2)
tb(s, MX + 0.25, 5.55, CW - 0.5, 0.75, [[("Lưu ý: ", {"bold": True, "color": ACCENT}),
    ("chỉ fold 0 (599 mẫu); Qwen đọc title + desc + comment, các mô hình khác chỉ đọc comment", {})]],
   size=18, anchor=MSO_ANCHOR.MIDDLE, margin=0)

# =============================================================== SLIDE 12: Ensemble & stacking
gA_greedy = p3v("A", "greedy + bias")
gB_single, gB_top3 = p3v("B", "best single"), p3v("B", "top-3 mean + bias")
s = new_slide("Kết hợp mô hình: ensemble và stacking", "Hoàng Minh Triết", 55,
    "Từ xác suất OOF, nhóm thử sáu chiến lược ensemble và bốn biến thể stacking, tất cả chọn bằng cross-fit. Với A, phương án ensemble tốt nhất "
    "là greedy cộng bias, 0,7460. Stacking dùng logit của 10 mô hình làm đặc trưng, chuẩn hoá rồi cho vào hồi quy logistic, đạt 0,7587, hơn "
    "0,0127 và thắng cả 5 fold, nên được nhận theo quy tắc chặt. Với B, trung bình ba mô hình DeBERTa-v3 và hai mô hình đa nhiệm, sau đó cộng "
    "một vector bias vào log-xác suất từng lớp, đạt 0,6159, thắng mô hình đơn ở cả 5 fold. Lưu ý: mô hình đơn ở đây được chọn trên bốn fold rồi chấm fold còn lại, nên điểm 0,5897 thấp hơn điểm DeBERTa 0,6041 ở slide trước. Stacking cho B có điểm trung bình cao hơn, 0,6252, "
    "nhưng chỉ thắng 3/5 fold nên không nhận. Ý tưởng dùng xác suất A để hỗ trợ B cũng bị bác: 0,6172, thắng 2/5.",
    "outputs/results/p3_strategies.csv; outputs/p8_stacking/p8_results.csv; recipe.json (B.bias = [0; 0,2; 0,5]) — BAO_CAO_P5_NHAP.md mục 5.4–5.6")
cw2 = CW / 2 - 0.15
for k, (head, flow, lines) in enumerate([
    ("Subtask A – stacking 10 mô hình",
     "logit(p) của 10 mô hình → chuẩn hoá → hồi quy logistic (C = 1, balanced)",
     [[("Greedy + bias: ", {}), (vn(gA_greedy), {"bold": True})],
      [("Stacking: ", {}), (vn(p8v("A", "stack_A")), {"bold": True, "color": ACCENT}), (f"  (+{vn(p8v('A', 'stack_A', 'Δ so với P3'))}, thắng 5/5) ✓", {"color": TEAL, "bold": True})],
      [("A + xác suất B: ", {}), (vn(p8v("A", "stack_A+B")), {"bold": True}), ("  (4/5) ✗", {"color": RED, "bold": True})]]),
    ("Subtask B – trung bình 3 mô hình + bias",
     "DeBERTa-v3 + MT + MT-cw → trung bình → + bias [0; 0,2; 0,5] vào log p → argmax",
     [[("Mô hình đơn (chọn theo fold): ", {}), (vn(gB_single), {"bold": True})],
      [("Top-3 + bias: ", {}), (vn(gB_top3), {"bold": True, "color": ACCENT}), ("  (thắng 5/5) ✓", {"color": TEAL, "bold": True})],
      [("Stacking B: ", {}), (vn(p8v("B", "stack_B")), {"bold": True}), ("  (3/5) ✗", {"color": RED, "bold": True})],
      [("B + xác suất A: ", {}), (vn(p8v("B", "stack_B+A")), {"bold": True}), ("  (2/5) ✗", {"color": RED, "bold": True})]]),
]):
    x = MX + k * (cw2 + 0.3)
    card(s, x, 1.45, cw2, 4.0, fill=TINT)
    tb(s, x + 0.25, 1.55, cw2 - 0.5, 0.55, [head], size=22, bold=True, color=PRIMARY, margin=0)
    fb = card(s, x + 0.25, 2.2, cw2 - 0.5, 1.1, fill=WHITE, line=VIOLET)
    shape_text(fb, [flow], size=18, align=PP_ALIGN.LEFT, color=TEXT)
    tb(s, x + 0.25, 3.5, cw2 - 0.5, 1.9, [{"runs": l, "bullet": True} for l in lines], size=19, margin=0, space_after=8)
card(s, MX, 5.7, CW, 0.65, fill=TINT2)
tb(s, MX + 0.25, 5.7, CW - 0.5, 0.65, [[("Bias: ", {"bold": True, "color": ACCENT}),
    ("vector cộng vào log-xác suất từng lớp trước argmax, học trên 4 fold ngoài fold đang chấm", {})]],
   size=18, anchor=MSO_ANCHOR.MIDDLE, margin=0)

# =============================================================== SLIDE 13: Ví dụ end-to-end
lab3 = ["no", "implicit", "explicit"]
s = new_slide("Ví dụ: một bình luận đi qua hệ thống", "Phan Minh Trí", 65,
    "Thay cho demo, nhóm minh hoạ một bình luận thật trong tập train, mã training_EN_2987, dưới video về một cầu thủ bóng đá chuyển giới người "
    "Argentina: 'Yeah.. super fair to all those REAL women.' Nhãn gốc: A yes, B implicit, vì đây là mỉa mai và ngầm phủ nhận bản dạng giới. "
    f"Đây là xác suất OOF thật, tức mỗi mô hình dự đoán bình luận này khi chưa từng thấy fold {ex_fold} chứa nó. Ở A, các mô hình bất đồng mạnh: "
    f"DeBERTa {vn(ex_pA['deberta_p7_comment'], 2)}, nhưng Twitter-RoBERTa-hate chỉ {vn(ex_pA['twhate_comment'], 2)}. Stacker học trên bốn fold còn lại "
    f"cho {vn(ex_stack, 2)}, nên đoán yes, đúng. Ở B, ba mô hình đều nghiêng về implicit nhưng mô hình đa nhiệm gần như chia đôi; trung bình "
    f"cho implicit {vn(ex_meanB[1], 2)}, cộng bias học trên bốn fold kia vẫn giữ implicit, đúng. Nhóm đã tái tạo các con số này từ code và khớp "
    f"file OOF của hệ thống. Với bias cuối của recipe là 0; 0,2; 0,5, kết quả vẫn là implicit.",
    f"outputs/oof/*_A.csv, *_B.csv (dòng {EX_ID}); stacker tái tạo bằng src/sqe/stacking.py khớp selected_A.csv; bias fold {ex_fold} = {ex_biasB} từ selection/fold_decisions.json khớp selected_B.csv; samples_65.csv #47")
card(s, MX, 1.38, CW, 0.95, fill=TINT2)
tb(s, MX + 0.25, 1.38, 8.3, 0.95, [
    {"runs": [("“Yeah.. super fair to all those REAL women.”", {"italic": True, "bold": True})], "size": 22, "space_after": 0},
    {"runs": "Video: Argentina’s transgender soccer star · training_EN_2987", "size": 16, "color": MUTED},
], anchor=MSO_ANCHOR.MIDDLE, margin=0)
tb(s, 8.7, 1.38, 1.6, 0.95, ["Nhãn gốc:"], size=18, bold=True, anchor=MSO_ANCHOR.MIDDLE, margin=0, align=PP_ALIGN.RIGHT)
pill(s, 10.4, 1.66, "A: yes", fill=VIOLET, size=16, w=0.95)
pill(s, 11.45, 1.66, "B: implicit", fill=ACCENT, size=16, w=1.28)
pic(s, F_EXA, MX, 2.45, w=6.35, h=4.0)
tb(s, 7.15, 2.45, 5.58, 0.45, [[("Subtask B", {"bold": True, "color": PRIMARY}), ("  – xác suất OOF no / implicit / explicit", {"color": MUTED, "size": 17})]],
   size=20, margin=0)


def p3s(v):
    return [vn(x, 2) for x in v]


rowsB = [["Bước", "no", "implicit", "explicit"],
         ["DeBERTa-v3"] + p3s(ex_pB["deberta_p7_comment"]),
         ["Multi-task"] + [vn(x, 3) for x in ex_pB["mt_twhate_comment"]],
         ["Multi-task + cw"] + p3s(ex_pB["mtcw_twhate_comment"]),
         ["Trung bình 3 mô hình"] + p3s(ex_meanB),
         [f"+ bias [{'; '.join(('0' if b == 0 else vn(b, 1)) for b in ex_biasB)}]"] + p3s(ex_biasedB)]
gt = table(s, 7.15, 2.95, 5.58, rowsB, col_w=[2.55, 0.95, 1.08, 1.0], row_h=0.47, size=18, highlight=(5,), bold_rows=(5,))
for i in range(1, 6):  # tô đậm xác suất lớn nhất mỗi hàng
    vals_ = [float(rowsB[i][j].replace(",", ".")) for j in (1, 2, 3)]
    j = 1 + int(np.argmax(vals_))
    for r_ in gt.table.cell(i, j).text_frame.paragraphs[0].runs:
        r_.font.bold = True
        r_.font.color.rgb = rgb(ACCENT if i == 5 else PRIMARY)
tb(s, 7.15, 5.85, 5.58, 0.45, [[("→ Hệ thống: A = yes (", {}), (vn(ex_stack, 2), {"bold": True}), ("), B = yes_implicit ", {}), ("✓", {"bold": True, "color": TEAL})]],
   size=19, margin=0)
src_line(s, f"Xác suất OOF: mô hình chưa thấy fold {ex_fold}; stacker và bias học trên 4 fold còn lại (bias đóng băng [0; 0,2; 0,5] cũng cho implicit {vn(ex_recipe_biasedB[1], 2)}). Tái tạo bằng code dự án, khớp file OOF.", y=6.5)

section_slide(4, "Thực nghiệm và kết quả", "Kết quả, ngữ cảnh video, phân tích lỗi và diễn tập", "Phan Minh Trí")
# =============================================================== SLIDE 14: Kết quả
s = new_slide("Kết quả (CV 5 fold theo video)", "Phan Minh Trí", 50,
    "Biểu đồ tổng hợp macro-F1 của các hệ thống, thanh lỗi là độ lệch chuẩn giữa 5 fold. Từ majority đến TF-IDF rồi đến các transformer, điểm "
    "tăng đều, và hệ thống cuối, màu cam, cao nhất ở cả hai subtask: A 0,7587 với stacking 10 mô hình, B 0,6159 với trung bình ba mô hình cộng bias. "
    "So với DeBERTa đơn, hệ thống cuối tăng khoảng 0,018 ở A và 0,012 ở B. Lớp implicit vẫn là điểm yếu: F1 chỉ 0,4426. Xin nhấn mạnh đây là "
    "điểm phát triển trên tập train, không phải điểm test chính thức.",
    "validated_results.csv (các dòng cv5_video và selected_recipe); chênh so với DeBERTa (+0,018 / +0,012) tính từ cùng file; F1 implicit 0,4426: p3_strategies.csv / recipe B — BAO_CAO_P5_NHAP.md mục 5.1, 5.6")
pic(s, F_RES, MX, 1.35, w=8.3)
fA_, fB_ = SYS["Hệ thống cuối"]
tiles = [(f"{vn(fA_[0])}", f"A · stacking 10 mô hình", ACCENT, f" ± {vn(fA_[1])}"),
         (f"{vn(fB_[0])}", f"B · top-3 + bias", ACCENT, f" ± {vn(fB_[1])}"),
         (vn(p3v("B", "top-3 mean + bias", "f1_yes_implicit")), "F1 implicit – lớp khó nhất", RED, "")]
for k, (num, lab, col, pm) in enumerate(tiles):
    y = 1.45 + k * 1.55
    card(s, 9.2, y, 3.53, 1.38, fill=TINT)
    tb(s, 9.4, y + 0.05, 3.2, 1.28, [{"runs": [(num, {"size": 36, "bold": True, "color": col, "font": HEAD_FONT}), (pm, {"size": 18, "color": MUTED})], "space_after": 0},
                                     {"runs": lab, "size": 17, "color": TEXT}], margin=0, anchor=MSO_ANCHOR.MIDDLE)
src_line(s, "Điểm phát triển (OOF cross-fit trên train), không phải điểm test chính thức · thanh lỗi = độ lệch chuẩn 5 fold", y=6.35)

# =============================================================== SLIDE 15: Ngữ cảnh
d = lambda n_, k: SYS_CTX[n_][k] - SYS_CTX["C0"][k]  # noqa: E731
SYS_CTX = {"C0": (vrow("roberta-base", "comment", "A")[0], vrow("roberta-base", "comment", "B")[0]),
           "C1": (vrow("roberta-base", "pair_title", "A")[0], vrow("roberta-base", "pair_title", "B")[0]),
           "C2": (vrow("roberta-base", "pair_title_desc", "A")[0], vrow("roberta-base", "pair_title_desc", "B")[0]),
           "C3": (vrow("roberta-base", "concat_tdc", "A")[0], vrow("roberta-base", "concat_tdc", "B")[0])}


def sg(x):
    return ("+" if x > 0 else "−") + vn(abs(x))


s = new_slide("Ngữ cảnh video: chưa giúp ổn định", "Phan Minh Trí", 45,
    "Guideline nhấn mạnh ngữ cảnh video, nên nhóm thử bốn cách đưa vào RoBERTa: chỉ bình luận, cặp bình luận và tiêu đề, cặp bình luận với tiêu đề "
    "và mô tả, và ghép thẳng cả ba. Kết quả: không cách nào cải thiện ổn định. Ở A, C2 chỉ tăng 0,0014 và thắng 3/5 fold; ở B, mọi cách đều giảm, "
    "ghép thẳng giảm tới 0,035. Cắt cụt không giải thích được, vì C2 cắt bình luận ít hơn C0 mà vẫn giảm. Giả thuyết của nhóm: tiêu đề và mô tả "
    "dùng chung theo video, nên mô hình học tương quan riêng của từng video và không tổng quát sang video mới. Giả thuyết này chưa được kiểm chứng, "
    "và kết luận chỉ áp dụng cho các cách đã thử.",
    "validated_results.csv (roberta-base comment/pair_title/pair_title_desc/concat_tdc); cắt cụt 2,7%/4,5%, 3/5 fold: BAO_CAO_P5_NHAP.md mục 4.5, 5.2; hình context_ablation.png")
pic(s, F_CTX, MX, 1.35, w=8.4)
table(s, MX, 4.4, 8.4, [
    ["Cách đưa input (RoBERTa-base)", "Δ A so với C0", "Δ B so với C0"],
    ["C1: cặp (comment, title)", sg(d("C1", 0)), sg(d("C1", 1))],
    ["C2: cặp (comment, title + desc)", sg(d("C2", 0)), sg(d("C2", 1))],
    ["C3: ghép thẳng title. desc. comment", sg(d("C3", 0)), sg(d("C3", 1))],
], col_w=[4.4, 2.0, 2.0], row_h=0.46, size=18)
card(s, 9.3, 1.4, 3.43, 4.9, fill=TINT)
tb(s, 9.5, 1.5, 3.05, 4.7, [
    {"runs": "Nhận xét", "bold": True, "size": 22, "color": PRIMARY, "space_after": 8},
    {"runs": "Ở B, mọi cách thêm ngữ cảnh đều giảm điểm", "bullet": True},
    {"runs": "C2 cắt cụt ít hơn C0 (2,7% so với 4,5%) mà B vẫn giảm", "bullet": True},
    {"runs": "Giả thuyết: học tương quan riêng của video (chưa kiểm chứng)", "bullet": True},
], size=18, margin=0, space_after=8)

# =============================================================== SLIDE 16: Phân tích lỗi
s = new_slide("Phân tích lỗi: lớp implicit kẹt ở giữa", "Phan Minh Trí", 55,
    "Ma trận nhầm lẫn của hệ thống B trên toàn bộ OOF cho thấy lớp implicit chỉ đúng 320 trên 772 mẫu; số bị đoán thành no, 228, và thành "
    "explicit, 224, gần bằng nhau. Implicit kẹt ở giữa hai phía. Hai ví dụ: 'impeach' chỉ có một từ, đặt cạnh tiêu đề về ông Trump và lệnh cấm "
    "vận động viên chuyển giới thì đây là phản đối chính trị, nhãn no, nhưng hệ thống đoán explicit. Ví dụ thứ hai bề mặt tích cực, có emoji "
    "mỉm cười và lời cảm ơn, nhưng thật ra châm biếm rằng câu chuyện ủng hộ Pride đáng ghê tởm, nhãn implicit, hệ thống đoán no. Từ 30 mẫu phân "
    "tích lỗi, nhóm rút ra bốn nhóm nguyên nhân: ranh giới implicit, lệch đích công kích, thiếu ngữ cảnh, và mỉa mai hoặc trích dẫn.",
    "Ma trận: selection/selected_B.csv = confusion_best.png (BAO_CAO_P5_NHAP.md mục 6.2); ví dụ: samples_65.csv #1 training_EN_1250, #18 training_EN_2751, dự đoán từ selected_B.csv; 4 nhóm: mục 6.5")
pic(s, F_CONF, MX, 1.4, h=4.3)
tb(s, MX, 5.75, 4.6, 0.6, [[("Hàng: nhãn gốc · Cột: dự đoán (OOF 5 fold)", {})]], size=14, color=MUTED, margin=0)
card(s, 5.6, 1.4, 7.13, 1.2, fill=TINT2)
tb(s, 5.85, 1.4, 6.7, 1.2, [{"runs": [("320 / 772", {"size": 32, "bold": True, "color": ACCENT, "font": HEAD_FONT}),
    ("  mẫu implicit đoán đúng", {"size": 19})], "space_after": 0},
    {"runs": [("bị đoán nhầm: 228 → no · 224 → explicit", {"size": 18, "color": MUTED})]}], anchor=MSO_ANCHOR.MIDDLE, margin=0)
selBall = pd.read_csv(OUT / "selection/selected_B.csv").set_index("StereoQueerEval_id")
errs = [("training_EN_1250", "“impeach”", "Video: Trump và lệnh cấm VĐV chuyển giới · phản đối chính trị, không công kích LGBTQIA+"),
        ("training_EN_2751", "“😊 I felt unwell all morning, but after listening to Cody story, I vomited and felt remarkably better…”",
         "Bề mặt tích cực che giấu mỉa mai ghê tởm")]
short = {"no": "no", "yes_implicit": "implicit", "yes_explicit": "explicit"}
for k, (eid, q, note) in enumerate(errs):
    y = 2.75 + k * 1.58
    g_, p_ = selBall.loc[eid, "y_true"], selBall.loc[eid, "y_pred"]
    card(s, 5.6, y, 7.13, 1.45, fill=TINT)
    tb(s, 5.85, y + 0.08, 4.9, 1.3, [{"runs": [(q, {"italic": True})], "size": 18, "space_after": 4},
                                    {"runs": note, "size": 16, "color": MUTED}], margin=0)
    tb(s, 10.85, y + 0.1, 1.75, 1.25, [{"runs": [("gốc: ", {}), (short[g_], {"bold": True})], "space_after": 2},
                                       {"runs": [("dự đoán: ", {}), (short[p_], {"bold": True, "color": RED})]}],
       size=17, margin=0, anchor=MSO_ANCHOR.MIDDLE)
tb(s, 5.6, 5.95, 7.13, 0.5, [[("Nguyên nhân: ", {"bold": True, "color": PRIMARY}), ("ranh giới implicit · lệch đích · thiếu ngữ cảnh", {})]],
   size=18, margin=0)

# =============================================================== SLIDE 17: Diễn tập & Codabench
ps, pv = reh["pseudo_test_scores"], reh["pseudo_test_variants"]
fz = recipe["freeze"]["decisions"]
s = new_slide("Diễn tập toàn quy trình và nộp Codabench", "Phan Minh Trí", 55,
    "Trước khi có test, nhóm diễn tập toàn bộ quy trình suy luận: giấu nhãn fold 0, train lại 11 mô hình trên bốn fold còn lại trên Kaggle T4, "
    f"mất 158,3 phút. Hệ thống đạt A {vn(ps['A']['macro_f1'])} và B {vn(ps['B']['macro_f1'])}, sát mốc OOF trên cùng fold. Lần diễn tập đầu còn giúp "
    "phát hiện một lỗi lệch phân phối: stacker học trên xác suất của một mô hình nhưng lại áp lên xác suất đã trung bình; nhóm sửa bằng cách áp "
    "cho từng mô hình fold rồi mới trung bình. Quy tắc đặt trước: giữ phương án có tham số nếu không thua phương án trung bình đều quá 0,01. "
    f"A thua {vn(abs(fz['A']['margin']))}, B thua {vn(abs(fz['B']['margin']))}, đều trong ngưỡng, nên giữ và đóng băng recipe ngày 04/12/2026. "
    "Test phát hành 10/01/2027, kỳ đánh giá kết thúc 31/01/2027.",
    "outputs/p82_rehearsal_v2/report.json (pseudo_test_scores, pseudo_test_variants, minutes_total); recipe.json freeze; mốc OOF 0,7523/0,6322: BAO_CAO_P5_NHAP.md mục 7.3; lịch: KE_HOACH mục 1")
table(s, MX, 1.45, 7.1, [
    ["Fold 0 giấu nhãn (599 mẫu)", "A", "B"],
    ["Hệ thống nộp (áp theo fold)", vn(ps["A"]["macro_f1"]), vn(ps["B"]["macro_f1"])],
    ["Trung bình đều các thành phần", vn(pv["A"]["mean_components"]), vn(pv["B"]["mean_components"])],
    ["Mốc: OOF recipe trên cùng fold", "0,7523", "0,6322"],
], col_w=[4.3, 1.4, 1.4], row_h=0.5, size=18, highlight=(1,), bold_rows=(1,))
card(s, 8.0, 1.45, 4.73, 2.0, fill=TINT)
tb(s, 8.25, 1.52, 4.3, 1.9, [
    {"runs": "Quy tắc đặt trước (27/10)", "bold": True, "size": 20, "color": PRIMARY, "space_after": 4},
    {"runs": "Giữ nếu ≥ phương án đơn giản − 0,01", "size": 18, "space_after": 4},
    {"runs": [("A: ", {"bold": True}), (f"{sg(fz['A']['margin'])} → giữ stacking", {})], "size": 18, "space_after": 2},
    {"runs": [("B: ", {"bold": True}), (f"{sg(fz['B']['margin'])} → giữ bias", {})], "size": 18},
], margin=0)
tb(s, MX, 3.6, CW, 0.45, [[("Kaggle T4 · 11 mô hình · 158,3 phút · ", {}), ("phát hiện và sửa lỗi lệch phân phối", {"bold": True}),
    (" (áp theo từng mô hình fold)", {})]], size=18, margin=0)
tl = [("27/10/2026", "Diễn tập 1, sửa lỗi"), ("04/12/2026", "Diễn tập 2, đóng băng"), ("10/01/2027", "Phát hành test"),
      ("23/01/2027", "Nộp báo cáo môn"), ("31/01/2027", "Kết thúc đánh giá")]
ly = 4.75
ln = s.shapes.add_connector(1, Inches(MX + 1.0), Inches(ly), Inches(W_IN - MX - 1.0), Inches(ly))
ln.line.color.rgb = rgb(GRAY)
ln.line.width = Pt(2.5)
step = (CW - 2.0) / (len(tl) - 1)
for k, (dte, lab) in enumerate(tl):
    cx = MX + 1.0 + k * step
    done = k < 2
    circle(s, cx - 0.2, ly - 0.2, 0.4, "✓" if done else "", fill=TEAL if done else (ACCENT if k == 2 else VIOLET), size=14)
    tb(s, cx - 1.15, ly + 0.3, 2.3, 0.9, [{"runs": dte, "bold": True, "size": 18, "space_after": 0}, {"runs": lab, "size": 17, "color": MUTED}],
       align=PP_ALIGN.CENTER, margin=0)
tb(s, MX, 6.05, CW, 0.4, [[("Trạng thái nộp test: ", {"bold": True, "color": ACCENT}), ("[CẦN BỔ SUNG: cập nhật khi thuyết trình]", {})]],
   size=18, margin=0)

section_slide(5, "Kết luận", "Kết quả đạt được, hạn chế và hướng phát triển", "Phan Minh Trí")
# =============================================================== SLIDE 18: Kết luận
s = new_slide("Kết luận, hạn chế và hướng phát triển", "Phan Minh Trí", 45,
    "Tóm lại, nhóm đã xây dựng quy trình đánh giá chia theo video với quy tắc quyết định đặt trước; hệ thống cuối đạt macro-F1 phát triển A 0,7587 "
    "và B 0,6159; quy trình suy luận đã được diễn tập trọn vẹn và recipe đã đóng băng. Hạn chế: lớp implicit vẫn thấp, khoảng 0,44; chưa khai thác "
    "được ngữ cảnh video; chỉ dùng một seed và chưa có nested CV, nên điểm test có thể thấp hơn điểm CV khoảng 0,005 đến 0,015. Hướng phát triển: "
    "chạy nhiều seed để ước lượng nhiễu, thử late-fusion có cổng cho ngữ cảnh, đánh giá bằng nested CV và dùng LLM sinh lời giải thích. "
    "Phần tiếp theo là hỏi đáp.",
    "BAO_CAO_P5_NHAP.md mục 5.6, 7.3 (0,005–0,015), 8.1–8.2")
cols3 = [("Đạt được", TEAL, ["Đánh giá chia theo video, quy tắc đặt trước",
                             f"CV: A {vn(fA_[0])} · B {vn(fB_[0])}",
                             "Diễn tập trọn quy trình, recipe đã đóng băng"]),
         ("Hạn chế", ACCENT, ["F1 implicit chỉ ≈ 0,44",
                              "Chưa khai thác được ngữ cảnh video",
                              "Một seed, chưa nested CV; test có thể thấp hơn CV"]),
         ("Hướng phát triển", VIOLET, ["Nhiều seed để ước lượng nhiễu",
                                       "Late-fusion có cổng cho ngữ cảnh",
                                       "Nested CV; LLM sinh lời giải thích"])]
cw3 = (CW - 2 * 0.3) / 3
for k, (head, col, items_) in enumerate(cols3):
    x = MX + k * (cw3 + 0.3)
    card(s, x, 1.6, cw3, 4.2, fill=TINT)
    circle(s, x + 0.25, 1.82, 0.5, str(k + 1), fill=col, size=18)
    tb(s, x + 0.9, 1.78, cw3 - 1.1, 0.6, [head], size=22, bold=True, color=DARK, margin=0, anchor=MSO_ANCHOR.MIDDLE)
    tb(s, x + 0.25, 2.6, cw3 - 0.5, 3.0, [{"runs": it, "bullet": True} for it in items_], size=19, color=TEXT,
       margin=0, space_after=12)

# =============================================================== Cảm ơn
s = prs.slides.add_slide(LAYOUT)
bg(s, BLUE)
rect(s, MX + 0.05, 3.0, 1.85, 0.09, ACCENT)
t = s.shapes.title
t.left, t.top, t.width, t.height = Inches(MX + 0.05), Inches(3.25), Inches(11), Inches(0.9)
t.text_frame.margin_left = t.text_frame.margin_right = t.text_frame.margin_top = Inches(0)
t.text_frame.text = ""
t.text_frame.paragraphs[0].alignment = PP_ALIGN.LEFT
r = t.text_frame.paragraphs[0].add_run()
r.text = "CẢM ƠN THẦY VÀ CÁC BẠN ĐÃ LẮNG NGHE!"
style_run(r, size=36, color=WHITE, bold=True, font=HEAD_FONT)
tb(s, MX + 0.05, 4.2, 10, 0.5, ["Hỏi & đáp"], size=22, color="D6E2F3", margin=0)
pic(s, EMBLEM_W, W_IN - 1.95, H_IN - 1.75, h=1.25, name="LogoUIT")
s.notes_slide.notes_text_frame.text = "[Người nói: cả nhóm · khoảng 10 giây]\nNhóm em xin cảm ơn thầy và các bạn đã lắng nghe, rất mong nhận được câu hỏi và góp ý."
SCRIPT.append((len(prs.slides), "Cảm ơn – Hỏi & đáp", "cả nhóm", 10, "Nhóm em xin cảm ơn thầy và các bạn đã lắng nghe, rất mong nhận được câu hỏi và góp ý.", "—"))

# ---------------------------------------------------------------- lưu pptx
prs.core_properties.title = "Phát hiện khuôn mẫu và ngôn từ thù ghét về LGBTQIA+ – SemEval-2027 Task 8"
prs.core_properties.author = "Đào Xuân Minh Trí, Hoàng Minh Triết, Phan Minh Trí"
prs.core_properties.subject = "CS221 – Xử lý ngôn ngữ tự nhiên"
OUT_PPTX = HERE / "Slide_CS221.pptx"
prs.save(OUT_PPTX)

# ---------------------------------------------------------------- kịch bản
QA = [
    ("Vì sao chia fold theo video mà không chia ngẫu nhiên?",
     "Test lấy từ video khác train. Bình luận cùng video chung tiêu đề/mô tả nên chia ngẫu nhiên cho điểm cao giả tạo: TF-IDF chỉ dùng title + desc "
     "đạt A 0,587 khi chia ngẫu nhiên so với 0,53 khi chia theo video (B 0,44 so với 0,397). Chỉ dùng tỉ lệ nhãn cùng video đã đạt A 0,615 / B 0,485."),
    ("Điểm CV có bị lạc quan không?",
     "Có thể hơi lạc quan. Cross-fit chỉ áp ở tầng quyết định (chọn mô hình, trọng số, bias, stacker); mô hình nền và chiến lược cuối vẫn chọn trên "
     "chính các fold này, chưa phải nested CV. Vì vậy nhóm gọi là điểm phát triển, có diễn tập trên fold giấu nhãn, và dự kiến điểm test có thể thấp "
     "hơn khoảng 0,005–0,015."),
    ("Guideline nhấn mạnh ngữ cảnh, vì sao thêm title/description lại không giúp?",
     "Ba cách đưa ngữ cảnh vào RoBERTa đều làm giảm B (−0,0048; −0,0164; −0,0350). Không do cắt cụt (C2 cắt ít hơn C0). Giả thuyết: title/desc "
     "dùng chung theo video nên mô hình học tương quan riêng của video, không tổng quát sang video mới. Chưa kiểm chứng; hướng tiếp là late-fusion có cổng. "
     "Kết luận chỉ áp dụng cho các cách đã thử."),
    ("Vì sao không dùng LLM (Qwen) làm hệ thống chính?",
     "Trên fold 0, Qwen few-shot đạt A 0,6927 / B 0,5187, thấp hơn cả TF-IDF (0,7056 / 0,5245) và mô hình đa nhiệm (0,7431 / 0,6111). "
     "Qwen chỉ trả nhãn, không có xác suất nên không kết hợp được trong ensemble. Lưu ý so sánh khác điều kiện input và chỉ trên 599 mẫu."),
    ("Lớp implicit thấp nhất – nhóm đã thử gì, còn hướng nào?",
     "Đã thử multi-task A+B, class weight, bias theo lớp, stacking B và stacking dùng xác suất A cho B; không cách nào cải thiện ổn định "
     "(stack_B+A chỉ thắng 2/5 fold). Implicit lẫn đều với no (228) và explicit (224). Hướng tiếp: nhiều seed, late-fusion ngữ cảnh, "
     "dùng LLM sinh lời giải thích để fine-tune."),
    ("Trên diễn tập, stacking thua trung bình đều, sao vẫn giữ?",
     "Quy tắc đặt trước ngày 27/10 (trước khi có kết quả): giữ nếu không thua quá 0,01, vì một fold 599 mẫu có nhiễu khoảng ±0,02 và trên OOF 5 fold "
     "phương án có tham số nhỉnh hơn (A +0,0051; B +0,0014). Kết quả A −0,0071, B −0,0085 nằm trong ngưỡng nên giữ; nhóm ghi nhận điểm này là một hạn chế."),
    ("65 mẫu phân tích tay được chọn thế nào, có đại diện không?",
     "Chọn có chủ đích theo 6 ô A×B: 21 mẫu từ phân tích lỗi + 44 mẫu mới, ưu tiên mẫu minh hoạ hiện tượng (mỉa mai, slur, cần ngữ cảnh...). "
     "Không đại diện thống kê; tỉ lệ trong 65 mẫu chỉ mang tính minh hoạ."),
    ("Phân công công việc giữa hai thành viên?",
     "[CẦN BỔ SUNG: bảng phân công thực tế và % đóng góp]. Phân chia thuyết trình: Triết slide 1–8, 16, 18; Trí slide 9–15, 17."),
]


def mmss(sec):
    return f"{sec // 60}:{sec % 60:02d}"


lines = ["# Kịch bản thuyết trình – Slide_CS221 (không demo)", "",
         "Sinh tự động bởi `build_slides.py` (cùng nội dung speaker notes trong `Slide_CS221.pptx`). "
         "Mọi điểm là điểm phát triển (CV 5 fold theo video) hoặc điểm diễn tập trên fold giấu nhãn, **không phải điểm test chính thức**.", "",
         "## 1. Canh giờ", "", "| # | Slide | Người nói | Thời lượng | Mốc kết thúc |", "|---:|---|---|---:|---:|"]
acc = 0
for n_, t_, spk, sec, _, _ in SCRIPT:
    acc += sec
    lines.append(f"| {n_} | {t_} | {spk} | {sec} giây | {mmss(acc)} |")
SPK = ["Đào Xuân Minh Trí", "Hoàng Minh Triết", "Phan Minh Trí"]
per = {k: sum(x[3] for x in SCRIPT if x[2] == k) for k in SPK}
num = {x[1]: x[0] for x in SCRIPT}
first = {k: min(x[0] for x in SCRIPT if x[2] == k) for k in SPK}
last = {k: max(x[0] for x in SCRIPT if x[2] == k) for k in SPK}
lines += ["", f"Tổng: **{mmss(acc)}** — " + "; ".join(f"{k} slide {first[k]}–{last[k]} ({mmss(per[k])})" for k in SPK) + ".",
          "Nếu bị giới hạn 10 phút: bỏ slide " + ", ".join(str(num[x]) for x in ("EDA: quan hệ A × B và từ vựng phân biệt",
          "LLM Qwen2.5-7B-Instruct: chỉ để đối chiếu", "Ngữ cảnh video: chưa giúp ổn định")) + " (chuyển sang phần hỏi đáp) và nói ngắn slide "
          + ", ".join(str(num[x]) for x in ("Các mô hình thành phần", "Kết hợp mô hình: ensemble và stacking")) + ".", "",
          f"Chuyển lượt: cuối slide {last[SPK[0]]}, {SPK[0]} nói \"Phần tiếp theo xin mời bạn {SPK[1]}\"; "
          f"cuối slide {last[SPK[1]]}, {SPK[1]} nói \"Phần tiếp theo xin mời bạn {SPK[2]}\". Slide cuối: cả nhóm cùng trả lời câu hỏi.", "",
          "## 2. Lời nói theo slide", ""]
for n_, t_, spk, sec, notes_, srcs in SCRIPT:
    lines += [f"### Slide {n_} – {t_} ({spk}, ~{sec} giây)", "", notes_, "", f"*Nguồn số liệu:* {srcs}", ""]
lines += ["## 3. Câu hỏi phản biện và gợi ý trả lời", ""]
for i, (q, a) in enumerate(QA, 1):
    lines += [f"**{i}. {q}**", "", a, ""]
lines += ["## 4. Ghi chú trước khi thuyết trình", "",
          "- Điền các chỗ `[CẦN BỔ SUNG]`: trạng thái nộp test (slide 17), phân công (câu hỏi 8).",
          "- Nếu đã có điểm Codabench trước buổi thuyết trình: thêm vào slide 17 và ghi rõ là điểm test chính thức.",
          "- Slide 6, 13, 16 có trích bình luận xúc phạm (đã che một phần); nhắc lưu ý đạo đức ở slide 1.",
          "- Chạy lại: `C:/Python314/python.exe -X utf8 report/slides/build_slides.py` rồi `powershell -File report/slides/export_pdf.ps1`.", ""]
(HERE / "KICH_BAN_THUYET_TRINH.md").write_text("\n".join(lines), encoding="utf-8")
print("OK", OUT_PPTX, len(prs.slides), "slides; total", mmss(acc))
print("example", EX_ID, "fold", ex_fold, "stack", round(ex_stack, 4), "meanA", round(ex_meanA, 4), "B mean", np.round(ex_meanB, 4),
      "bias", ex_biasB, "biased", np.round(ex_biasedB, 4), "recipe-bias", np.round(ex_recipe_biasedB, 4))
