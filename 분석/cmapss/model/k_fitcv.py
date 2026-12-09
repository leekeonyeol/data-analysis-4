# =====================================================================
#  모델링 비판 반영 K1·K2 (fit 567대 안, cv.py와 같은 겹·컷·SEED) — val·test 안 읽음
# =====================================================================
# 결정 근거: ../README.md "결정 기록 (모델링 비판 반영)" K1·K2 (14:51, 이 코드 실행 전)
# K2(a) 선택 HGB vs Ridge 겹 밖 컷 예측 -> 엔진 단위 부트스트랩 1,000회로 (HGB - Ridge) RMSE 차이 95% 구간
# K2(b) cycle 하나만 넣은 HGB(선택 설정 그대로) -> 실험 기록표 진단 한 줄
# K1   AE(N=3)·기준 IQR3x3의 엔진별 리드타임 -> 놓침 포함(놓침=0)·제외 중앙값
# 출력: k_fitcv_output.txt(콘솔), k_fitcv_results.csv, k_fitcv_cut_preds.csv, k_fitcv_leads.csv
# 실행: python -W ignore -X utf8 k_fitcv.py > k_fitcv_output.txt
import json
import os
import time

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.model_selection import GroupKFold

import common as cm
from cv import candidates

SEED = cm.SEED
B = 1000


def boot_diff(cp):
    """엔진 단위 재표본(엔진의 5컷 묶음) -> (HGB RMSE - Ridge RMSE) 분포."""
    rng = np.random.default_rng(SEED)
    g = {u: x for u, x in cp.groupby("unit")}
    units = np.array(list(g))
    out = []
    for _ in range(B):
        d = pd.concat([g[u] for u in rng.choice(units, len(units), replace=True)])
        y = np.minimum(d.rul_true, cm.CAP)
        out.append(cm.rmse(y, d.p_hgb) - cm.rmse(y, d.p_ridge))
    return np.array(out)


def main():
    t0 = time.time()
    choice = json.load(open(os.path.join(cm.HERE, "cv_choice.json"), encoding="utf-8"))
    ref = pd.read_csv(os.path.join(cm.HERE, "cv_results.csv"))
    tr, sensors = cm.load_train()
    fit = tr[tr.part == "fit"].copy()
    fit["row_id"] = fit.index
    assert set(fit.part) == {"fit"}
    print("fit 행", len(fit), "/ 엔진", fit.groupby(["subset", "unit"]).ngroups, "(val·test 안 읽음)")
    rows, cps, leads = [], [], []
    for s in cm.SUBSETS:
        d = fit[fit.subset == s].copy()
        best = choice[s]["rul_model"]
        gkf = GroupKFold(n_splits=5, shuffle=True, random_state=SEED)
        fold = {"hgb": [], "ridge": [], "hgb_cycle_only": []}
        for k, (itr, iva) in enumerate(gkf.split(d, groups=d.unit.values)):
            dtr, dva = d.iloc[itr], d.iloc[iva]
            assert not set(dtr.unit) & set(dva.unit)
            nrm = cm.fit_norm(dtr, sensors, s)
            Xtr, Xva = cm.features(dtr, nrm), cm.features(dva, nrm)
            ytr = np.minimum(dtr.loc[Xtr.index, "rul"].values, cm.CAP)
            cut = cm.cut_rows(dva)
            c = candidates(SEED)
            p = {}
            for name, mdl, cols in [("hgb", c[best], Xtr.columns), ("ridge", c["ridge"], Xtr.columns),
                                    ("hgb_cycle_only", clone(c[best]), ["cycle"])]:
                mdl.fit(Xtr[cols].values, ytr)
                p[name] = np.clip(mdl.predict(Xva.loc[cut, cols].values), 0, None)  # cv.py와 같은 처리
                fold[name].append(cm.rul_metrics(d.loc[cut, "rul"].values, p[name]))
            cps.append(pd.DataFrame({"subset": s, "fold": k, "unit": d.loc[cut, "unit"].values,
                                     "cycle": d.loc[cut, "cycle"].values, "rul_true": d.loc[cut, "rul"].values,
                                     "p_hgb": p["hgb"], "p_ridge": p["ridge"], "p_cycle_only": p["hgb_cycle_only"]}))
            # ---- K1: cv.py (B)와 같은 AE 학습·임계값, N=3만
            Z = cm.zscore(dtr, nrm)
            normal = dtr.cycle <= cm.EARLY
            dn = dtr[normal]
            oof = []
            for jtr, jva in GroupKFold(n_splits=3, shuffle=True, random_state=SEED).split(dn, groups=dn.unit.values):
                ae_i = cm.make_ae(SEED).fit(Z.loc[dn.index[jtr]].values, Z.loc[dn.index[jtr]].values)
                oof.append(cm.recon_error(ae_i, Z.loc[dn.index[jva]].values))
            thr = np.percentile(np.concatenate(oof), 99)
            ae = cm.make_ae(SEED).fit(Z[normal].values, Z[normal].values)
            err = pd.Series(cm.recon_error(ae, cm.zscore(dva, nrm).values), index=dva.index)
            la = cm.first_alarm_rul(dva, err > thr, 3)
            lb = cm.first_alarm_rul(dva, cm.iqr_flag(dva, nrm), 3)
            leads.append(pd.DataFrame({"subset": s, "fold": k, "unit": la.index, "lead_ae": la.values,
                                       "lead_base": lb.reindex(la.index).values}))
        for name, lst in fold.items():
            r = [m["rmse"] for m in lst]
            rows.append({"subset": s, "model": name if name != "hgb" else best, "cv_rmse_mean": np.mean(r),
                         "cv_rmse_std": np.std(r), "cv_rmse_uncapped": np.mean([m["rmse_uncapped"] for m in lst]),
                         "cv_nasa_mean": np.mean([m["nasa"] for m in lst])})
        print(f"[{s}] 완료 {time.time() - t0:.0f}s")

    res = pd.DataFrame(rows)
    # 자체 점검: cv.py와 같은 겹·컷이면 HGB·Ridge CV RMSE가 cv_results.csv와 같아야 함
    chk = res.merge(ref[["subset", "model", "cv_rmse_mean"]], on=["subset", "model"], suffixes=("", "_cv_py"))
    assert len(chk) == 8 and np.allclose(chk.cv_rmse_mean, chk.cv_rmse_mean_cv_py, atol=1e-6), chk
    print("자체 점검 통과: HGB·Ridge CV RMSE가 cv_results.csv와 일치 (8줄)")
    cp = pd.concat(cps, ignore_index=True)
    ld = pd.concat(leads, ignore_index=True)
    cp.to_csv(os.path.join(cm.HERE, "k_fitcv_cut_preds.csv"), index=False)
    ld.to_csv(os.path.join(cm.HERE, "k_fitcv_leads.csv"), index=False)

    print("\n=== K2(a) (HGB - Ridge) CV RMSE 차이, 엔진 단위 부트스트랩 1,000회 SEED 42 (겹 밖 컷 전체를 모아 계산) ===")
    boot = []
    for s in cm.SUBSETS:
        c = cp[cp.subset == s]
        y = np.minimum(c.rul_true, cm.CAP)
        diff = cm.rmse(y, c.p_hgb) - cm.rmse(y, c.p_ridge)
        bd = boot_diff(c)
        boot.append({"subset": s, "engines": c.unit.nunique(), "cuts": len(c), "rmse_hgb_pooled": cm.rmse(y, c.p_hgb),
                     "rmse_ridge_pooled": cm.rmse(y, c.p_ridge), "diff": diff,
                     "ci_lo": np.percentile(bd, 2.5), "ci_hi": np.percentile(bd, 97.5), "share_diff_ge0": float((bd >= 0).mean())})
    bdf = pd.DataFrame(boot)
    print(bdf.round(3).to_string(index=False))
    print("\n=== K2(b) 실험 기록표 진단 줄 (같은 겹, 정답 상한 125) ===")
    print(res.round(2).to_string(index=False))
    res.assign(note=np.where(res.model == "hgb_cycle_only", "진단용(K2b), 선택 후보 아님", "")).to_csv(
        os.path.join(cm.HERE, "k_fitcv_results.csv"), index=False)
    bdf.to_csv(os.path.join(cm.HERE, "k_fitcv_boot.csv"), index=False)

    print("\n=== K1 리드타임 놓침 포함(놓침=0)·제외 (fit CV 겹 밖 엔진, N=3) ===")
    out = []
    for s in cm.SUBSETS:
        l = ld[ld.subset == s]
        for name, col in [("AE N=3", "lead_ae"), ("기준 IQR3x3", "lead_base")]:
            v = l[col]
            out.append({"subset": s, "model": name, "engines": len(v), "miss_rate": v.isna().mean(),
                        "early_rate": (v > cm.CAP).mean(), "lead_med_excl_miss": v.median(),
                        "lead_med_incl_miss0": v.fillna(0).median()})
    odf = pd.DataFrame(out)
    print(odf.round(3).to_string(index=False))
    odf.to_csv(os.path.join(cm.HERE, "k_fitcv_alarm.csv"), index=False)
    # cv_ae_results.csv(N=3·기준)와 놓침·이른 경보·제외 중앙값이 같아야 함
    ae_ref = pd.read_csv(os.path.join(cm.HERE, "cv_ae_results.csv"))
    m = odf.merge(ae_ref, on=["subset", "model"])
    assert len(m) == 8 and np.allclose(m.miss_rate_x, m.miss_rate_y) and np.allclose(m.lead_med_excl_miss, m.lead_median), m
    print("자체 점검 통과: K1 놓침률·제외 중앙값이 cv_ae_results.csv와 일치 (8줄)")
    print(f"총 {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
