# =====================================================================
#  최종 학습(fit 567대) + 시드 3개 CV + val 1회 확인 + 모델 저장
# =====================================================================
# 결정 근거: ../README.md M1~M12. 선택은 cv.py 결과(cv_choice.json)를 그대로 쓴다(여기서 다시 고르지 않음).
# 실행:
#   python -W ignore -X utf8 final.py dryrun   -> 코드 점검. val 대신 fit 엔진 20대를 가짜 검증으로 씀(val 안 읽음)
#   python -W ignore -X utf8 final.py val > final_output.txt   -> val 열람(모델링 1회). 다시 돌리면 README에 횟수·이유
# test(cmapss_test_rul.csv·test_prep.csv)는 읽지 않는다.
import json
import os
import sys
import time

import joblib
import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.model_selection import GroupKFold

import common as cm
from cv import candidates

pd.set_option("display.width", 220)
pd.set_option("display.max_columns", 40)
pd.set_option("display.max_rows", 200)
MODE = sys.argv[1] if len(sys.argv) > 1 else "dryrun"
assert MODE in ("dryrun", "val")
SEEDS = [42, 43, 44]
OUT = cm.HERE
os.makedirs(os.path.join(OUT, "models"), exist_ok=True)


def ae_fit_threshold(d_norm_z, units, seed):
    """M8: fit 정상 행으로 학습 + 5겹 OOF 정상 오차 99퍼센타일."""
    oof = []
    for jtr, jva in GroupKFold(n_splits=5, shuffle=True, random_state=cm.SEED).split(d_norm_z, groups=units):
        ae_i = cm.make_ae(seed).fit(d_norm_z[jtr], d_norm_z[jtr])
        oof.append(cm.recon_error(ae_i, d_norm_z[jva]))
    return cm.make_ae(seed).fit(d_norm_z, d_norm_z), float(np.percentile(np.concatenate(oof), 99))


def main():
    t0 = time.time()
    choice = json.load(open(os.path.join(OUT, "cv_choice.json"), encoding="utf-8"))
    tr, sensors = cm.load_train()
    tr["row_id"] = tr.index
    fit_all = tr[tr.part == "fit"]
    if MODE == "val":
        ev_all = tr[tr.part == "val"]
    else:  # dryrun: 서브셋마다 fit 엔진 5대를 빼서 가짜 검증으로 (val 안 읽음)
        pick = fit_all.groupby("subset").unit.unique().apply(lambda u: u[:5])
        mask = fit_all.apply(lambda r: r.unit in pick[r.subset], axis=1)
        ev_all, fit_all = fit_all[mask], fit_all[~mask]
    print(f"MODE={MODE} / 학습 엔진 {fit_all.groupby(['subset', 'unit']).ngroups} / 평가 엔진 "
          f"{ev_all.groupby(['subset', 'unit']).ngroups} {ev_all.groupby('subset').unit.nunique().to_dict()}")
    rul_rows, ae_rows, imp_rows, seed_cv_rows, pred_rows = [], [], [], [], []
    for s in cm.SUBSETS:
        name, N = choice[s]["rul_model"], choice[s]["ae_N"]
        d, ev = fit_all[fit_all.subset == s].copy(), ev_all[ev_all.subset == s].copy()
        nrm = cm.fit_norm(d, sensors, s)
        Xd, Xe = cm.features(d, nrm), cm.features(ev, nrm)
        y = np.minimum(d.loc[Xd.index, "rul"].values, cm.CAP)
        cut_e = cm.cut_rows(ev)
        y_e = ev.loc[cut_e, "rul"].values
        # ---- 시드 3개 CV (선택된 설정만, fit 안)
        if MODE == "val":
            for seed in SEEDS:
                cvs = []
                for itr, iva in GroupKFold(n_splits=5, shuffle=True, random_state=cm.SEED).split(d, groups=d.unit.values):
                    dtr, dva = d.iloc[itr], d.iloc[iva]
                    n_ = cm.fit_norm(dtr, sensors, s)
                    Xa, Xb = cm.features(dtr, n_), cm.features(dva, n_)
                    m_ = candidates(seed)[name].fit(Xa.values, np.minimum(dtr.loc[Xa.index, "rul"].values, cm.CAP))
                    cv_cut = cm.cut_rows(dva)
                    cvs.append(cm.rmse(np.minimum(dva.loc[cv_cut, "rul"].values, cm.CAP),
                                       np.clip(m_.predict(Xb.loc[cv_cut].values), 0, None)))
                seed_cv_rows.append({"subset": s, "model": name, "seed": seed, "cv_rmse": np.mean(cvs)})
        # ---- 최종 학습 + 평가 (기준 2개 + 선택 모델 시드 3개)
        models = {}
        for mname in ["dummy", "ridge"]:
            models[mname] = candidates(cm.SEED)[mname].fit(Xd.values, y)
        for seed in SEEDS:
            models[f"{name}@{seed}"] = candidates(seed)[name].fit(Xd.values, y)
        for mname, mdl in models.items():
            p = np.clip(mdl.predict(Xe.loc[cut_e].values), 0, None)
            rul_rows.append({"subset": s, "model": mname, **cm.rul_metrics(y_e, p)})
            if mname == f"{name}@42":
                pred_rows.append(pd.DataFrame({"subset": s, "unit": ev.loc[cut_e, "unit"].values,
                                               "cycle": ev.loc[cut_e, "cycle"].values, "rul_true": y_e,
                                               "rul_true_capped": np.minimum(y_e, cm.CAP), "rul_pred": p,
                                               "out_of_range_row": cm.out_of_range(ev.loc[cut_e], nrm).values}))
        # ---- 중요도 (시드 42): 기본 중요도(RF만) + permutation(평가 컷 행)
        m42 = models[f"{name}@42"]
        perm = permutation_importance(m42, Xe.loc[cut_e].values, np.minimum(y_e, cm.CAP), n_repeats=5,
                                      random_state=cm.SEED, scoring="neg_root_mean_squared_error")
        base_imp = getattr(m42, "feature_importances_", np.full(Xd.shape[1], np.nan))
        for c, bi, pi in zip(Xd.columns, base_imp, perm.importances_mean):
            imp_rows.append({"subset": s, "feature": c, "rf_impurity": bi, "perm_rmse_increase": pi})
        # ---- (B) 오토인코더 시드 3개 + 기준 규칙
        normal = d.cycle <= cm.EARLY
        Zd = cm.zscore(d, nrm)
        Ze = cm.zscore(ev, nrm)
        bundle_ae = None
        for seed in SEEDS:
            ae, thr = ae_fit_threshold(Zd[normal].values, d[normal].unit.values, seed)
            err = pd.Series(cm.recon_error(ae, Ze.values), index=ev.index)
            lead = cm.first_alarm_rul(ev, err > thr, N)
            ae_rows.append({"subset": s, "model": f"AE N={N} @{seed}", "thr": thr, **cm.alarm_metrics(lead)})
            if seed == 42:
                bundle_ae = (ae, thr)
        lead_b = cm.first_alarm_rul(ev, cm.iqr_flag(ev, nrm), 3)
        ae_rows.append({"subset": s, "model": "기준 IQR3x3", "thr": np.nan, **cm.alarm_metrics(lead_b)})
        print(f"[{s}] 완료 {time.time() - t0:.0f}s")
        if MODE == "val":
            joblib.dump({"subset": s, "nrm": nrm, "feature_cols": list(Xd.columns), "rul_model": m42,
                         "rul_model_name": name, "ae": bundle_ae[0], "thr": bundle_ae[1], "N": N, "cap": cm.CAP,
                         "seed": 42, "trained_on": "fit 엔진 (split_engines.csv part=fit)",
                         "train_range_cycle": [int(d.cycle.min()), int(d.cycle.max())]},
                        os.path.join(OUT, "models", f"{s}.joblib"))

    rul = pd.DataFrame(rul_rows)
    ae_df = pd.DataFrame(ae_rows)
    print(f"\n=== (A) RUL {MODE} (엔진 x 5컷, 정답 상한 125 = rmse / 미적용 = rmse_uncapped) ===")
    print(rul.round(3).to_string(index=False))
    if seed_cv_rows:
        sc = pd.DataFrame(seed_cv_rows)
        print("\n선택 설정 시드 3개 CV RMSE:")
        print(sc.groupby(["subset", "model"]).cv_rmse.agg(["mean", "std"]).round(3).to_string())
        sc.to_csv(os.path.join(OUT, "final_seed_cv.csv"), index=False)
    print("\n선택 모델 시드 3개 평균±표준편차:")
    sel = rul[rul.model.str.contains("@")]
    print(sel.groupby("subset")[["rmse", "rmse_uncapped", "nasa"]].agg(["mean", "std"]).round(3).to_string())
    print("\n합격 판정 M6 (rmse 시드평균 <= 0.7 x Dummy 이고 < Ridge):")
    for s in cm.SUBSETS:
        r = rul[rul.subset == s].set_index("model")
        m = sel[sel.subset == s].rmse.mean()
        ok = (m <= 0.7 * r.loc["dummy", "rmse"]) and (m < r.loc["ridge", "rmse"])
        print(f"  {s}: 선택 {m:.2f} / Dummy {r.loc['dummy', 'rmse']:.2f} (x0.7 = {0.7 * r.loc['dummy', 'rmse']:.2f}) / "
              f"Ridge {r.loc['ridge', 'rmse']:.2f} -> {'통과' if ok else '미달'}")
    print(f"\n=== (B) 오토인코더 {MODE} (엔진 단위) ===")
    print(ae_df.round(3).to_string(index=False))
    print("\n합격 판정 M10 (시드평균: 이른 경보 <= 5%, 놓침 <= 5%, 리드타임 중앙값 >= 기준):")
    for s in cm.SUBSETS:
        a = ae_df[(ae_df.subset == s) & ae_df.model.str.startswith("AE")]
        b = ae_df[(ae_df.subset == s) & (ae_df.model == "기준 IQR3x3")].iloc[0]
        er, mr, ld = a.early_rate.mean(), a.miss_rate.mean(), a.lead_median.mean()
        ok = er <= 0.05 and mr <= 0.05 and ld >= b.lead_median
        print(f"  {s}: 이른 경보 {er:.3f} 놓침 {mr:.3f} 리드타임 중앙값 {ld:.1f} (기준 {b.lead_median:.1f}, "
              f"기준 이른 경보 {b.early_rate:.3f}) -> {'통과' if ok else '미달'}")
    imp = pd.DataFrame(imp_rows)
    imp["perm_share"] = imp.perm_rmse_increase.clip(lower=0) / imp.groupby("subset").perm_rmse_increase.transform(
        lambda v: v.clip(lower=0).sum())
    print("\nM14 누수 경보(permutation 몫 > 50%):")
    for s in cm.SUBSETS:
        top = imp[imp.subset == s].sort_values("perm_share", ascending=False).iloc[0]
        print(f"  {s}: 최대 몫 {top.feature} {top.perm_share:.3f} -> {'누수 의심' if top.perm_share > 0.5 else '경보 없음'}")
    print("\n=== 중요도 상위 8 (permutation: 평가 컷 행 RMSE 증가, 시드 42) ===")
    for s in cm.SUBSETS:
        print(f"[{s}]")
        print(imp[imp.subset == s].sort_values("perm_rmse_increase", ascending=False).head(8).round(4).to_string(index=False))
    if MODE == "val":
        rul.to_csv(os.path.join(OUT, "final_rul_val.csv"), index=False)
        ae_df.to_csv(os.path.join(OUT, "final_ae_val.csv"), index=False)
        imp.to_csv(os.path.join(OUT, "final_importance.csv"), index=False)
        pd.concat(pred_rows).to_csv(os.path.join(OUT, "val_predictions.csv"), index=False)
        print("\nE7 참고: val 컷 행 중 학습 범위 밖 행 비율",
              round(pd.concat(pred_rows).out_of_range_row.mean(), 4))
    print(f"총 {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
