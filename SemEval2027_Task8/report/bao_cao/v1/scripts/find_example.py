import pandas as pd, sys
root = sys.argv[1]
A = ["deberta_p7_comment","mt_twhate_comment","mtcw_twhate_comment","roberta_comment","roberta_concat_tdc","roberta_pair_title","roberta_pair_title_desc","tfidf_comment","tfidf_comment_title","twhate_comment"]
B = ["deberta_p7_comment","mt_twhate_comment","mtcw_twhate_comment","tfidf_comment","roberta_comment","twhate_comment"]
s = pd.read_csv(root+"/report/phan_tich_65_mau/samples_65.csv")
ids = set(s.StereoQueerEval_id)
dfA = None
for m in A:
    d = pd.read_csv(f"{root}/outputs/oof/{m}_A.csv").set_index("StereoQueerEval_id")
    col = d["p_yes"].rename(m)
    dfA = col.to_frame() if dfA is None else dfA.join(col)
selA = pd.read_csv(root+"/outputs/selection/selected_A.csv").set_index("StereoQueerEval_id")
dfA = dfA.join(selA[["y_true","y_pred","p_yes"]].rename(columns={"p_yes":"stack"}))
selB = pd.read_csv(root+"/outputs/selection/selected_B.csv").set_index("StereoQueerEval_id")
out=[]
for i in sorted(ids):
    r = dfA.loc[i]
    pb = {}
    for m in B:
        d = pd.read_csv(f"{root}/outputs/oof/{m}_B.csv").set_index("StereoQueerEval_id").loc[i]
        pb[m] = d["y_pred"]
    sb = selB.loc[i]
    row = s[s.StereoQueerEval_id==i].iloc[0]
    print(i, "A gold",r.y_true,"pred",r.y_pred, "stack %.3f"%r.stack, "deb %.3f tf %.3f rob %.3f"%(r.deberta_p7_comment,r.tfidf_comment,r.roberta_comment),
          "| B gold",sb.y_true,"pred",sb.y_pred, pb["tfidf_comment"],pb["roberta_comment"],pb["deberta_p7_comment"], "|", str(row.comment)[:70])
