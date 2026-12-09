# =====================================================================
#  모델 선택 (fit 567대 안, 엔진 단위 GroupKFold 5겹) — val·test 안 읽음
# =====================================================================
# 결정 근거: ../README.md "결정 기록 (모델링)" M1~M12 (14:08, 첫 실행 전)
# (A) RUL 회귀: Dummy·Ridge·RF 4개·HGB 4개 -> 서브셋마다 CV 평균 RMSE(상한 정답) 최저 선택
# (B) 오토인코더: 겹마다 학습 -> 겹 안 OOF 99퍼센타일 임계값 -> N {1,3,5,10} 중 이른 경보 <= 5% 인 가장 작은 N
# 출력: cv_output.txt(콘솔), cv_results.csv(실험 기록표), cv_choice.json(선택 결과)
# 실행: python -W ignore -X utf8 cv.py > cv_output.txt
import json
import os
import time

import numpy as np
import pandas as pd
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupKFold

import common as cm

pd.set_option("display.width", 220)
pd.set_option("display.max_columns", 40)
pd.set_option("display.max_rows", 200)
SEED = cm.SEED
N_LIST = [1, 3, 5, 10]


def candidates(seed):
    c = {"dummy": DummyRegressor(), "ridge": Ridge(alpha=1.0)}
    for leaf in (5, 20):
        for depth in (12, None):
            c[f"rf_leaf{leaf}_depth{depth}"] = RandomForestRegressor(
                n_estimators=150, min_samples_leaf=leaf, max_depth=depth, max_features=0.33,
                max_samples=0.5, n_jobs=-1, random_state=seed)
    for lr in (0.05, 0.1):
        for leaves in (15, 31):
            c[f"hgb_lr{lr}_leaves{leaves}"] = HistGradientBoostingRegressor(
                learning_rate=lr, max_leaf_nodes=leaves, max_iter=300, random_state=seed)
    return c


def main():
    t0 = time.time()
    tr, sensors = cm.load_train()
    fit = tr[tr.part == "fit"].copy()
    fit["row_id"] = fit.index
    assert set(fit.part) == {"fit"}
    print("fit 행", len(fit), "/ 엔진", fit.groupby(["subset", "unit"]).ngroups, "(val·test 안 읽음)")
    rows, ae_rows, choice = [], [], {}
    for s in cm.SUBSETS:
        d = fit[fit.subset == s].copy()
        units = d.unit.values
        gkf = GroupKFold(n_splits=5, shuffle=True, random_state=SEED)
        fold_res = {}
        ae_lead = {n: [] for n in N_LIST}
        base_lead = []
        for k, (itr, iva) in enumerate(gkf.split(d, groups=units)):
            dtr, dva = d.iloc[itr], d.iloc[iva]
            assert not set(dtr.unit) & set(dva.unit)  # 같은 엔진이 양쪽에 없음
            nrm = cm.fit_norm(dtr, sensors, s)
            Xtr, Xva = cm.features(dtr, nrm), cm.features(dva, nrm)
            ytr = np.minimum(dtr.loc[Xtr.index, "rul"].values, cm.CAP)
            cut_va = cm.cut_rows(dva)
            cut_tr = cm.cut_rows(dtr)
            for name, mdl in candidates(SEED).items():
                mdl.fit(Xtr.values, ytr)
                p_va = np.clip(mdl.predict(Xva.loc[cut_va].values), 0, None)
                p_tr = np.clip(mdl.predict(Xtr.loc[cut_tr].values), 0, None)
                m_va = cm.rul_metrics(d.loc[cut_va, "rul"].values, p_va)
                m_tr = cm.rul_metrics(d.loc[cut_tr, "rul"].values, p_tr)
                fold_res.setdefault(name, []).append({"cv": m_va, "train": m_tr})
            # ---- (B) 오토인코더: 겹 학습 엔진 정상 행으로 학습, 임계값은 겹 학습 엔진 안 OOF(3겹) 99퍼센타일
            Ztr_all = cm.zscore(dtr, nrm)
            normal = dtr.cycle <= cm.EARLY
            inner = GroupKFold(n_splits=3, shuffle=True, random_state=SEED)
            oof = []
            dn = dtr[normal]
            for jtr, jva in inner.split(dn, groups=dn.unit.values):
                ae_i = cm.make_ae(SEED).fit(Ztr_all.loc[dn.index[jtr]].values, Ztr_all.loc[dn.index[jtr]].values)
                oof.append(cm.recon_error(ae_i, Ztr_all.loc[dn.index[jva]].values))
            thr = np.percentile(np.concatenate(oof), 99)
            ae = cm.make_ae(SEED).fit(Ztr_all[normal].values, Ztr_all[normal].values)
            err_va = pd.Series(cm.recon_error(ae, cm.zscore(dva, nrm).values), index=dva.index)
            for n in N_LIST:
                ae_lead[n].append(cm.first_alarm_rul(dva, err_va > thr, n))
            base_lead.append(cm.first_alarm_rul(dva, cm.iqr_flag(dva, nrm), 3))
        # ---- (A) 실험 기록표
        for name, lst in fold_res.items():
            cv_r = [x["cv"]["rmse"] for x in lst]
            rows.append({"subset": s, "model": name,
                         "cv_rmse_mean": np.mean(cv_r), "cv_rmse_std": np.std(cv_r),
                         "train_rmse_mean": np.mean([x["train"]["rmse"] for x in lst]),
                         "cv_rmse_uncapped": np.mean([x["cv"]["rmse_uncapped"] for x in lst]),
                         "cv_nasa_mean": np.mean([x["cv"]["nasa"] for x in lst]),
                         "cv_n_per_fold": int(np.mean([x["cv"]["n"] for x in lst]))})
        res_s = pd.DataFrame([r for r in rows if r["subset"] == s])
        best = res_s[~res_s.model.isin(["dummy"])].sort_values("cv_rmse_mean").iloc[0].model
        # ---- (B) N 고르기 (M8)
        for n in N_LIST:
            m = cm.alarm_metrics(pd.concat(ae_lead[n]))
            ae_rows.append({"subset": s, "model": f"AE N={n}", **m})
        mb = cm.alarm_metrics(pd.concat(base_lead))
        ae_rows.append({"subset": s, "model": "기준 IQR3x3", **mb})
        ok = [n for n in N_LIST if cm.alarm_metrics(pd.concat(ae_lead[n]))["early_rate"] <= 0.05]
        n_pick = min(ok) if ok else 10
        choice[s] = {"rul_model": best, "ae_N": n_pick, "ae_N_rule_met": bool(ok)}
        print(f"[{s}] 완료 {time.time() - t0:.0f}s, RUL 선택 {best}, AE N={n_pick} (규칙 충족 {bool(ok)})")

    res = pd.DataFrame(rows)
    res.to_csv(os.path.join(cm.HERE, "cv_results.csv"), index=False)
    print("\n=== (A) RUL 실험 기록표 (fit GroupKFold 5겹, 겹당 평가 엔진 x 5컷, 정답 상한 125) ===")
    print(res.round(2).to_string(index=False))
    ae_df = pd.DataFrame(ae_rows)
    ae_df.to_csv(os.path.join(cm.HERE, "cv_ae_results.csv"), index=False)
    print("\n=== (B) 오토인코더·기준 규칙 (겹 밖 엔진, 엔진 단위) ===")
    print(ae_df.round(3).to_string(index=False))
    with open(os.path.join(cm.HERE, "cv_choice.json"), "w", encoding="utf-8") as f:
        json.dump(choice, f, ensure_ascii=False, indent=1)
    print("\n선택:", choice)
    print(f"총 {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
