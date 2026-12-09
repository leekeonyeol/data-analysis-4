# =====================================================================
#  평가 1단계: test 707대 예측 (정답 안 읽음) -> test_predictions_nolabel.csv
# =====================================================================
# 결정 근거: ../README.md "결정 기록 (평가)" T1·T2·T4·T5 (15:06, 실행 전)
# 읽는 파일: ../prep/test_prep.csv, ../prep/train_prep.csv(fit 엔진만, 기준 모델 학습용), ../model/models/*.joblib
# cmapss_test_rul.csv는 여기서 읽지 않는다(open_test.py에서 한 번).
# 실행: python -W ignore -X utf8 predict_test.py > predict_test_output.txt
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "model"))
import common as cm  # noqa: E402
from cv import candidates  # noqa: E402
from predict import load_bundle, run_engine  # noqa: E402

SHORT = 32  # K8-수정: 경보는 가장 빨라도 cycle 33


def first_run_cycle(cycles, flag, n):
    """flag가 n cycle 연속 완성된 첫 cycle (없으면 NaN)."""
    r = pd.Series(flag.astype(int)).rolling(n, min_periods=n).sum().values
    hit = np.where(r == n)[0]
    return float(cycles[hit[0]]) if len(hit) else np.nan


te = pd.read_csv(os.path.join(cm.PREP, "test_prep.csv"))
assert "rul" not in te.columns and te.groupby(["subset", "unit"]).ngroups == 707
tr, sensors = cm.load_train()
fit = tr[tr.part == "fit"]
rows = []
for s in cm.SUBSETS:
    b = load_bundle(s)
    nrm = b["nrm"]
    d = fit[fit.subset == s]
    Xd = cm.features(d, nrm)
    assert list(Xd.columns) == b["feature_cols"]
    y = np.minimum(d.loc[Xd.index, "rul"].values, cm.CAP)
    base = {m: candidates(cm.SEED)[m].fit(Xd.values, y) for m in ["dummy", "ridge"]}
    t = te[te.subset == s]
    for u, h in t.groupby("unit"):
        h = h.sort_values("cycle").reset_index(drop=True)
        out = run_engine(h.drop(columns=["subset"]), s, b)
        X_last = cm.features(h, nrm).iloc[[-1]]
        assert np.isclose(np.clip(b["rul_model"].predict(X_last.values), 0, cm.CAP)[0], out.rul_pred.iloc[-1])
        iqr = (cm.iqr_flag(h, nrm) & (h.cycle > cm.EARLY)).values
        alarm_c = out.cycle[out.alarm].min() if out.alarm.any() else np.nan
        rows.append({"subset": s, "unit": int(u), "obs_len": int(h.cycle.max()),
                     "short_obs": bool(h.cycle.max() <= SHORT),
                     "out_of_range": bool(out.out_of_range.any()), "n_oor_rows": int(out.out_of_range.sum()),
                     "rul_pred": float(out.rul_pred.iloc[-1]),
                     "rul_pred_dummy": float(np.clip(base["dummy"].predict(X_last.values), 0, cm.CAP)[0]),
                     "rul_pred_ridge": float(np.clip(base["ridge"].predict(X_last.values), 0, cm.CAP)[0]),
                     "ae_alarm": bool(out.alarm.any()), "ae_first_alarm_cycle": alarm_c,
                     "base_alarm": bool(not np.isnan(first_run_cycle(h.cycle.values, iqr, 3))),
                     "base_first_alarm_cycle": first_run_cycle(h.cycle.values, iqr, 3),
                     "last_recon_error": float(out.recon_error.iloc[-1]), "ae_threshold": b["thr"]})
    print(f"[{s}] 엔진 {t.unit.nunique()}대 예측")
p = pd.DataFrame(rows)
# 자체 점검: 짧은 관측 엔진은 구조상 경보 불가, 경보 cycle은 33 이상, 예측 범위
assert not p[p.short_obs][["ae_alarm", "base_alarm"]].any().any()
assert (p.ae_first_alarm_cycle.dropna() >= 33).all() and (p.base_first_alarm_cycle.dropna() >= 33).all()
assert p[["rul_pred", "rul_pred_dummy", "rul_pred_ridge"]].stack().between(0, cm.CAP).all()
assert p.base_alarm.eq(p.base_first_alarm_cycle.notna()).all() and p.ae_alarm.eq(p.ae_first_alarm_cycle.notna()).all()
p.to_csv(os.path.join(HERE, "test_predictions_nolabel.csv"), index=False)
print("엔진", len(p), "/ 짧은 관측", p.groupby("subset").short_obs.sum().to_dict(),
      "/ 학습 범위 밖 엔진", p.groupby("subset").out_of_range.sum().to_dict())
print("AE 경보 엔진", p.groupby("subset").ae_alarm.sum().to_dict(), "/ 기준 경보 엔진", p.groupby("subset").base_alarm.sum().to_dict())
print("정답 없이 저장 완료: test_predictions_nolabel.csv")
