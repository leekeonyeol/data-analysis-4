# HTML 보고서용 data.js 만들기 (김뚝딱, 2026-12-09)
# 읽는 파일: sim/web/degradation_table.json, eval/test_predictions.csv(저장 파일), model/k6_sensor_group.csv, cmapss_train.csv 첫 행,
#            eval/html_sensor_progress.csv, eval/html_fit_engine_s11.csv, eval/html_model_input_example.json (김따짐 06 비판 반영 재료).
# cycle_shift_table.json은 읽기만 하고 화면에 쓰지 않음(기록용). test 원본(cmapss_test_rul.csv)은 읽지 않는다.
# 값은 바꾸지 않고 그대로 옮긴다(표시 반올림은 브라우저에서).
import json
import os

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
OUT = os.path.join(HERE, "data.js")
if os.path.exists(OUT):
    raise SystemExit("data.js가 이미 있음 - 지우고 다시 실행")

deg = json.load(open(os.path.join(BASE, "sim/web/degradation_table.json"), encoding="utf-8"))
shift = json.load(open(os.path.join(BASE, "sim/web/cycle_shift_table.json"), encoding="utf-8"))

DEG = {}
for s, v in deg["subsets"].items():
    pts = v["points"]
    assert [p["progress_pct"] for p in pts] == list(range(101))
    DEG[s] = {"life_median": v["life_median"], "op_cond": v["op_cond"], "train_cycle_range": v["train_cycle_range"],
              # [진행도, cycle, 전형 RUL, 예측, 재구성 오차, 임계값, 경보, 범위 밖]
              "points": [[p["progress_pct"], p["cycle"], p["rul_typical"], p["rul_pred"], p["recon_error"],
                          p["threshold"], p["alarm"], p["out_of_range"]] for p in pts]}

tp = pd.read_csv(os.path.join(BASE, "eval/test_predictions.csv"))
assert len(tp) == 707
TEST = {}
for s, g in tp.groupby("subset"):
    # [정답(상한 없음), 정답(125 상한), HGB 예측, Ridge 예측, 짧은 관측, 학습 범위 밖]
    TEST[s] = [[int(r.rul_true), int(r.rul_true_capped), round(float(r.rul_pred), 3), round(float(r.rul_pred_ridge), 3),
                bool(r.short_obs), bool(r.out_of_range)] for r in g.itertuples()]
assert not any(x[4] and x[5] for v in TEST.values() for x in v)  # 두 집합은 겹치지 않음(README)

sp = pd.read_csv(os.path.join(BASE, "eval/html_sensor_progress.csv"))
SENS = {}
for s, g in sp.groupby("subset"):
    g = g.sort_values("progress_pct")
    assert list(g.progress_pct) == list(range(101))
    # 7장 표 예측과 같은 값인지(같은 전형 엔진) 확인
    assert all(abs(a - b[3]) < 1e-6 for a, b in zip(g.rul_pred, DEG[s]["points"])) and list(g.cycle) == [b[1] for b in DEG[s]["points"]]
    # [진행도, s11 원값, s4 원값, s11 z, s4 z]
    SENS[s] = [[int(r.progress_pct), float(r.sensor_11_raw), float(r.sensor_4_raw), float(r.sensor_11_z), float(r.sensor_4_z)] for r in g.itertuples()]

fe = pd.read_csv(os.path.join(BASE, "eval/html_fit_engine_s11.csv"))
assert len(fe) == 222
# FD001 unit 10 (학습 엔진): [cycle, 정답 RUL, s11 원값, s11 z, s4 원값, s4 z, 예측]
FIT10 = [[int(r.cycle), int(r.rul_true), float(r.sensor_11_raw), float(r.sensor_11_z), float(r.sensor_4_raw), float(r.sensor_4_z), float(r.rul_pred)] for r in fe.itertuples()]
MINPUT = json.load(open(os.path.join(BASE, "eval/html_model_input_example.json"), encoding="utf-8"))

k6 = pd.read_csv(os.path.join(BASE, "model/k6_sensor_group.csv"))
K6 = {s: [[r.group, round(float(r.perm_share_sum), 2)] for r in g.sort_values("rank").head(3).itertuples()]
      for s, g in k6.groupby("subset")}

row = pd.read_csv(os.path.join(BASE, "cmapss_train.csv"), nrows=1, dtype=str).iloc[0].to_dict()

with open(OUT, "w", encoding="utf-8") as f:
    for name, obj in [("DEG", DEG), ("TEST", TEST), ("K6", K6), ("TRAIN_ROW", row), ("SENS", SENS), ("FIT10", FIT10), ("MINPUT", MINPUT)]:
        f.write(f"window.{name} = {json.dumps(obj, ensure_ascii=False, separators=(',', ':'))};\n")
print("data.js", os.path.getsize(OUT), "bytes;", {s: len(v) for s, v in TEST.items()},
      "짧은 관측", sum(x[4] for v in TEST.values() for x in v), "학습 범위 밖", sum(x[5] for v in TEST.values() for x in v))
