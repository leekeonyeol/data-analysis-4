# =====================================================================
#  M14: 선택 모델에서 cycle 피처를 뺀 CV (같은 겹·SEED) — 누수 경보 확인용, fit만 읽음
# =====================================================================
# 판정: 기술점수 = 1 - RMSE/RMSE_Dummy. cycle을 빼서 기술점수가 절반 넘게 줄면 "누수 의심".
# 실행: python -W ignore -X utf8 cv_nocycle.py > cv_nocycle_output.txt
import json
import os

import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold

import common as cm
from cv import candidates

choice = json.load(open(os.path.join(cm.HERE, "cv_choice.json"), encoding="utf-8"))
res = pd.read_csv(os.path.join(cm.HERE, "cv_results.csv"))
tr, sensors = cm.load_train()
fit = tr[tr.part == "fit"].copy()
fit["row_id"] = fit.index
rows = []
for s in cm.SUBSETS:
    name = choice[s]["rul_model"]
    d = fit[fit.subset == s]
    cvs = []
    for itr, iva in GroupKFold(n_splits=5, shuffle=True, random_state=cm.SEED).split(d, groups=d.unit.values):
        dtr, dva = d.iloc[itr], d.iloc[iva]
        nrm = cm.fit_norm(dtr, sensors, s)
        Xa = cm.features(dtr, nrm).drop(columns="cycle")
        Xb = cm.features(dva, nrm).drop(columns="cycle")
        m = candidates(cm.SEED)[name].fit(Xa.values, np.minimum(dtr.loc[Xa.index, "rul"].values, cm.CAP))
        cut = cm.cut_rows(dva)
        cvs.append(cm.rmse(np.minimum(dva.loc[cut, "rul"].values, cm.CAP), np.clip(m.predict(Xb.loc[cut].values), 0, None)))
    r = res[res.subset == s].set_index("model")
    dummy, full = r.loc["dummy", "cv_rmse_mean"], r.loc[name, "cv_rmse_mean"]
    sk_full, sk_drop = 1 - full / dummy, 1 - np.mean(cvs) / dummy
    rows.append({"subset": s, "model": name + " (cycle 뺌)", "cv_rmse_mean": np.mean(cvs), "cv_rmse_std": np.std(cvs),
                 "cv_rmse_with_cycle": full, "skill_with": sk_full, "skill_without": sk_drop,
                 "누수 의심(기술점수 절반 넘게 감소)": sk_drop < 0.5 * sk_full})
out = pd.DataFrame(rows)
pd.set_option("display.width", 220)
print(out.round(3).to_string(index=False))
out.to_csv(os.path.join(cm.HERE, "cv_nocycle_results.csv"), index=False)
