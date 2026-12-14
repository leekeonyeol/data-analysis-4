# =====================================================================
#  유리공정 HTML용 glass_data.js 만들기 (김파고, 2026-12-14) — 1~7장 장면 값
# =====================================================================
# 방식: C-MAPSS html/build_data6.py 와 같다. 값은 파일에서 그대로 옮기고 assert로 기존 숫자와 대조, 출력 파일이 있으면 멈춘다.
# 읽는 파일(읽기만): prep/input_columns.csv·targets.csv·fitval_prep.csv·events_r1.csv·test_inputs.csv(입력만)·prep_log.txt,
#   liveline.csv(머리 줄·time_stamp·원료 물성 12컬럼만 — common.load가 읽는 것과 같음, 1단 출력 컬럼은 안 읽음),
#   model/cv_choice.json·final_val.csv·val_predictions.csv·val_ae_flags.csv·models/*.joblib,
#   eval/test_summary_run2.csv·test_predictions_run2.csv·test_ae_flags_run2.csv(저장된 test 결과).
# 읽지 않는 파일: prep/test_labels_locked.csv(test 정답 원본). 재학습 없음. test 정답 재열람 없음.
# 새로 계산하는 것: predict.run_history(저장 모델) 예측·학습 범위 밖 수·재구성 오차 → 저장 파일과 assert 대조,
#   10초 평균·60초 표본·집계(최소·최대·개수)뿐.
# 실행: python -W ignore -X utf8 build_glass_data.py
# 2판(2026-12-14, 김따짐 HTML 비판 review/03 반영, 03 결정 20): 측정 구역 무리 정도 높음, 6장 지점별 10초 평균·오차 선·화면 사실,
#   7장 유지·실제·예측을 10초 평균(소수 둘째 자리)으로, 학습 종료 시점별 범위 이탈 시간·확장 창 새 극값 수. 새 계산은 입력값·저장 파일만 씀.
# 3판(2026-12-14, 03 결정 27): 7장 경보 패널 G_ALARM7. 235칸마다 지점 9곳 실제 값 10초 평균(G_TRY7 y_p0와 같은 방식·칸)을
#   README A1 허용 범위(prep/targets.csv err_median·mad, fit 재계산 assert)로 판정. 1σ 주의·2σ 경고 = 설명용 기준, 3σ 위험 = A1.
#   test 값은 eval/test_predictions_run2.csv y만(잠근 정답 파일 안 읽음). 1초 값은 js에 안 넣음.
import io
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "glass_data.js")
if os.path.exists(OUT):
    raise SystemExit("glass_data.js가 이미 있음 - 덮어쓰지 않는다(지우고 다시 실행)")
sys.path.insert(0, os.path.join(ROOT, "model"))
from common import (FIT_END, H, N_BLOCKS, PURGE, VAL_END, features, folds, label, load)  # noqa: E402
from predict import load_bundles, run_history  # noqa: E402

P = lambda *a: os.path.join(ROOT, *a)
inp = pd.read_csv(P("prep", "input_columns.csv"))
tg = pd.read_csv(P("prep", "targets.csv"))
fv, main_in, all_in = load()
te = pd.read_csv(P("prep", "test_inputs.csv"))
assert "Stage1.Output.Measurement0.U.Actual" not in te.columns          # test 입력 파일에 정답 없음
pts, aeb = load_bundles()
ch = json.load(open(P("model", "cv_choice.json"), encoding="utf-8"))
fval = pd.read_csv(P("model", "final_val.csv"))
vp = pd.read_csv(P("model", "val_predictions.csv"))
vf = pd.read_csv(P("model", "val_ae_flags.csv"))
ts_ = pd.read_csv(P("eval", "test_summary_run2.csv"))
tp = pd.read_csv(P("eval", "test_predictions_run2.csv"))
tf = pd.read_csv(P("eval", "test_ae_flags_run2.csv"))
log = io.open(P("prep", "prep_log.txt"), encoding="utf-8").read()
r4 = lambda v: None if pd.isna(v) else round(float(v), 4)

# =====================================================================
# 1~2장: 기간·행 수·구역↔컬럼
# =====================================================================
cols = list(pd.read_csv(P("liveline.csv"), nrows=0).columns)
stamp = pd.to_datetime(pd.read_csv(P("liveline.csv"), usecols=["time_stamp"]).time_stamp)
gap = stamp.diff().dt.total_seconds().value_counts().to_dict()
assert len(cols) == 116 and len(stamp) == 14088 and gap == {1.0: 14059, 0.0: 14, 2.0: 14}
assert str(stamp.iloc[0]) == "2019-03-06 10:52:33" and str(stamp.iloc[-1]) == "2019-03-06 14:47:20"
assert "결측 칸: 0 / 숫자로 안 읽히는 칸: 0 / 완전 중복 행: 0 / time_stamp 뺀 중복: 0" in log
G_META = {"rows": 14088, "cols": 116, "data_cols": 115, "start": "2019-03-06 10:52:33", "end": "2019-03-06 14:47:20",
          "span_sec": int((stamp.iloc[-1] - stamp.iloc[0]).total_seconds()), "gap_sec": {"1": 14059, "0": 14, "2": 14},
          "received": "2026-12-11", "source": "Liveline Technologies, Kaggle \"Multi-stage continuous-flow manufacturing process\"",
          "n_points": 15, "n_eligible": 9, "n_eval_test": 8, "n_inputs": 36, "n_features": 108, "h_sec": H}
assert G_META["span_sec"] == 14087

# 컬럼 번호 = liveline.csv 위치(time_stamp = 0). README 전제 표와 같은 번호.
def rng(a, b):
    return [cols[i] for i in range(a, b + 1)]
used = set(main_in)
ZDEF = [  # id, 이름, 컬럼 번호 범위들, 무리 정도, 범위
    ("z1", "원료 투입(3계통)", [(3, 38)], "높음", "분석"),
    ("z2", "용해로", [(39, 39)], "높음", "분석"),
    ("z3", "청징조", [(40, 40)], "높음", "분석"),
    ("z4", "교반조", [(41, 41)], "높음", "분석"),
    ("z5", "성형부(퓨전)", [], "-", "분석"),
    ("z6", "성형 직후 측정", [(42, 71)], "높음", "분석"),   # 2판: 값 0~33mm가 유리 판과 안 맞음(김따짐 HTML 3번, 03 결정 20)
    ("z7", "서냉·절단", [(72, 85), (86, 115)], "중간", "범위 밖"),
]
G_ZONES = []
for zid, name, rs, burden, scope in ZDEF:
    cc = [c for a, b in rs for c in rng(a, b)]
    G_ZONES.append({"id": zid, "name": name, "col_ranges": [[a, b] for a, b in rs], "n_cols": len(cc),
                    "n_model_inputs": sum(c in used for c in cc), "burden": burden, "scope": scope,
                    "orig": {"z1": "Machine1~3 원료 물성 4 + 공정 변수 8 (각 12개)", "z2": "FirstStage.CombinerOperation.Temperature1",
                             "z3": "FirstStage.CombinerOperation.Temperature2", "z4": "FirstStage.CombinerOperation.Temperature3",
                             "z5": "대응 컬럼 없음", "z6": "Stage1.Output 15개 지점 Actual·Setpoint (mm)",
                             "z7": "Machine4·5(72~85) + Stage2.Output 15개 지점(86~115)"}[zid]})
assert [z["n_cols"] for z in G_ZONES] == [36, 1, 1, 1, 0, 30, 44]
assert [z["n_model_inputs"] for z in G_ZONES] == [33, 1, 1, 1, 0, 0, 0] and sum(z["n_model_inputs"] for z in G_ZONES) == 36
assert cols[39].startswith("FirstStage.CombinerOperation.Temperature1") and cols[41].startswith("FirstStage.CombinerOperation.Temperature3")
assert all(c.startswith("Stage1.Output") for c in rng(42, 71)) and all(c.startswith("Machine4") for c in rng(72, 78))
assert all(c.startswith("Machine5") for c in rng(79, 85)) and all(c.startswith("Stage2.Output") for c in rng(86, 115))
G_ENV = {"col_ranges": [[1, 2]], "names": rng(1, 2), "where": "건물 벽 환경 센서(공장 온도·습도)", "burden": "낮음",
         "model": "주 모델에서 뺌(R9)"}
assert set(rng(1, 2)) == {"AmbientConditions.AmbientHumidity.U.Actual", "AmbientConditions.AmbientTemperature.U.Actual"}

# =====================================================================
# 3장: 노드별 입력/작동 과정/출력에 붙일 컬럼 범위(fit 최소~최대, 단위 미상)
# =====================================================================
GROUP_KO = {"raw": "원료 물성", "proc": "공정 변수", "combiner": "결합부 온도", "ambient": "주변 환경"}
def gkey(g):
    return "raw" if g.endswith("_raw") else "proc" if g.endswith("_proc") else g
inp["gk"] = inp.group.map(gkey)
inp["machine"] = inp.column.str.extract(r"^Machine(\d)")[0].fillna("-")
G_INPUTS = [{"col": r.column, "no": cols.index(r.column), "group": GROUP_KO[r.gk], "machine": r.machine,
             "fit_min": r4(r.fit_min), "fit_max": r4(r.fit_max), "fit_nunique": int(r.fit_nunique), "used_main": r.column in used,
             "drop": ("fit 상수" if not r.use else "주 모델 제외(R9)" if r.column not in used else ""),
             "val_out_rows": int(r.val_out_of_fit_range), "test_out_rows": int(r.test_out_of_fit_range)}
            for r in inp.itertuples()]
assert len(G_INPUTS) == 41 and sum(x["used_main"] for x in G_INPUTS) == 36
# 저장 모델의 학습 범위(fit 8,452행 min~max)가 input_columns.csv 와 같은지
lo, hi = aeb["train_lo"], aeb["train_hi"]
for x in G_INPUTS:
    if x["used_main"]:
        assert abs(lo[x["col"]] - x["fit_min"]) < 1e-3 and abs(hi[x["col"]] - x["fit_max"]) < 1e-3, x["col"]
tg["missing_cells"] = tg[["n_zero", "n_neg_tiny", "n_neg_clear", "n_pos_tiny"]].sum(axis=1)
G_POINTS = [{"point": int(r.point), "setpoint": r.setpoint, "fit_rows": int(r.fit_rows), "missing_rate": r4(r.zero_rate),
             "missing_cells": int(r.missing_cells), "fit_min": r4(r.nz_min), "fit_median": r4(r.nz_median), "fit_max": r4(r.nz_max),
             "eligible": bool(r.eligible), "representative": bool(r.representative)} for r in tg.itertuples()]
assert [p["point"] for p in G_POINTS if p["eligible"]] == [0, 1, 2, 3, 4, 8, 9, 10, 13]
assert tg.loc[1, "fit_rows"] == 8396 and abs(tg.loc[1, "zero_rate"] - 0.1725) < 1e-9 and int(tg.missing_cells.sum()) == 26375
G_NODES3 = [
    {"id": "01", "name": "원료 투입", "in_cols": "Machine1~3 원료 물성 12(3 fit 상수) + 공정 변수 24", "n_cols": 36, "n_used": 33,
     "out": "투입 원료(데이터 없음)", "unit": "단위 미상"},
    {"id": "02", "name": "용해로", "in_cols": "Combiner 온도1(39)", "n_cols": 1, "n_used": 1, "unit": "단위 미상(°C로 쓰지 않음)"},
    {"id": "03", "name": "청징조", "in_cols": "Combiner 온도2(40)", "n_cols": 1, "n_used": 1, "unit": "단위 미상(°C로 쓰지 않음)"},
    {"id": "04", "name": "교반조", "in_cols": "Combiner 온도3(41)", "n_cols": 1, "n_used": 1, "unit": "단위 미상(°C로 쓰지 않음)"},
    {"id": "05", "name": "성형부", "in_cols": "대응 컬럼 없음", "n_cols": 0, "n_used": 0, "unit": "-"},
    {"id": "06", "name": "성형 직후 측정", "in_cols": "1단 출력 15개 Actual + Setpoint(42~71)", "n_cols": 30, "n_used": 0,
     "targets": 9, "unit": "mm"},
    {"id": "tail", "name": "서냉·절단(범위 밖)", "in_cols": "Machine4·5 14 + 2단 출력 30(72~115)", "n_cols": 44, "n_used": 0, "unit": "2단 출력만 mm"},
]

# =====================================================================
# 4장: 데이터 흐름 노드표(실제 코드 단계만) — 행·열 수는 파일에서 확인
# =====================================================================
assert "처리 전후 행: 14088 -> 14088 (지운 행 0)" in log and "처리 전후 컬럼: 116 -> 73 (fit+val) / 58 (test 입력) / 16 (test 라벨)" in log
assert "입력 후보 남은 수: 38" in log and "적격 지점: [0, 1, 2, 3, 4, 8, 9, 10, 13] (9개) / 대표 지점(P6): 0" in log
assert fv.shape[0] == 11270 and te.shape == (2818, 58)
assert (fv.part == "fit").sum() == 8452 and (fv.part == "val").sum() == 2818
tr = fv.iloc[:FIT_END]
Xfit = features(tr, main_in)
assert Xfit.shape == (8452, 108) and list(Xfit.columns) == pts[0]["features"]
c1 = "FirstStage.CombinerOperation.Temperature1.U.Actual"
feat_ex = {k: [r4(Xfit[f"{c1}|{k}"].min()), r4(Xfit[f"{c1}|{k}"].max())] for k in ("cur", "m60", "m300")}
fit_label_n = {int(k): int(label(tr, k).notna().sum()) for k in pts}
for k, b in pts.items():
    assert abs(label(tr, k).mean() - b["label_mean"]) < 1e-9    # 저장 번들 학습 라벨과 같은지
p0 = next(p for p in G_POINTS if p["point"] == 0)
G_FLOW4 = [
    {"id": "01", "step": "원본 복사", "code": "make_csv.py", "in": "raw/continuous_factory_process.csv", "do": "바이트 그대로 복사, SHA-256 대조",
     "out": "liveline.csv", "next": "02", "before": [14088, 116], "after": [14088, 116], "example": "SHA-256 원본 = 복사본"},
    {"id": "02", "step": "점검", "code": "prep/preprocess.py 1절", "in": "liveline.csv", "do": "결측·문자 숫자·중복·시간 간격 확인",
     "out": "(파일 없음, prep_log.txt 1절)", "next": "03", "before": [14088, 116], "after": [14088, 116],
     "example": "결측 0 · 중복 0 · 간격 1초 14,059번 / 0초 14번 / 2초 14번"},
    {"id": "03", "step": "시간 나누기·표시", "code": "prep/preprocess.py 2절", "in": "liveline.csv", "do": "앞 60%·20%·20%로 fit·val·test, setpoint 0 행 표시",
     "out": "part·sp_zero 컬럼", "next": "04", "before": [14088, 116], "after": [14088, 116],
     "example": "fit 8,452 / val 2,818 / test 2,818행, setpoint 0 행 56개(지우지 않음)"},
    {"id": "04", "step": "입력 고르기", "code": "prep/preprocess.py 3절", "in": "컬럼 1~41", "do": "fit에서 값이 하나뿐인 컬럼 제외",
     "out": "입력 후보 38개", "next": "05", "before_cols": 41, "after_cols": 38, "example": "Machine1 원료 물성 1·2·4 제외(fit 상수)"},
    {"id": "05", "step": "측정 누락 처리·지점 고르기", "code": "prep/preprocess.py 4절", "in": "1단 출력 15개(fit)",
     "do": "0.001mm 이하 = 누락(빈 값), 누락 20% 이하 등 3조건으로 적격", "out": "적격 9개(대표 0)", "next": "06",
     "before_cols": 15, "after_cols": 9, "example": f"fit 누락 처리 칸 {int(tg.missing_cells.sum()):,}칸, 지점 0은 {p0['missing_cells']}칸"},
    {"id": "06", "step": "저장(test 정답 잠금)", "code": "prep/preprocess.py 6절", "in": "위 결과", "do": "test 정답은 따로 잠근 파일로",
     "out": "fitval_prep.csv · test_inputs.csv · test_labels_locked.csv", "next": "07",
     "files": {"fitval_prep.csv": [11270, 73], "test_inputs.csv": [2818, 58], "test_labels_locked.csv": [2818, 16]}},
    {"id": "07", "step": "입력 확정·정답 만들기", "code": "model/common.py load·label·valid_y", "in": "fitval_prep.csv + events_r1.csv",
     "do": "습도·주변 온도 제외(R9), 정답 = 60초 뒤 측정값, 누락 앞뒤 5초 제외",
     "out": "입력 36개, 지점별 정답", "next": "08", "before_cols": 38, "after_cols": 36,
     "example": f"지점 0 fit 정답 {fit_label_n[0]:,}행(8,452행 중)", "events_r1_from": "prep/review_checks.py(A4 정상 행·val_eval)"},
    {"id": "08", "step": "창 피처", "code": "model/common.py features", "in": "입력 36개", "do": "현재 값 + 과거 60초·300초 평균(미래 안 씀)",
     "out": "피처 108개", "next": "5장", "before_cols": 36, "after_cols": 108,
     "example": {"col": c1, "fit_min_max": feat_ex, "unit": "단위 미상"}},
]

# =====================================================================
# 5장: 데이터 나누기 띠·지도/비지도·지표
# =====================================================================
fd = folds()
edges = np.linspace(0, FIT_END, N_BLOCKS + 1).astype(int).tolist()
assert edges == [0, 1690, 3380, 5071, 6761, 8452]
G_SPLIT = {
    "fit": [0, FIT_END - 1], "val": [FIT_END, VAL_END - 1], "val_purge": [FIT_END, FIT_END + PURGE - 1],
    "val_eval": [FIT_END + PURGE, VAL_END - 1], "test": [VAL_END, 14087], "test_purge": [VAL_END, VAL_END + PURGE - 1],
    "test_eval": [VAL_END + PURGE, 14087], "rows": {"fit": 8452, "val": 2818, "test": 2818, "val_eval": 2458, "test_eval": 2458},
    "blocks": edges,
    "folds": [{"fold": i, "train_t_lt": a, "check": [b, c - 1]} for i, a, b, c in fd],
    "purge": PURGE, "h": H, "test_opened": 2, "test_opened_note": "1회차는 코드 오류로 성능 미계산"}
assert len(vf) == 2458 and vf.t.min() == 8812 and vf.t.max() == 11269 and len(tf) == 2458 and tf.t.min() == 11630 and tf.t.max() == 14087
assert G_SPLIT["folds"][0] == {"fold": 1, "train_t_lt": 1270, "check": [2050, 3319]}
fr = fval.set_index("point")
sr = ts_.set_index("point")
G_LEARN5 = {
    "supervised": {"model": "HistGradientBoostingRegressor(지점별 9개)", "label": "60초 뒤 1단 측정값(mm)", "n_features": 108,
                   "train_rows_fit": fit_label_n, "settings": {k: ch["hgb"][k] for k in ch["hgb"]}, "loss": "absolute_error",
                   "max_iter": 300, "seed": 42},
    "unsupervised": {"model": "오토인코더(MLPRegressor 16-4-16, tanh)", "label": "정답 안 씀", "n_inputs": 36,
                     "train_rows": int(fv.a4_normal.iloc[:FIT_END].sum()), "threshold": r4(aeb["threshold"]), "run_sec": int(aeb["run"]),
                     "flag_val": float(vf.ae_flag.mean()), "flag_test": float(tf.ae_flag.mean()),
                     "rule_val": float(vf.rule_flag.mean()), "rule_test": float(tf.rule_flag.mean()), "note": "표시용 · 성능 판정 없음"},
    "metrics": {
        "MAE": {"p0_val": {"hgb": r4(fr.loc[0, "mae_hgb"]), "persist": r4(fr.loc[0, "mae_persist"])},
                "p0_test": {"hgb": r4(sr.loc[0, "mae_hgb"]), "persist": r4(sr.loc[0, "mae_persist"])}, "unit": "mm"},
        "skill": {"formula": "1 − MAE(HGB) / MAE(직전 값 유지)", "test_positive": int((ts_.skill_hgb > 0).sum()),
                  "test_n": int(ts_.skill_hgb.notna().sum()), "val_positive": int((fval.skill_hgb > 0).sum()), "val_n": len(fval),
                  "show": "부호만(0보다 작음 = 유지를 못 이김). 크기 숫자는 화면에 싣지 않음(03 결정 8)"},
        "r14": {"rule_ga": "지점 0: MAE(HGB) ≤ 0.9 × MAE(유지) 이고 MAE(HGB) < MAE(Ridge)", "rule_na": "8개 지점 기술점수 평균 ≥ 0.10 이고 과반 지점 > 0",
                "set_when": "val·모델 결과 보기 전(README R14)", "test_ga": {"hgb": r4(sr.loc[0, "mae_hgb"]), "line": r4(0.9 * sr.loc[0, "mae_persist"]), "pass": False},
                "test_na": {"positive": int((ts_.skill_hgb > 0).sum()), "n": int(ts_.skill_hgb.notna().sum()), "pass": False},
                "note": "합격선 두 조건 중 하나만 못 넘어도 미달. 부호(0보다 큰 지점 0/8)만으로 미달이 정해져 평균 크기(추정)는 화면에 안 씀"},
        "CI": {"what": "HGB − 유지 MAE 차이의 95% 구간", "how": "300초 블록 부트스트랩 1,000회, SEED 42",
               "p0_test": [r4(sr.loc[0, "diff_ci_lo"]), r4(sr.loc[0, "diff_ci_hi"])], "n_blocks": int(sr.loc[0, "n_blocks"])}},
    "example_window": "G_PRED6.series 앞 12점(test 평가 처음 2분, 10초 평균)"}
assert G_LEARN5["unsupervised"]["train_rows"] == 7940 and abs(aeb["threshold"] - 0.8798) < 5e-5
assert G_LEARN5["unsupervised"]["flag_test"] == 1.0 and G_LEARN5["unsupervised"]["flag_val"] == 1.0
assert G_LEARN5["metrics"]["skill"]["test_positive"] == 0 and G_LEARN5["metrics"]["skill"]["test_n"] == 8
assert G_LEARN5["metrics"]["skill"]["val_positive"] == 0
assert G_LEARN5["metrics"]["MAE"]["p0_val"] == {"hgb": 0.1105, "persist": 0.0845}
assert G_LEARN5["metrics"]["MAE"]["p0_test"] == {"hgb": 0.0899, "persist": 0.0264}

# =====================================================================
# 6장: 06_김파고_6장값.md 값 그대로
# =====================================================================
s0 = tp[tp.point == 0].sort_values("t").reset_index(drop=True)
assert len(s0) == 2398 and s0.t.min() == 11630 and s0.t.max() == 14027 and (s0.t.diff().dropna() == 1).all()
assert abs(np.abs(s0.y - s0.persist).mean() - sr.loc[0, "mae_persist"]) < 1e-12 and abs(np.abs(s0.y - s0.hgb).mean() - sr.loc[0, "mae_hgb"]) < 1e-12
s0["bin"] = (s0.t - 11630) // 10
b10 = s0.groupby("bin").agg(t=("t", "first"), n=("t", "size"), y=("y", "mean"), persist=("persist", "mean"), hgb=("hgb", "mean"))
assert len(b10) == 240 and b10.n.iloc[-1] == 8 and (b10.n.iloc[:-1] == 10).all()
assert round(np.abs(b10.y - b10.persist).mean(), 4) == 0.0165 and round(np.abs(b10.y - b10.hgb).mean(), 4) == 0.0896
assert tuple(round(v, 2) for v in pts[0]["y_range"]) == (12.26, 13.45)
def cls(lo_):
    return "걸침" if lo_ <= 0 else "0에 붙음" if lo_ < 0.01 else "뚜렷"
PT6 = []
for r in ts_.itertuples():
    if r.n_rows == 0:
        PT6.append({"point": int(r.point), "n_rows": 0, "status": "평가 불가", "text": "측정 누락 96%로 평가 불가"})
        continue
    PT6.append({"point": int(r.point), "n_rows": int(r.n_rows), "mae_persist": r4(r.mae_persist), "mae_hgb": r4(r.mae_hgb),
                "diff": r4(r.diff_hgb_persist), "ci": [r4(r.diff_ci_lo), r4(r.diff_ci_hi)], "hgb_worse": bool(r.mae_hgb > r.mae_persist),
                "class": cls(r.diff_ci_lo)})
assert {p["point"]: p["class"] for p in PT6 if "class" in p} == {0: "뚜렷", 2: "뚜렷", 3: "0에 붙음", 4: "뚜렷", 8: "0에 붙음",
                                                                 9: "걸침", 10: "뚜렷", 13: "뚜렷"}
assert all(p["hgb_worse"] for p in PT6 if "class" in p)
assert round(sr.loc[2, "mae_ridge"], 2) == 71.27
# ---- 2판: 지점별 10초 평균(같은 격자: 11,630초부터 10초, 240칸), 오차 선 = 칸 안 1초 절대 오차의 평균(행 가중 평균 = MAE)
def bins10(g):
    g = g.assign(bin=(g.t - 11630) // 10, ep=(g.y - g.persist).abs(), eh=(g.y - g.hgb).abs())
    a = g.groupby("bin").agg(n=("t", "size"), y=("y", "mean"), persist=("persist", "mean"), hgb=("hgb", "mean"), ep=("ep", "mean"), eh=("eh", "mean"))
    return a.reindex(range(240))
SER_PTS, AX_PTS, LAST_PTS = {}, {}, {}
for k, g in tp.groupby("point"):
    a = bins10(g)
    assert abs((a.ep * a.n).sum() / a.n.sum() - sr.loc[k, "mae_persist"]) < 1e-9 and abs((a.eh * a.n).sum() / a.n.sum() - sr.loc[k, "mae_hgb"]) < 1e-9
    SER_PTS[int(k)] = [[11630 + 10 * int(i), None if pd.isna(r.n) else int(r.n), r4(r.y), r4(r.persist), r4(r.hgb), r4(r.ep), r4(r.eh)] for i, r in a.iterrows()]
    lv = a[["y", "persist", "hgb"]].stack()
    AX_PTS[int(k)] = {"level": [float(np.floor(lv.min() * 20) / 20), float(np.ceil(lv.max() * 20) / 20)],
                      "err_max": float(np.ceil(a[["ep", "eh"]].max().max() * 20) / 20)}
    LAST_PTS[int(k)] = {"n": None if pd.isna(a.n.iloc[-1]) else int(a.n.iloc[-1]), "y_prev": r4(a.y.iloc[-2]), "y_last": r4(a.y.iloc[-1])}
assert sorted(SER_PTS) == [0, 2, 3, 4, 8, 9, 10, 13] and all(len(v) == 240 for v in SER_PTS.values())
assert [r[2:5] for r in SER_PTS[0]] == [[r4(r.y), r4(r.persist), r4(r.hgb)] for r in b10.itertuples()]   # 지점 0 = 기존 series
tail0 = s0[s0.t >= 14010][["t", "y"]]
assert tail0.y.iloc[0] == 12.90 and tail0.y.iloc[-1] == 12.58 and (s0.t.max() + H) == 14087   # 끝 낙하는 실제 기록값(누락 0.001 이하 아님)
# ---- 2판: 화면에 올릴 사실(김따짐 HTML 1번) — 값은 저장 파일에서
dum_lt = ts_.loc[ts_.mae_dummy < ts_.mae_hgb, "point"].astype(int).tolist()
dum_lt_val = fval.loc[fval.mae_dummy < fval.mae_hgb, "point"].astype(int).tolist()
lot_seen_worse = ts_.loc[ts_.mae_hgb_lot_seen > ts_.mae_persist_lot_seen, "point"].astype(int).tolist()
lot_new_worse = ts_.loc[ts_.mae_hgb_lot_new > ts_.mae_persist_lot_new, "point"].astype(int).tolist()
ar_worse = int((fval["mae_hgb+ar"] > fval.mae_persist).sum())
assert dum_lt == [0, 2, 3, 9, 10] and dum_lt_val == [0, 3, 8, 9, 10]
assert lot_seen_worse == [0, 2, 3, 4, 8, 9, 10, 13] and lot_new_worse == [0, 2, 3, 4, 8, 10, 13] and ar_worse == 9 == len(fval)
FACTS6 = {
    "dummy": {"value": f"{len(dum_lt)}/8", "points": dum_lt, "val_points": dum_lt_val, "grade": "사실(계산)",
              "text": "학습 평균만 내는 예측(Dummy)도 8곳 중 5곳에서 HGB보다 오차가 작았다.", "source": "eval/test_summary_run2.csv mae_dummy·mae_hgb"},
    "lot_seen": {"value": f"{len(lot_seen_worse)}/8", "rows_p0": int(sr.loc[0, "n_lot_seen"]), "new_value": f"{len(lot_new_worse)}/8", "grade": "추정",
                 "text": "본 적 있는 원료 구간에서도 8곳 모두 HGB 오차가 유지보다 컸다(추정).", "source": "eval/test_summary_run2.csv mae_*_lot_seen"},
    "ar": {"value": f"{ar_worse}/{len(fval)}", "grade": "추정", "where": "val만(실험 기록 판, test 안 잼)",
           "mae_p0": {"ar": r4(fval.loc[0, "mae_hgb+ar"]), "persist": r4(fval.loc[0, "mae_persist"])},
           "text": "직전 측정값을 넣은 판도 확인 구간(val) 9곳 모두 유지보다 오차가 컸다(추정).", "source": "model/final_val.csv mae_hgb+ar"},
    "why_no_ar": {"grade": "사실(결정 기록 P9, 모델링 전)", "text": "직전 측정값은 일부러 입력에서 뺐다. 측정 전에 공정 값만으로 미리 아는 예측이 목표였다.",
                  "assumption": "측정기가 없거나 늦는 상황을 가정했고, 그 상황은 이 데이터로 검증하지 않았다.", "source": "README P9·미완 숨은 가정"},
    "ridge_cause": {"grade": "해석 보류", "text": "Ridge가 크게 틀린 원인은 확인하지 않았다(해석 보류).", "source": "README R14 판정(test)"},
    "raw_time": {"grade": "사실(원본에 없음) — 한계", "text": "원료 물성 9칸은 언제 기록됐는지 원본에 없다. 측정 뒤에 몰아 적은 값이면 결과가 달라진다.",
                 "source": "README 누수 판단 기록·미완 475행"}}
G_PRED6 = {
    "title": "앞 141분으로 학습해 고정한 HGB는 뒤 47분에서 평가 가능한 8개 지점 모두 직전 값 유지보다 오차가 컸다.",
    "series_cols": ["t", "y", "persist", "hgb"], "series_note": "지점 0, 10초 평균(마지막 점 8초), t = 구간 첫 예측 시점(초), y = t+60 실제",
    "series": [[int(r.t), r4(r.y), r4(r.persist), r4(r.hgb)] for r in b10.itertuples()],
    "y_axis": [12.26, 13.45], "y_axis_note": "fit 정답 범위(point0.joblib y_range)",
    "p0": {"persist": 0.026, "hgb": 0.090, "persist_raw": r4(sr.loc[0, "mae_persist"]), "hgb_raw": r4(sr.loc[0, "mae_hgb"])},
    "points": PT6, "ridge_p2": 71.27,
    "out_of_range": {"val": [int(vf.n_out.min()), int(vf.n_out.median()), int(vf.n_out.max()), len(vf), int((vf.n_out >= 1).sum())],
                     "test": [int(tf.n_out.min()), int(tf.n_out.median()), int(tf.n_out.max()), len(tf), int((tf.n_out >= 1).sum())],
                     "cols": "min·중앙·최대·평가 행·범위 밖 ≥1 행", "minutes": round((len(vf) + len(tf)) / 60),
                     "bar_names": ["최소", "중앙값", "최대"], "bar_unit": "1초 행마다 센 개수(36개 중), 평가 행 val 2,458 · test 2,458",
                     "sentence": "뒤 약 82분(val·test 평가 행 합계)은 모든 시점에 학습 범위(칸별 최소~최대) 밖 입력이 1개 이상 있었다."},
    "excluded_points": [5, 6, 7, 11, 12, 14],
    "source": "출처: eval/test_summary_run2.csv, eval/test_predictions_run2.csv(10초 평균)",
    "series_pts_cols": ["t", "n", "y", "persist", "hgb", "err_persist", "err_hgb"],
    "series_pts_note": "지점별 10초 평균(11,630초부터 10초 칸 240개, 마지막 칸 8초). err = 칸 안 1초 절대 오차의 평균 → 행 수 가중 평균이 화면 MAE와 같다. 빈 칸은 null",
    "series_pts": SER_PTS, "axis_pts": AX_PTS, "last_bin": LAST_PTS,
    "x_minutes": {"rule": "데이터 시작부터 지난 시간(분) = t / 60 (7장 슬라이더와 같은 축)", "first": round(11630 / 60, 1), "last": round(14020 / 60, 1),
                  "test_start": round(VAL_END / 60, 1), "note": "t = 예측한 시점, 실제 값은 t+60초에 잰 값"},
    "end_drop": {"t": [14019, 14027], "y": "12.96 → 12.58mm(실제 측정 시각 14,079~14,087초 = 기록 끝 9초)", "last_bin_n": 8,
                 "grade": "사실(기록값), 원인 해석 보류", "text": "마지막 10초에 실제 값이 12.96mm에서 12.58mm로 떨어졌다. 기록이 끝나는 곳이라 원인은 모른다."},
    "facts": FACTS6}
assert G_PRED6["out_of_range"]["val"] == [1, 3, 7, 2458, 2458] and G_PRED6["out_of_range"]["test"] == [4, 5, 7, 2458, 2458]
assert G_PRED6["out_of_range"]["minutes"] == 82

# =====================================================================
# 7장: 학습 때 못 본 입력 수 — 실제 시간 경로(fit → val → test) 위 슬라이더, 60초 간격 표
# =====================================================================
hist = pd.concat([fv[main_in], te[main_in]], ignore_index=True)
assert len(hist) == 14088
run = run_history(hist, (pts, aeb))
t_all = np.arange(len(hist))
# 저장 파일과 대조(재학습 없음 확인): HGB 예측 9지점, 범위 밖 수·재구성 오차·AE 표시
for saved in (vp, tp):
    for k, g in saved.groupby("point"):
        assert np.allclose(run.loc[g.t.values, f"pred_point{k}"].values, g.hgb.values, atol=1e-9), k
        assert (run.loc[g.t.values, "n_out"].values == g.n_out.values).all()
for saved in (vf, tf):
    assert (run.loc[saved.t.values, "n_out"].values == saved.n_out.values).all()
    assert np.allclose(run.loc[saved.t.values, "recon_error"].values, saved.recon_error.values, atol=1e-9)
    assert (run.loc[saved.t.values, "ae_flag"].values == saved.ae_flag.values).all()
assert (run.n_out.iloc[:FIT_END] == 0).all()     # 학습 행은 정의상 범위 안
oc = (hist < lo[main_in]) | (hist > hi[main_in])
assert (oc.sum(axis=1).values == run.n_out.values).all()
gk_of = {x["col"]: x["group"] for x in G_INPUTS}
def part(t):
    return ("fit" if t < FIT_END else "val_purge" if t < FIT_END + PURGE else "val" if t < VAL_END
            else "test_purge" if t < VAL_END + PURGE else "test")
pers = pd.concat([vp[vp.point == 0], tp[tp.point == 0]]).set_index("t")       # 2판: 저장 파일의 y·persist·hgb(평가 행만)
yfit0 = label(tr, 0)                                                              # fit 정답(학습에 쓴 값, prep 파일)
def win10(t):
    """2판: [t, t+9] 10초 평균. 정답 있는 행만 평균(예측도 같은 행), 정답 없으면 실제·유지 null·예측은 10행 평균."""
    w = list(range(t, min(t + 10, len(hist))))
    sv = pers[(pers.index >= t) & (pers.index < t + 10)]
    if len(sv):
        assert np.allclose(sv.hgb.values, run.pred_point0[sv.index].values, atol=1e-9)
        return round(float(sv.hgb.mean()), 2), round(float(sv.persist.mean()), 2), round(float(sv.y.mean()), 2), len(sv)
    if t + 9 < FIT_END:
        yy = yfit0.iloc[w].dropna()
        if len(yy):
            return round(float(run.pred_point0[yy.index].mean()), 2), None, round(float(yy.mean()), 2), len(yy)
    return round(float(run.pred_point0[w].mean()), 2), None, None, 0
# 2판: 확장 창 = 그 시점 앞 모든 행의 최소~최대 밖 입력 수(새 극값). 60초 칸 안 ≥1인 초 수
H_ = hist.to_numpy()
clo, chi = np.minimum.accumulate(H_, 0), np.maximum.accumulate(H_, 0)
newx = np.zeros(len(H_), int)
newx[1:] = ((H_[1:] < clo[:-1]) | (H_[1:] > chi[:-1])).sum(1)
# 2판: 학습을 끝낸 시점 T(10분~214분, 60초 간격)마다, T 앞 행 최소~최대 밖 입력이 처음 나오기까지 초 / 20분 뒤 이탈 여부
cut = []
for T in range(600, len(H_) - 1200, 60):
    o = ((H_[T:T + 1200] < H_[:T].min(0)) | (H_[T:T + 1200] > H_[:T].max(0))).sum(1)
    cut.append((T, int(np.argmax(o >= 1)) if (o >= 1).any() else None, int(o[-1])))
cut = pd.DataFrame(cut, columns=["T", "first", "at20"])
assert cut["first"].notna().all() and (cut.at20 >= 1).all()
TRY_T = list(range(0, 14088, 60))
in_idx = {c: i for i, c in enumerate(main_in)}
rows7 = []
for t in TRY_T:
    o = oc.iloc[t]
    oo = [in_idx[c] for c in main_in if o[c]]
    rows7.append([t, part(t), int(run.n_out[t]),
                  int(sum(o[c] for c in main_in if gk_of[c] == "원료 물성")), int(sum(o[c] for c in main_in if gk_of[c] == "공정 변수")),
                  int(sum(o[c] for c in main_in if gk_of[c] == "결합부 온도")), oo,
                  *win10(t)[:2], r4(run.recon_error[t]), bool(run.ae_flag[t]), *win10(t)[2:], int((newx[t:t + 60] >= 1).sum())])
COLS7 = ["t", "part", "n_out", "n_out_raw", "n_out_proc", "n_out_comb", "out_idx", "pred_p0", "persist_p0", "recon_error", "ae_flag",
         "y_p0", "n10", "new_extreme_sec"]
assert len(rows7) == 235 and all(r[2] == r[3] + r[4] + r[5] == len(r[6]) for r in rows7)
vt = run.iloc[FIT_END:]
fit_pred = run.pred_point0.iloc[:FIT_END]
G_TRY7 = {
    "slider": {"name": "데이터 시작부터 지난 시간", "var": "t(초, 행 순서), 화면은 분(t/60)", "step_sec": 60, "min": 0, "max": TRY_T[-1],
               "train_band": [0, FIT_END - 1], "train_band_note": "fit = 학습 범위(이 구간 행의 최소~최대가 학습 범위라 못 본 입력 수 0)",
               "default_t": max(t for t in TRY_T if t < FIT_END), "sample_t": TRY_T[-1],
               "sample_rule": "값을 보기 전에 정함: 시작 = fit 마지막 표본, 끝 = 마지막 표본"},
    "inputs36": [{"i": i, "col": c, "group": gk_of[c], "train_lo": r4(lo[c]), "train_hi": r4(hi[c])} for i, c in enumerate(main_in)],
    "cols": COLS7, "rows": rows7,
    "summary": {"n_out_by_part": {p: [int(run.n_out[[part(t) == p for t in t_all]].min()), int(run.n_out[[part(t) == p for t in t_all]].max())]
                                  for p in ["fit", "val_purge", "val", "test_purge", "test"]},
                "pred_p0_after_fit": [r4(vt.pred_point0.min()), r4(vt.pred_point0.max())],
                "pred_p0_fit": [r4(fit_pred.min()), r4(fit_pred.max())],
                "out_cols_ever": [c for c in main_in if oc[c].any()],
                "cut_test": {"what": "학습을 끝낸 시점 T마다 T 앞 행의 칸별 최소~최대를 학습 범위로 두고, 범위 밖 입력이 처음 나오기까지 걸린 시간",
                             "n_cuts": len(cut), "T_range_min": [10, int(cut["T"].max() / 60)], "first_sec_median": float(cut["first"].median()),
                             "first_sec_q25_q75": [float(cut["first"].quantile(.25)), float(cut["first"].quantile(.75))],
                             "first_sec_max": int(cut["first"].max()), "share_out_at_20min": float((cut.at20 >= 1).mean()),
                             "fit_cuts": int((cut["T"] < FIT_END).sum()), "fit_first_sec_median": float(cut.loc[cut["T"] < FIT_END, "first"].median()),
                             "grade": "사실(입력값 계산, 정답 안 씀)"},
                "new_extreme_share": {p: round(float((newx[a:b] >= 1).mean()), 4) for p, a, b in
                                      [("fit", 0, FIT_END), ("val", FIT_END, VAL_END), ("test", VAL_END, len(H_))]}},
    "tail": "설명용 예시(모델 예측) · test에서 직전 값 유지보다 오차 큼",
    "model": "HGB 지점 0(models/point0.joblib, fit 8,452행 학습)",
    "source": "출처: model/predict.py(저장 모델) → html_plan/glass_data.js, 대조 model/val_predictions.csv·eval/test_predictions_run2.csv"}


# =====================================================================
# 3판: 7장 경보 패널 (03 결정 27) — 관리도 규칙 판정(모델 아님)
# =====================================================================
from common import POINTS, obs_y  # noqa: E402
tgi = tg.set_index("point")
SIG = 1.4826
for k in POINTS:   # A1 값 재계산 대조: e = Actual − Setpoint(P5 누락·P7 sp_zero 제외), fit
    e = obs_y(tr, k).dropna() - tgi.setpoint[k]
    m_ = e.median()
    assert abs(m_ - tgi.err_median[k]) < 1e-9 and abs((e - m_).abs().median() - tgi.mad[k]) < 1e-9, k
    assert abs(3 * SIG * tgi.mad[k] - tgi.tol[k]) < 1e-4 and abs(tgi.setpoint[k] + m_ - 3 * SIG * tgi.mad[k] - tgi.lo[k]) < 1e-4, k
ST = ["정상", "주의", "경고", "위험"]           # 0~3, 값 없음 = null
def band(k):
    c, sg = tgi.setpoint[k] + tgi.err_median[k], SIG * tgi.mad[k]
    return float(c), float(sg)
saved_y = {k: pd.concat([vp[vp.point == k], tp[tp.point == k]]).set_index("t").y for k in POINTS}
fit_y = {k: label(tr, k) for k in POINTS}
def y10(k, t):
    """G_TRY7 win10의 실제 값과 같은 규칙: [t, t+9] 저장 파일 y(val·test 평가 행), 없으면 fit 정답, 그래도 없으면 null."""
    sv = saved_y[k][(saved_y[k].index >= t) & (saved_y[k].index < t + 10)]
    if len(sv):
        return float(sv.mean()), len(sv)
    if t + 9 < FIT_END:
        yy = fit_y[k].iloc[t:t + 10].dropna()
        if len(yy):
            return float(yy.mean()), len(yy)
    return None, 0
def judge(k, v):
    c, sg = band(k)
    z = (v - c) / sg
    a = abs(z)
    return (0 if a <= 1 else 1 if a <= 2 else 2 if a <= 3 else 3), z
arows = []
for t in TRY_T:
    per = []
    for k in POINTS:
        v, n = y10(k, t)
        if v is None:
            per.append([None, None, None, 0])
        else:
            s_, z = judge(k, v)
            per.append([round(v, 4), round(z, 2), s_, n])
    have = [(p[2], abs(p[1]), k) for k, p in zip(POINTS, per) if p[2] is not None]
    if have:
        ls, _, wk = max(have)
        wp = per[POINTS.index(wk)]
        c, sg = band(wk)
        lim = None if ls == 0 else round(c + (1 if wp[1] > 0 else -1) * ls * sg, 4)   # 넘어선 경계(그 등급의 안쪽 선)
        arows.append([t, ls, wk, wp[0], wp[1], lim, sum(p[2] is not None for p in per), per])
    else:
        arows.append([t, None, None, None, None, None, 0, per])
# 지점 0 실제 값이 G_TRY7 y_p0와 같은지(같은 방식·칸) 대조
i_n10, i_y = COLS7.index("n10"), COLS7.index("y_p0")
for ar, r7 in zip(arows, rows7):
    p0 = ar[7][0]
    assert p0[3] == r7[i_n10] and (r7[i_y] is None) == (p0[0] is None) and (p0[0] is None or abs(p0[0] - r7[i_y]) <= 0.00501), ar[0]
# 발생·해제 이력: 라인 상태가 바뀐 칸
hist7, prev = [], "start"
for r in arows:
    if r[1] != prev:
        hist7.append([r[0], None if prev == "start" else prev, r[1], r[2]])
        prev = r[1]
def dist(rows_):
    d = {nm: sum(r[1] == i for r in rows_) for i, nm in enumerate(ST)}
    d["값 없음"] = sum(r[1] is None for r in rows_)
    return d
parts7 = ["fit", "val_purge", "val", "test_purge", "test"]
G_ALARM7 = {
    "what": "그 시점 실제 측정값(10초 평균)이 fit 평소 수준에서 얼마나 떨어졌는지 — 관리도 규칙 판정(모델 아님)",
    "value_rule": "G_TRY7 y_p0와 같은 방식·칸: [t, t+9] 10초 평균, 값은 t+60~t+69초에 잰 실제 값. val·test = 저장 파일 y, fit = prep 정답, 그 밖 null",
    "rule": "e = Actual − Setpoint, 중심 = fit e 중앙값, σ = 1.4826×MAD(강건 σ). |z| ≤ 1 정상, ≤ 2 주의, ≤ 3 경고, > 3 위험. 라인 상태 = 지점 중 최악",
    "grade": {"boundary": "사실(정의)", "unusual": "추정(평소와 다름 해석)", "warn_levels": "주의 1σ·경고 2σ = 설명용 기준, 위험 3σ = README A1"},
    "states": ST, "state_null": "값 없음",
    "points": [{"point": k, "setpoint": float(tgi.setpoint[k]), "center": round(band(k)[0], 4), "sigma": round(band(k)[1], 4),
                "mad": float(tgi.mad[k]), "err_median": float(tgi.err_median[k]),
                "bands": {nm: [round(band(k)[0] - j * band(k)[1], 4), round(band(k)[0] + j * band(k)[1], 4)]
                          for j, nm in ((1, "주의"), (2, "경고"), (3, "위험"))}} for k in POINTS],
    "point_order": POINTS,
    "cols": ["t", "line_state", "worst_point", "worst_value", "worst_z", "worst_limit", "n_points_with_value", "per_point"],
    "per_point_cols": ["value_mm", "z", "state", "n_rows"],
    "cols_note": "state·line_state = states 번호(0 정상~3 위험), null = 값 없음. worst_limit = 넘어선 경계(mm, 정상이면 null). z = (값 − 중심)/σ",
    "rows": arows,
    "history": {"cols": ["t", "from", "to", "worst_point"], "rows": hist7, "note": "라인 상태가 바뀐 칸(60초 표본 기준, 그 사이 1초 변화는 모름)"},
    "summary": {"line_all": dist(arows), "line_by_part": {p: dist([r for r in arows if part(r[0]) == p]) for p in parts7},
                "line_with_value": dist([r for r in arows if r[1] is not None]),
                "point_risk_share": {k: [sum(r[7][i][2] == 3 for r in arows), sum(r[7][i][2] is not None for r in arows)] for i, k in enumerate(POINTS)}},
    "source": "출처: prep/targets.csv(A1 err_median·mad), model/val_predictions.csv·eval/test_predictions_run2.csv y, prep/fitval_prep.csv(fit 정답)"}
assert len(arows) == 235
# ---- 쓰기
with open(OUT, "w", encoding="utf-8") as f:
    f.write("// 유리공정 HTML 장면 값. 만든 스크립트: html_plan/build_glass_data.py. 문서: html_plan/07_김파고_장면값.md\n")
    for name, obj in [("G_META", G_META), ("G_ZONES", G_ZONES), ("G_ENV", G_ENV), ("G_INPUTS", G_INPUTS), ("G_POINTS", G_POINTS),
                      ("G_NODES3", G_NODES3), ("G_FLOW4", G_FLOW4), ("G_SPLIT", G_SPLIT), ("G_LEARN5", G_LEARN5),
                      ("G_PRED6", G_PRED6), ("G_TRY7", G_TRY7), ("G_ALARM7", G_ALARM7)]:
        f.write(f"window.{name} = {json.dumps(obj, ensure_ascii=False, separators=(',', ':'), default=lambda o: o.item())};\n")
print("glass_data.js", os.path.getsize(OUT), "bytes")
print("fit 정답 행:", fit_label_n)
print("Combiner 온도1 fit cur/m60/m300:", feat_ex)
print("7장 요약:", json.dumps(G_TRY7["summary"], ensure_ascii=False))
print("7장 default/sample:", G_TRY7["slider"]["default_t"], G_TRY7["slider"]["sample_t"])
for r in rows7:
    if r[0] in (8400, 8460, 8820, 9600, 11220, 11280, 11640, 12600, 14040):
        print(dict(zip(COLS7, r)))
print("2판 cut_test:", G_TRY7["summary"]["cut_test"], "new_extreme_share:", G_TRY7["summary"]["new_extreme_share"])
print("2판 axis_pts:", AX_PTS); print("2판 last_bin:", LAST_PTS)
print("3판 경보 경계:", json.dumps(G_ALARM7["points"], ensure_ascii=False))
print("3판 경보 분포:", json.dumps(G_ALARM7["summary"], ensure_ascii=False))
print("3판 이력 칸 수:", len(hist7))
print("ALL ASSERTS PASSED")
