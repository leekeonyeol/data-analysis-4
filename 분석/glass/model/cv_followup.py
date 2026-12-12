# =====================================================================
#  cv.py 1회차 뒤 보충 (README Q9′·Q10′) — val·test 안 읽음
# =====================================================================
# (1) Q9′: permutation 컬럼 몫 > 50% 지점(0·1·13)에서 그 컬럼(피처 3개) 뺀 CV
# (2) Q10′: 오토인코더 표준편차 하한·z 자르기·표본 안 임계값으로 4겹 표시 비율 재계산
# 출력: cv_followup_output.txt(콘솔), cv_followup_results.csv(실험 기록표 추가 줄), cv_ae_results_v2.csv
# 실행: python -W ignore -X utf8 cv_followup.py > cv_followup_output.txt
import os

import numpy as np
import pandas as pd

from common import HERE, FIT_END, features, folds, label, load, mae, make_ae, n_out, run_flag
from common import recon_error
from cv import hgb
import json

DROP = {0: "FirstStage.CombinerOperation.Temperature1.U.Actual",
        1: "Machine3.ExitZoneTemperature.C.Actual",
        13: "Machine2.MaterialTemperature.U.Actual"}   # cv_output.txt permutation 절


def ae_scale(cur_tr):
    mu, sd = cur_tr.mean(), cur_tr.std(ddof=0)
    return mu, sd.where(sd >= 1e-6, 1.0)          # Q10′


def zs(cur, mu, sd):
    return ((cur - mu) / sd).clip(-10, 10).to_numpy()


def main():
    fv, main_in, _ = load()
    fit = fv.iloc[:FIT_END]
    X = features(fit, main_in)
    ch = json.load(open(os.path.join(HERE, "cv_choice.json"), encoding="utf-8"))["hgb"]
    rows = []
    for k, col in DROP.items():
        y = label(fit, k)
        keep = [c for c in X.columns if c.split("|")[0] != col]
        lr, leaf = ch[str(k)]["lr"], ch[str(k)]["leaf"]
        v = []
        for (i, a, b, c) in folds():
            tr = (fit.t < a) & y.notna()
            va = (fit.t >= b) & (fit.t < c) & y.notna()
            v.append(mae(y[va], hgb(lr, leaf).fit(X.loc[tr, keep], y[tr]).predict(X.loc[va, keep])))
        rows.append({"point": k, "model": f"hgb_sel-drop[{col}]", "cv_mae_mean": np.mean(v), "cv_mae_std": np.std(v),
                     **{f"fold{j + 1}": x for j, x in enumerate(v)}})
        print(f"지점 {k}: {col} 뺀 CV MAE {np.mean(v):.4f} ± {np.std(v):.4f} (겹 {np.round(v, 4).tolist()})")
    pd.DataFrame(rows).to_csv(os.path.join(HERE, "cv_followup_results.csv"), index=False)

    print("\nQ10′ 오토인코더·단순 규칙 표시 (겹 밖 검증 블록, 10초 연속)")
    out = []
    for (i, a, b, c) in folds():
        tr = (fit.t < a).to_numpy()
        va = ((fit.t >= b) & (fit.t < c)).to_numpy()
        cur = fit[main_in]
        mu, sd = ae_scale(cur[tr])
        Z = zs(cur, mu, sd)
        nm = tr & (fit.a4_normal == 1).to_numpy()
        ae = make_ae().fit(Z[nm], Z[nm])
        err = recon_error(ae, Z)
        thr = np.percentile(err[nm], 99)
        lo, hi = cur[tr].min(), cur[tr].max()
        nout = n_out(fit, main_in, lo, hi).to_numpy()
        af, rf = run_flag(err[va] > thr), run_flag(nout[va] >= 1)
        out.append({"fold": i, "rows": int(va.sum()), "threshold": thr, "train_over_rate": float((err[nm] > thr).mean()),
                    "ae_flag_rate": float(af.mean()), "rule_flag_rate": float(rf.mean()),
                    "both": float((af & rf).mean()), "ae_only": float((af & ~rf).mean()),
                    "median_n_out": float(np.median(nout[va]))})
    out = pd.DataFrame(out)
    print(out.round(4).to_string(index=False))
    out.to_csv(os.path.join(HERE, "cv_ae_results_v2.csv"), index=False)


if __name__ == "__main__":
    main()
