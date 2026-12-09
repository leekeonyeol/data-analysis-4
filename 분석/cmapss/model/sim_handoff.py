# =====================================================================
#  HTML 7장 "직접 해보기" 넘김 파일 (S1): 입력 범위 · 묶음 슬라이더 · "입력 -> 출력" 대조 샘플
# =====================================================================
# 결정 근거: ../README.md "결정 기록 (모델링 비판 반영)" S1 (14:51, 실행 전)
# 읽는 파일: ../prep/train_prep.csv 중 fit 엔진만, models/*.joblib. val·test는 읽지 않는다.
# 출력: sim_input_ranges.csv, sim_slider_degradation.csv, sim_samples.csv, sim_handoff_output.txt
# 실행: python -W ignore -X utf8 sim_handoff.py > sim_handoff_output.txt
import os

import numpy as np
import pandas as pd

import common as cm
from predict import load_bundle, run_engine

pd.set_option("display.width", 220)
COND_OPS = {v: k for k, v in cm.COND_ID.items()}  # 조건 번호 -> (op_setting_1~3)
UNIT = {**{f"sensor_{i}": "°R" for i in (2, 3, 4)}, **{f"sensor_{i}": "psia" for i in (6, 7, 11)},
        **{f"sensor_{i}": "rpm" for i in (8, 9, 13, 14)}, **{f"sensor_{i}": "무차원" for i in (10, 15, 16, 17)},
        "sensor_12": "pps/psi", "sensor_20": "lbm/s", "sensor_21": "lbm/s"}  # 논문 Table 2 순서 가정, 검증 안 됨
PCTS = [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100]

tr, _ = cm.load_train()
fit = tr[tr.part == "fit"].copy()
assert set(fit.part) == {"fit"}
ranges, slider, samples = [], [], []
for s in cm.SUBSETS:
    b = load_bundle(s)
    nrm, use = b["nrm"], b["nrm"]["use"]
    d = fit[fit.subset == s]
    # ---- (1) 입력 범위: 조건별 센서 min/max(= E7 기준), cycle, op_setting
    for k in nrm["min"].index:
        for c in use:
            ranges.append({"subset": s, "column": c, "unit": UNIT[c], "op_cond": int(k),
                           "min": nrm["min"].loc[k, c], "max": nrm["max"].loc[k, c]})
        for j, o in enumerate(cm.OPS):
            ranges.append({"subset": s, "column": o, "unit": "설정값", "op_cond": int(k),
                           "min": COND_OPS[k][j], "max": COND_OPS[k][j]})
    lo, hi = b["train_range_cycle"]
    ranges.append({"subset": s, "column": "cycle", "unit": "cycle", "op_cond": -1, "min": lo, "max": hi})
    # ---- (2) 묶음 슬라이더 "열화 진행도": 실제 RUL별 센서 z 중앙값 궤적(fit 엔진, 최종 모델과 같은 정규화)
    z = cm.zscore(d, nrm).assign(rul=d.rul.values, unit=d.unit.values)
    med = z.groupby("rul")[use].median()
    n_eng = z.groupby("rul").unit.nunique()
    life = int(d.groupby("unit").cycle.max().median())
    cond = int(d.op_cond.mode()[0])  # 가장 흔한 운전 조건으로 원본 단위 복원
    cyc = np.arange(1, life + 1)
    rul_typ = life - cyc
    zz = med.loc[rul_typ].reset_index(drop=True)
    raw = zz * nrm["sd"].loc[cond, use].values + nrm["mu"].loc[cond, use].values
    hist = pd.concat([pd.DataFrame({"cycle": cyc}),
                      pd.DataFrame([COND_OPS[cond]] * life, columns=cm.OPS), raw], axis=1)
    out = run_engine(hist, s, b)
    out_again = run_engine(hist.iloc[: life // 2], s, b)  # 앞부분만 넣어도 같은 값(이력만 씀) 점검
    assert np.allclose(out.rul_pred.values[: life // 2], out_again.rul_pred.values)
    assert out.rul_pred.between(0, cm.CAP).all()
    sl = hist.assign(subset=s, op_cond=cond, rul_typical=rul_typ, engines_at_rul=n_eng.loc[rul_typ].values,
                     progress_pct=np.round((cyc - (cm.W_LONG + 1)) / (life - cm.W_LONG - 1) * 100, 1))
    sl = pd.concat([sl, out.drop(columns="cycle")], axis=1)
    slider.append(sl)
    # ---- (3) 대조 샘플 A: 열화 진행도 슬라이더 지점
    for p in PCTS:
        c = int(round(cm.W_LONG + 1 + p / 100 * (life - cm.W_LONG - 1)))
        r = sl[sl.cycle == c].iloc[0]
        samples.append({"subset": s, "kind": "열화 진행도", "setting": f"{p}%", "op_cond": cond, "cycle": c,
                        "rul_typical": int(r.rul_typical), "rul_pred": r.rul_pred, "recon_error": r.recon_error,
                        "threshold": r.threshold, "alarm": bool(r.alarm), "out_of_range": bool(r.out_of_range),
                        "input": "sim_slider_degradation.csv 1~cycle 행"})
    # ---- 대조 샘플 B: "cycle만" 슬라이더 (진행도 50% 이력 고정, cycle 번호만 옮김)
    c50 = int(round(cm.W_LONG + 1 + 0.5 * (life - cm.W_LONG - 1)))
    base = hist.iloc[:c50]
    for last in [cm.W_LONG + 1, c50 // 2 + 16, c50, (c50 + hi) // 2, hi, hi + 50]:
        o = run_engine(base.assign(cycle=base.cycle + (last - c50)), s, b).iloc[-1]
        samples.append({"subset": s, "kind": "cycle만", "setting": f"마지막 cycle {last}", "op_cond": cond,
                        "cycle": last, "rul_typical": np.nan, "rul_pred": o.rul_pred, "recon_error": o.recon_error,
                        "threshold": o.threshold, "alarm": bool(o.alarm), "out_of_range": bool(o.out_of_range),
                        "input": f"진행도 50% 이력(1~{c50}행)의 cycle에 {last - c50:+d}"})
    # ---- 대조 샘플 C: fit 엔진 실제 이력(앞 2대) 3지점 — 학습에 쓴 엔진이라 성능 근거 아님, 값 대조용
    for u in sorted(d.unit.unique())[:2]:
        e = d[d.unit == u]
        o = run_engine(e.drop(columns=["rul", "part"]), s, b)
        L = len(e)
        for c in [cm.W_LONG + 1, L // 2, L]:
            r = o[o.cycle == c].iloc[0]
            samples.append({"subset": s, "kind": "fit 엔진 실제", "setting": f"unit {u}", "op_cond": -1, "cycle": c,
                            "rul_typical": int(e[e.cycle == c].rul.iloc[0]), "rul_pred": r.rul_pred,
                            "recon_error": r.recon_error, "threshold": r.threshold, "alarm": bool(r.alarm),
                            "out_of_range": bool(r.out_of_range),
                            "input": f"prep/train_prep.csv subset={s} unit={u} cycle 1~{c}"})
    print(f"[{s}] 수명 중앙값 {life}, 복원 조건 {cond}, RUL 궤적 엔진 수 최소 {int(n_eng.loc[rul_typ].min())}, "
          f"슬라이더 이력 중 학습 범위 밖 행 {int(sl.out_of_range.sum())}")

rg, sd, sm = pd.DataFrame(ranges), pd.concat(slider, ignore_index=True), pd.DataFrame(samples)
for name, df in [("sim_input_ranges.csv", rg), ("sim_slider_degradation.csv", sd), ("sim_samples.csv", sm)]:
    df.to_csv(os.path.join(cm.HERE, name), index=False)
print("\n=== 대조 샘플 (rul_pred = 0~125로 자른 값, predict.run_engine 출력) ===")
print(sm.drop(columns="input").round(3).to_string(index=False))
print("\n입력 범위 행", len(rg), "/ 슬라이더 행", len(sd), "/ 샘플 행", len(sm))
