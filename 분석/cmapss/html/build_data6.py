# 6장(남은 수명 예측) 개편용 data6.js 만들기 (김파고, 2026-12-10)
# 읽는 파일: eval/test_predictions.csv(저장된 test 예측, 1회 열람 때 저장), eval/eval_rul.csv, eval/review_hit.csv,
#            eval/test_conditions.json, html/data.js(TEST 대조용, 읽기만).
# test 정답 원파일(cmapss_test_rul.csv)은 읽지 않는다. 새 모델·새 예측 없음. 오차·적중은 저장 값의 뺄셈·비교뿐.
# data.js·build_data.py는 건드리지 않는다.
import json
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
OUT = os.path.join(HERE, "data6.js")
if os.path.exists(OUT):
    raise SystemExit("data6.js가 이미 있음 - 지우고 다시 실행")

tp = pd.read_csv(os.path.join(BASE, "eval/test_predictions.csv"))
er = pd.read_csv(os.path.join(BASE, "eval/eval_rul.csv")).set_index("subset")
rh = pd.read_csv(os.path.join(BASE, "eval/review_hit.csv")).set_index("subset")
cond = json.load(open(os.path.join(BASE, "eval/test_conditions.json"), encoding="utf-8"))
assert cond["test_open"]["count"] == 1  # 열람 횟수 그대로인지

TOL, CAP = 20, 125  # T7(±20, 20 포함, eval/evaluate.py 62행), 정답 125 상한
tp["err"] = tp.rul_pred - tp.rul_true_capped          # + = 늦은 예측
tp["hit"] = tp.err.abs() <= TOL                       # 반올림 전 값으로 판정
tp["hit_unc"] = (tp.rul_pred - tp.rul_true).abs() <= TOL

# ---- 자체 점검 (기존 값과 같은지) ----
N = {"FD001": 100, "FD002": 259, "FD003": 100, "FD004": 248}
assert len(tp) == 707 and tp.subset.value_counts().to_dict() == N
assert not tp[["subset", "unit"]].duplicated().any()
for s, g in tp.groupby("subset"):
    assert list(g.unit) == list(range(1, N[s] + 1))   # TEST[s][i] = unit i+1
    assert g.hit.sum() == rh.loc[s, "test_hit_capped_n"] and g.hit_unc.sum() == rh.loc[s, "test_hit_uncapped_n"]
    assert abs(np.sqrt((g.err ** 2).mean()) - er.loc[s, "rmse"]) < 1e-9
    assert abs(np.sqrt(((g.rul_pred_ridge - g.rul_true_capped) ** 2).mean()) - er.loc[s, "ridge_rmse"]) < 1e-9
    assert abs(np.sqrt(((g.rul_pred_dummy - g.rul_true_capped) ** 2).mean()) - er.loc[s, "dummy_rmse"]) < 1e-9
    assert g.rul_pred_dummy.nunique() == 1 and g.ae_threshold.nunique() == 1
    assert abs(g.ae_threshold.iloc[0] - cond["models"][s]["ae_threshold"]) < 1e-12
assert [tp.groupby("subset").hit.sum()[s] for s in N] == [89, 218, 91, 210]
assert tp.hit.sum() == 608 and tp.hit_unc.sum() == 509
assert round(np.sqrt((tp.err ** 2).mean()), 2) == 13.34 and abs(np.sqrt((tp.err ** 2).mean()) - er.loc["전체", "rmse"]) < 1e-9
assert round(np.sqrt(((tp.rul_pred - tp.rul_true) ** 2).mean()), 2) == 23.23
assert (tp.ae_alarm == tp.ae_first_alarm_cycle.notna()).all() and tp.ae_alarm.sum() == 156
assert (tp.base_alarm == tp.base_first_alarm_cycle.notna()).all() and tp.base_alarm.sum() == 230
assert tp.short_obs.sum() == 19 and tp.out_of_range.sum() == 80 and not (tp.short_obs & tp.out_of_range).any()
assert (tp.short_obs == (tp.obs_len <= 32)).all() and (tp.rul_true > CAP).sum() == 150
assert ((tp.err.abs() - TOL).abs() > 1e-9).all()  # |오차| 정확히 20인 엔진 없음(≤·< 같음)

# ---- data.js TEST와 같은 엔진·같은 값인지 (읽기만) ----
line = next(l for l in open(os.path.join(HERE, "data.js"), encoding="utf-8") if l.startswith("window.TEST = "))
TEST = json.loads(line[len("window.TEST = "):].rstrip().rstrip(";"))
for s, g in tp.groupby("subset"):
    for x, r in zip(TEST[s], g.itertuples()):
        assert x[0] == r.rul_true and x[1] == r.rul_true_capped and abs(x[2] - r.rul_pred) < 1e-3 and abs(x[3] - r.rul_pred_ridge) < 1e-3
        assert x[4] == r.short_obs and x[5] == r.out_of_range

def num(v):
    return None if pd.isna(v) else int(v)

COLS = ["unit", "obs_len", "short_obs", "out_of_range", "n_oor_rows", "rul_pred", "rul_pred_ridge", "rul_true", "rul_true_capped",
        "err", "hit20", "hit20_uncapped", "ae_first_alarm_cycle", "base_first_alarm_cycle", "last_recon_error"]
ENG6, META6 = {}, {}
for s, g in tp.groupby("subset"):
    ENG6[s] = [[int(r.unit), int(r.obs_len), bool(r.short_obs), bool(r.out_of_range), int(r.n_oor_rows),
                float(r.rul_pred), float(r.rul_pred_ridge), int(r.rul_true), int(r.rul_true_capped),
                float(r.err), bool(r.hit), bool(r.hit_unc), num(r.ae_first_alarm_cycle), num(r.base_first_alarm_cycle),
                float(r.last_recon_error)] for r in g.itertuples()]
    META6[s] = {"n": len(g), "rul_pred_dummy": round(float(g.rul_pred_dummy.iloc[0]), 3),
                "ae_threshold": round(float(g.ae_threshold.iloc[0]), 4),
                "train_range_cycle": cond["models"][s]["train_range_cycle"], "rul_model": cond["models"][s]["rul_model"],
                "seed": cond["models"][s]["seed"], "hit20_n": int(g.hit.sum()), "hit20_uncapped_n": int(g.hit_unc.sum())}
# 엔진별 값은 원값 저장(2026-12-10 수정: 3·4자리 자르면 화면 재반올림이 csv와 끝자리 1 달라짐). 적중 표시가 판정과 같은지
assert all((abs(x[9]) <= TOL) == x[10] for v in ENG6.values() for x in v)
assert len(COLS) == len(ENG6["FD001"][0]) == 15
# csv를 화면 자릿수로 반올림한 값 == data6.js 값을 같은 자릿수로 반올림한 값 (707대 전부)
for s, g in tp.groupby("subset"):
    for x, r in zip(ENG6[s], g.itertuples()):
        assert round(x[5], 1) == round(r.rul_pred, 1) and round(x[6], 1) == round(r.rul_pred_ridge, 1)
        assert round(x[14], 3) == round(r.last_recon_error, 3) and round(x[9], 1) == round(r.err, 1)

# ---- 자동 재생 샘플 3대 (FD001). 규칙은 값을 보기 전에 정함: 03_김파고_data6.md ----
# 해석 보류 집단(짧은 관측·학습 범위 밖)을 빼고 unit 번호가 가장 작은 엔진을 차례로:
# ① ±20 안 & 실제 ≤ 125, ② ±20 밖, ③ 실제 > 125 (①② 와 겹치지 않게)
f1 = tp[(tp.subset == "FD001") & ~tp.short_obs & ~tp.out_of_range]
u1 = int(f1[f1.hit & (f1.rul_true <= CAP)].unit.min())
u2 = int(f1[~f1.hit].unit.min())
u3 = int(f1[(f1.rul_true > CAP) & ~f1.unit.isin([u1, u2])].unit.min())
SAMPLE6 = {"subset": "FD001", "units": [u1, u2, u3],
           "rule": "FD001에서 짧은 관측·학습 범위 밖을 빼고 unit 번호 순 첫 엔진: ±20 안(실제 ≤125) / ±20 밖 / 실제 >125"}

with open(OUT, "w", encoding="utf-8") as f:
    f.write("// 6장 엔진별 값. 만든 스크립트: build_data6.py. 출처: eval/test_predictions.csv(저장 파일), eval/test_conditions.json\n")
    for name, obj in [("COLS6", COLS), ("ENG6", ENG6), ("META6", META6), ("SAMPLE6", SAMPLE6)]:
        f.write(f"window.{name} = {json.dumps(obj, ensure_ascii=False, separators=(',', ':'))};\n")
print("data6.js", os.path.getsize(OUT), "bytes;", {s: len(v) for s, v in ENG6.items()}, "샘플", SAMPLE6["units"])
for u in SAMPLE6["units"]:
    print(ENG6["FD001"][u - 1])
print("ALL ASSERTS PASSED")
