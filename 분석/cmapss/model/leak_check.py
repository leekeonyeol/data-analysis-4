# =====================================================================
#  M13 누수 숫자 경보(EDA 칸): 피처 하나 vs rul, 서브셋 안 엔진 전부 묶은 |Spearman| >= 0.95
# =====================================================================
# fit 엔진만 읽는다(val·test 안 읽음). 피처는 모델과 같은 정의(common.features, fit 전체 정규화).
# 실행: python -W ignore -X utf8 leak_check.py > leak_check_output.txt
import pandas as pd

import common as cm

ALERT = 0.95
tr, sensors = cm.load_train()
fit = tr[tr.part == "fit"]
rows = []
for s in cm.SUBSETS:
    d = fit[fit.subset == s]
    nrm = cm.fit_norm(d, sensors, s)
    X = cm.features(d, nrm)
    y = d.loc[X.index, "rul"]
    for c in X.columns:
        rows.append({"subset": s, "feature": c, "abs_spearman_rul": abs(X[c].corr(y, method="spearman")),
                     "abs_spearman_capped": abs(X[c].corr(y.clip(upper=cm.CAP), method="spearman"))})
    # cycle은 엔진 하나 안에서는 rul과 정의상 -1 (확인용)
    one = d[d.unit == d.unit.iloc[0]]
    print(f"[{s}] 엔진 1대 안 Spearman(cycle, rul) = {one.cycle.corr(one.rul, method='spearman'):.3f} (정의상 -1)")
t = pd.DataFrame(rows)
t["경보"] = (t.abs_spearman_rul >= ALERT) | (t.abs_spearman_capped >= ALERT)
pd.set_option("display.width", 200)
print(f"\n서브셋별 |Spearman| 상위 5 (경보선 {ALERT}):")
for s in cm.SUBSETS:
    print(t[t.subset == s].sort_values("abs_spearman_capped", ascending=False).head(5).round(3).to_string(index=False))
print("\ncycle 피처:")
print(t[t.feature == "cycle"].round(3).to_string(index=False))
print("\n경보 걸린 피처:", t.loc[t["경보"], ["subset", "feature"]].values.tolist() or "없음")
t.to_csv("leak_check.csv", index=False)
