"""Trích số liệu THẬT cho ví dụ end-to-end (chỉ đọc OOF/selection; không train)."""
import json, sys, unicodedata
import numpy as np, pandas as pd
root = sys.argv[1]; ID = sys.argv[2] if len(sys.argv) > 2 else "training_EN_2987"
A = ["deberta_p7_comment","mt_twhate_comment","mtcw_twhate_comment","roberta_comment","roberta_pair_title",
     "roberta_pair_title_desc","roberta_concat_tdc","twhate_comment","tfidf_comment","tfidf_comment_title"]
B = ["tfidf_comment","roberta_comment","twhate_comment","deberta_p7_comment","mt_twhate_comment","mtcw_twhate_comment"]
res = {"id": ID, "A": {}, "B": {}}
for m in A:
    d = pd.read_csv(f"{root}/outputs/oof/{m}_A.csv").set_index("StereoQueerEval_id").loc[ID]
    p = float(d.p_yes); res["A"][m] = {"p_yes": p, "logit": float(np.log(max(p,1e-6)/max(1-p,1e-6))), "pred": d.y_pred, "fold": int(d.fold), "gold": d.y_true}
s = pd.read_csv(f"{root}/outputs/selection/selected_A.csv").set_index("StereoQueerEval_id").loc[ID]
res["A"]["STACK"] = {"p_yes": float(s.p_yes), "pred": s.y_pred}
res["A"]["mean10_p_yes"] = float(np.mean([res["A"][m]["p_yes"] for m in A]))
for m in B:
    d = pd.read_csv(f"{root}/outputs/oof/{m}_B.csv").set_index("StereoQueerEval_id").loc[ID]
    res["B"][m] = {"p": [float(d.p_no), float(d.p_yes_implicit), float(d.p_yes_explicit)], "pred": d.y_pred, "gold": d.y_true}
top3 = ["deberta_p7_comment","mt_twhate_comment","mtcw_twhate_comment"]
mean = np.mean([res["B"][m]["p"] for m in top3], 0); mean = mean/mean.sum()
res["B"]["mean_top3"] = mean.tolist()
fold = res["A"]["deberta_p7_comment"]["fold"]
dec = json.load(open(f"{root}/outputs/selection/fold_decisions.json", encoding="utf-8"))
recB = [r for r in dec["B"] if r["strategy"] == "top-3 mean + bias" and r["score_fold"] == fold]
res["B"]["fold_decision"] = recB
for r in recB:
    b = np.array(r["bias"]); Z = np.log(np.clip(mean,1e-9,1)) + b
    P = np.exp(Z - Z.max()); P /= P.sum()
    res["B"]["logp"] = np.log(mean).tolist(); res["B"]["logp_plus_bias"] = Z.tolist(); res["B"]["after_bias"] = P.tolist()
sb = pd.read_csv(f"{root}/outputs/selection/selected_B.csv").set_index("StereoQueerEval_id").loc[ID]
res["B"]["SELECTED"] = {"p": [float(sb.p_no), float(sb.p_yes_implicit), float(sb.p_yes_explicit)], "pred": sb.y_pred}
# tokenization (chỉ tokenizer, offline)
df = pd.read_csv(r"D:/MINHTRIHOCCODE/HOCKI5/CS221/Đồ án/StereoQueerEval_SemEval-2027/StereoQueerEval_training/StereoQueerEval_EN_training.tsv", sep="\t", dtype=str, keep_default_na=False)
row = df.set_index("StereoQueerEval_id").loc[ID]
res["comment"] = row.yt_comment; res["title"] = row.yt_title; res["desc_head"] = row.yt_description[:300]
try:
    from transformers import AutoTokenizer
    for name in ["roberta-base", "microsoft/deberta-v3-base"]:
        tok = AutoTokenizer.from_pretrained(name, local_files_only=True)
        txt = unicodedata.normalize("NFKC", row.yt_comment) if "deberta" in name else row.yt_comment
        res["tok_"+name] = tok.convert_ids_to_tokens(tok(txt)["input_ids"])
except Exception as e:
    res["tok_error"] = repr(e)
from sklearn.feature_extraction.text import TfidfVectorizer
res["word_ngrams"] = TfidfVectorizer(analyzer="word", ngram_range=(1,2)).build_analyzer()(row.yt_comment)
res["char_ngrams_count"] = len(TfidfVectorizer(analyzer="char", ngram_range=(2,5)).build_analyzer()(row.yt_comment))
res["char_ngrams_head"] = TfidfVectorizer(analyzer="char", ngram_range=(2,5)).build_analyzer()(row.yt_comment)[:12]
print(json.dumps(res, ensure_ascii=False, indent=1))
