# =====================================================================
#  HTML 비판(06_html_ttajim) 김파고 몫 — 센서 추세·모델 입력 예시 재료. fit 엔진·저장 파일만 읽음
# =====================================================================
# 읽는 파일: ../model/sim_slider_degradation.csv(전형 엔진, 설명용 예시), ../model/models/*.joblib,
#   ../prep/train_prep.csv 중 fit 엔진(학습 엔진 실제 이력, 성능 근거 아님). test 원본·val은 읽지 않는다.
# 출력: html_sensor_progress.csv(진행도 1% 단위 s11·s4 원값·z + 예측), html_fit_engine_s11.csv,
#   html_model_input_example.json, html_review_output.txt
# 실행: python -W ignore -X utf8 html_review.py > html_review_output.txt
import datetime
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "model"))
import common as cm  # noqa: E402
from predict import load_bundle, run_engine  # noqa: E402

pd.set_option("display.width", 220)
print("실행 시각:", datetime.datetime.now().isoformat(timespec="seconds"))
SENS = ["sensor_11", "sensor_4"]
UNIT = {"sensor_11": "psia", "sensor_4": "°R"}  # 논문 Table 2 순서 가정, 검증 안 됨

# ---- 1-a. 전형 엔진 진행도 0~100% (1% 단위): s11·s4 원값(복원 조건 기준)과 z, 그 시점 예측
sl = pd.read_csv(os.path.join(ROOT, "model", "sim_slider_degradation.csv"))
rows = []
for s, d in sl.groupby("subset"):
    b = load_bundle(s)
    d = d.copy()
    z = cm.zscore(d, b["nrm"])
    life = int(d.cycle.max())
    for pct in range(0, 101):
        c = int(round(cm.W_LONG + 1 + pct / 100 * (life - cm.W_LONG - 1)))
        i = d.index[d.cycle == c][0]
        rows.append({"subset": s, "progress_pct": pct, "cycle": c, "op_cond": int(d.at[i, "op_cond"]),
                     "rul_typical": int(d.at[i, "rul_typical"]),
                     **{f"{x}_raw": d.at[i, x] for x in SENS}, **{f"{x}_z": z.at[i, x] for x in SENS},
                     "rul_pred": d.at[i, "rul_pred"], "alarm": bool(d.at[i, "alarm"]),
                     "out_of_range": bool(d.at[i, "out_of_range"])})
sp = pd.DataFrame(rows)
assert len(sp) == 404 and sp.rul_pred.between(0, cm.CAP).all()
sp.to_csv(os.path.join(HERE, "html_sensor_progress.csv"), index=False)
print("=== 1-a 전형 엔진 진행도별 s11·s4 (설명용 예시, 원값 단위 s11 psia·s4 °R 가정) — 10% 간격 발췌 ===")
print(sp[sp.progress_pct % 10 == 0].round(3).to_string(index=False))

# ---- 1-b. 학습 엔진 실제 이력: FD001 unit 10 (fit), s11 원값·z, cycle별 (성능 근거 아님)
tr, _ = cm.load_train()
e = tr[(tr.subset == "FD001") & (tr.unit == 10)].sort_values("cycle")
assert set(e.part) == {"fit"}
b1 = load_bundle("FD001")
ze = cm.zscore(e, b1["nrm"])
out = run_engine(e.drop(columns=["rul", "part"]), "FD001", b1)
fe = pd.DataFrame({"subset": "FD001", "unit": 10, "cycle": e.cycle.values, "rul_true": e.rul.values,
                   "sensor_11_raw": e.sensor_11.values, "sensor_11_z": ze.sensor_11.values,
                   "sensor_4_raw": e.sensor_4.values, "sensor_4_z": ze.sensor_4.values,
                   "rul_pred": out.rul_pred.values, "alarm": out.alarm.values})
fe.to_csv(os.path.join(HERE, "html_fit_engine_s11.csv"), index=False)
print(f"\n=== 1-b FD001 unit 10 (fit 학습 엔진, 수명 {len(fe)}) s11 원값·z: 처음 30 cycle 평균 vs 마지막 30 cycle 평균 ===")
print(fe.head(30)[["sensor_11_raw", "sensor_11_z", "sensor_4_raw", "sensor_4_z"]].mean().round(3).to_dict(), "->",
      fe.tail(30)[["sensor_11_raw", "sensor_11_z", "sensor_4_raw", "sensor_4_z"]].mean().round(3).to_dict())

# ---- 1-c. 한 엔진 한 시점의 실제 모델 입력 (FD001 unit 10, cycle 150, cycle >= 30)
C = 150
X = cm.features(e, b1["nrm"])
x = X[e.cycle.values == C].iloc[0][b1["feature_cols"]]
pred = float(np.clip(b1["rul_model"].predict(x.values.reshape(1, -1)), 0, cm.CAP)[0])
assert np.isclose(pred, out.rul_pred.values[e.cycle.values == C][0])
ex = {"설명": "학습 엔진(fit) FD001 unit 10, cycle 150 시점의 실제 모델 입력 46개 중 일부. 성능 근거 아님",
      "subset": "FD001", "unit": 10, "cycle": C, "rul_true": int(e.rul.values[e.cycle.values == C][0]),
      "rul_pred_clip125": round(pred, 2),
      "센서11_원값_이 시점": float(e.sensor_11.values[e.cycle.values == C][0]),
      "입력_예시": {k: round(float(x[k]), 4) for k in ["sensor_11_m5", "sensor_11_m30", "sensor_11_slope",
                                                    "sensor_4_m5", "sensor_4_m30", "sensor_4_slope", "cycle"]},
      "입력_정의": "m5 = 최근 5 cycle z 평균, m30 = 최근 30 cycle z 평균, slope = 최근 30 cycle z의 cycle당 기울기(최소제곱), z = (원값 - fit 조건별 평균) / fit 조건별 표준편차",
      "전체_입력_46개": {k: round(float(v), 4) for k, v in x.items()}}
json.dump(ex, open(os.path.join(HERE, "html_model_input_example.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\n=== 1-c 모델 입력 예시 ===")
print(json.dumps({k: ex[k] for k in ["subset", "unit", "cycle", "rul_true", "rul_pred_clip125", "센서11_원값_이 시점", "입력_예시"]},
                 ensure_ascii=False))
