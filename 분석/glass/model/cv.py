# =====================================================================
#  모델 선택 (fit 8,452행 안, 시간 블록 앞->뒤 4겹) — val·test 안 읽음
# =====================================================================
# 결정 근거: ../README.md "결정 기록 (모델링)" B0, Q1~Q12 (14:32, 첫 실행 전)
# (A) 60초 뒤 회귀: 유지·Dummy·Ridge·HGB 4개 -> 지점마다 4겹 평균 MAE 최저 HGB 선택
#     + 실험 기록 한 줄씩: 습도·온도 넣은 판, 자기회귀 판 (선택 설정 그대로)
# (B) 오토인코더 표시용: 겹마다 학습 -> 겹 밖 a4_normal 오차 99퍼센타일 임계값
# (C) 누수 점검 Q9: 단일 피처 |Spearman|, 겹 4 permutation
# 출력: cv_output.txt(콘솔), cv_results.csv(실험 기록표), cv_choice.json, leak_check.csv, perm_fold4.csv
# 실행: python -W ignore -X utf8 cv.py > cv_output.txt
import json
import os
import time

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.inspection import permutation_importance
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from common import (HERE, POINTS, REP, SEED, ENV, act, ar_features, features, folds, label, load, mae,
                    make_ae, persistence, recon_error, run_flag, n_out, FIT_END)

HGB_GRID = [(0.05, 15), (0.05, 31), (0.1, 15), (0.1, 31)]


def hgb(lr, leaf):
    return HistGradientBoostingRegressor(learning_rate=lr, max_leaf_nodes=leaf, max_iter=300,
                                         loss="absolute_error", random_state=SEED)


def ridge():
    return make_pipeline(StandardScaler(), Ridge(alpha=1.0))


def main():
    t0 = time.time()
    fv, main_in, all_in = load()
    fit = fv.iloc[:FIT_END].copy()
    X_main, X_all = features(fit, main_in), features(fit, all_in)
    F = folds()
    print("겹 (학습 t < a, 검증 b <= t < c):", F)
    rec, choice = [], {}
    for k in POINTS:
        y = label(fit, k)
        Xar = pd.concat([X_main, ar_features(fit, k)], axis=1)
        res = {}
        for (i, a, b, c) in F:
            tr = (fit.t < a) & y.notna()
            va = (fit.t >= b) & (fit.t < c) & y.notna()
            ytr, yva = y[tr], y[va]
            pers = persistence(fit, k, ytr.mean())[va]
            def put(name, p):
                res.setdefault(name, []).append(mae(yva, p))
            put("persist", pers)
            put("dummy", DummyRegressor().fit(X_main[tr], ytr).predict(X_main[va]))
            put("ridge", ridge().fit(X_main[tr], ytr).predict(X_main[va]))
            for lr, leaf in HGB_GRID:
                put(f"hgb_lr{lr}_leaf{leaf}", hgb(lr, leaf).fit(X_main[tr], ytr).predict(X_main[va]))
            res.setdefault("n_val", []).append(int(va.sum()))
        means = {m: np.mean(v) for m, v in res.items() if m.startswith("hgb")}
        best = min(HGB_GRID, key=lambda g: (round(means[f"hgb_lr{g[0]}_leaf{g[1]}"], 6), g))
        choice[k] = {"lr": best[0], "leaf": best[1]}
        # 실험 기록 한 줄씩: 선택 설정으로 습도·온도 넣은 판, 자기회귀 판
        for (i, a, b, c) in F:
            tr = (fit.t < a) & y.notna()
            va = (fit.t >= b) & (fit.t < c) & y.notna()
            res.setdefault("hgb_sel+env", []).append(mae(y[va], hgb(*best).fit(X_all[tr], y[tr]).predict(X_all[va])))
            res.setdefault("hgb_sel+ar", []).append(mae(y[va], hgb(*best).fit(Xar[tr], y[tr]).predict(Xar[va])))
        for m, v in res.items():
            if m == "n_val":
                continue
            rec.append({"point": k, "model": m, "cv_mae_mean": np.mean(v), "cv_mae_std": np.std(v),
                        **{f"fold{j + 1}": x for j, x in enumerate(v)},
                        "skill_vs_persist": 1 - np.mean(v) / np.mean(res["persist"])})
        print(f"지점 {k}: 선택 {best}, 검증 행 {res['n_val']}, {time.time() - t0:.0f}s")
    rec = pd.DataFrame(rec)
    pd.set_option("display.width", 220)
    print("\n실험 기록표 (MAE mm, 4겹)")
    print(rec.round(4).to_string(index=False))

    # ---- train 점수(과적합 확인): 선택 HGB, 겹 4 학습 행 vs 검증
    a, b, c = F[-1][1:]
    over = []
    for k in POINTS:
        y = label(fit, k)
        tr, va = (fit.t < a) & y.notna(), (fit.t >= b) & (fit.t < c) & y.notna()
        m = hgb(choice[k]["lr"], choice[k]["leaf"]).fit(X_main[tr], y[tr])
        over.append({"point": k, "train_mae": mae(y[tr], m.predict(X_main[tr])),
                     "fold4_val_mae": mae(y[va], m.predict(X_main[va]))})
    print("\n과적합 확인(겹 4):\n", pd.DataFrame(over).round(4).to_string(index=False))

    # ---- (C) 누수 점검
    title = "\n누수 점검 Q9 (EDA 칸): fit 전체, 피처 하나 vs 라벨 |Spearman| 최대"
    print(title)
    leak = []
    for k in POINTS:
        y = label(fit, k)
        ok = y.notna()
        rho = {f: abs(spearmanr(X_main.loc[ok, f], y[ok]).statistic) for f in X_main.columns}
        f, r = max(rho.items(), key=lambda kv: np.nan_to_num(kv[1]))
        leak.append({"point": k, "max_feature": f, "abs_spearman": r, "alarm": r >= 0.95})
    leak = pd.DataFrame(leak)
    print(leak.round(3).to_string(index=False))
    leak.to_csv(os.path.join(HERE, "leak_check.csv"), index=False)

    perm_rows = []
    for k in POINTS:
        y = label(fit, k)
        tr, va = (fit.t < a) & y.notna(), (fit.t >= b) & (fit.t < c) & y.notna()
        m = hgb(choice[k]["lr"], choice[k]["leaf"]).fit(X_main[tr], y[tr])
        pi = permutation_importance(m, X_main[va], y[va], scoring="neg_mean_absolute_error",
                                    n_repeats=5, random_state=SEED)
        imp = pd.Series(np.clip(pi.importances_mean, 0, None), index=X_main.columns)
        share = imp / imp.sum() if imp.sum() > 0 else imp
        grp = share.groupby(lambda s: s.split("|")[0]).sum()
        for f, v in share.items():
            perm_rows.append({"point": k, "feature": f, "perm_share": v, "column_share": grp[f.split("|")[0]]})
        print(f"지점 {k}: permutation 최대 피처 {share.idxmax()} {share.max():.3f} / 최대 컬럼 {grp.idxmax()} {grp.max():.3f}"
              f" -> 경보 {'있음' if max(share.max(), grp.max()) > 0.5 else '없음'}")
    pd.DataFrame(perm_rows).to_csv(os.path.join(HERE, "perm_fold4.csv"), index=False)

    # ---- (B) 오토인코더 / 단순 규칙 (표시용)
    print("\n오토인코더·단순 규칙 표시 (겹 밖, 10초 연속)")
    Z_err, ae_rows = [], []
    for (i, a_, b_, c_) in F:
        tr = (fit.t < a_).to_numpy()
        va = ((fit.t >= b_) & (fit.t < c_)).to_numpy()
        cur = fit[main_in]
        mu, sd = cur[tr].mean(), cur[tr].std(ddof=0).replace(0, 1)
        Z = ((cur - mu) / sd).to_numpy()
        ae = make_ae().fit(Z[tr & (fit.a4_normal == 1).to_numpy()], Z[tr & (fit.a4_normal == 1).to_numpy()])
        err = recon_error(ae, Z)
        lo, hi = cur[tr].min(), cur[tr].max()
        nout = n_out(fit, main_in, lo, hi).to_numpy()
        Z_err.append(pd.DataFrame({"fold": i, "t": fit.t[va], "err": err[va], "a4": fit.a4_normal[va], "nout": nout[va]}))
    oof = pd.concat(Z_err)
    thr = float(np.percentile(oof.loc[oof.a4 == 1, "err"], 99))
    for i, g in oof.groupby("fold"):
        ae_flag = run_flag(g.err > thr)
        rule_flag = run_flag(g.nout >= 1)
        ae_rows.append({"fold": i, "rows": len(g), "ae_over_rate": float((g.err > thr).mean()),
                        "ae_flag_rate": float(ae_flag.mean()), "rule_out_rate": float((g.nout >= 1).mean()),
                        "rule_flag_rate": float(rule_flag.mean()), "both": float((ae_flag & rule_flag).mean())})
    ae_tab = pd.DataFrame(ae_rows)
    print(f"임계값(겹 밖 a4_normal 오차 99퍼센타일) = {thr:.4f}")
    print(ae_tab.round(4).to_string(index=False))
    ae_tab.to_csv(os.path.join(HERE, "cv_ae_results.csv"), index=False)

    rec.to_csv(os.path.join(HERE, "cv_results.csv"), index=False)
    with open(os.path.join(HERE, "cv_choice.json"), "w", encoding="utf-8") as f:
        json.dump({"hgb": {str(k): v for k, v in choice.items()}, "ae_threshold": thr}, f, ensure_ascii=False, indent=1)
    print(f"\n끝 {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
