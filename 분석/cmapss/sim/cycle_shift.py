# =====================================================================
#  7장 보조 슬라이더 "cycle만 옮기기"용 표: 진행도 p(1% 단위) x cycle 이동량 -> predict.run_engine 출력
# =====================================================================
# 김고와 지침 v2 7절 (가)안. 모델·예측 함수는 ../model/predict.py 그대로(고치지 않음).
# 읽는 파일: ../model/sim_slider_degradation.csv(fit 엔진에서 만든 전형 이력), models/*.joblib, web/degradation_table.json(대조용)
# 출력: web/cycle_shift_table.json, web/check_cycle_json.csv (figs·기존 파일은 건드리지 않음)
# 실행: python -W ignore -X utf8 cycle_shift.py > cycle_shift_output.txt
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.join(os.path.dirname(HERE), "model")
sys.path.insert(0, MODEL)
import common as cm  # noqa: E402
from predict import load_bundle, run_engine  # noqa: E402

WEB = os.path.join(HERE, "web")
OUT_JSON, OUT_CHECK = os.path.join(WEB, "cycle_shift_table.json"), os.path.join(WEB, "check_cycle_json.csv")
for f in (OUT_JSON, OUT_CHECK):
    assert not os.path.exists(f), f"이미 있음(덮어쓰기 금지): {f}"
SHIFTS = list(range(0, 551, 50))  # cycle 이동량(+). 음수는 앞쪽 cycle이 0 이하가 돼 실제 이력으로 성립하지 않아 뺌
OUTS = ["rul_pred", "recon_error", "threshold", "alarm"]

slider = pd.read_csv(os.path.join(MODEL, "sim_slider_degradation.csv"))
with open(os.path.join(WEB, "degradation_table.json"), encoding="utf-8") as f:
    deg = json.load(f)
web = {"meta": {"source": "predict.run_engine(sim_slider_degradation.csv 1~cycle 행, cycle 전부 + shift) 마지막 행",
                "progress_to_cycle": "base_cycle = round(31 + p/100 * (수명 중앙값 - 31)), last_cycle = base_cycle + shift",
                "shifts": SHIFTS, "label": "설명용 예시(전형 엔진, 모델 예측)",
                "out_of_range_rule": "입력 행 중 학습 범위 밖(센서 조건별 min~max 또는 cycle 학습 범위)이 하나라도 있으면 true, 값은 null",
                "note": "센서는 그대로 두고 cycle 번호만 옮긴 것. 예측이 단조롭게 줄지 않음 - 'AI가 나이를 읽는다'는 뜻 아님"},
       "subsets": {}}
rows = []
for s in cm.SUBSETS:
    b = load_bundle(s)
    hist = slider[slider.subset == s].sort_values("cycle")
    hist = hist[["cycle"] + cm.OPS + b["nrm"]["use"]].reset_index(drop=True)
    life = int(hist.cycle.max())
    lo, hi = b["train_range_cycle"]
    grid = []
    for p in range(101):
        c = int(round(cm.W_LONG + 1 + p / 100 * (life - cm.W_LONG - 1)))
        base = hist[hist.cycle <= c]
        for d in SHIFTS:
            out = run_engine(base.assign(cycle=base.cycle + d), s, b)
            o, oor = out.iloc[-1], bool(out.out_of_range.any())
            assert oor == bool(o.out_of_range)  # shift >= 0이면 범위 밖은 마지막 행부터 생김
            pt = {"progress_pct": p, "shift": d, "base_cycle": c, "last_cycle": c + d, "out_of_range": oor}
            pt.update({k: None for k in OUTS} if oor else
                      {"rul_pred": float(o.rul_pred), "recon_error": float(o.recon_error),
                       "threshold": float(o.threshold), "alarm": bool(o.alarm)})
            grid.append(pt)
            rows.append({"subset": s, **pt, "py_rul_pred": float(o.rul_pred), "py_recon_error": float(o.recon_error),
                         "py_alarm": bool(o.alarm), "py_out_of_range": oor, "py_out_of_range_lastrow": bool(o.out_of_range)})
    web["subsets"][s] = {"life_median": life, "train_cycle_range": [int(lo), int(hi)], "grid": grid}
    g = pd.DataFrame(grid)
    print(f"[{s}] 학습 cycle {lo}~{hi}, 점 {len(g)}, 범위 안 {int((~g.out_of_range).sum())} / 밖 {int(g.out_of_range.sum())}, "
          f"shift별 범위 밖이 시작되는 진행도: " + ", ".join(
              f"+{d}:{int(g[(g['shift'] == d) & g.out_of_range].progress_pct.min()) if (g[g['shift'] == d].out_of_range).any() else '-'}%"
              for d in SHIFTS))

with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(web, f, ensure_ascii=False, separators=(",", ":"))

# ---- 대조: JSON 다시 읽기 vs 파이썬 결과, shift 0 vs degradation_table.json
with open(OUT_JSON, encoding="utf-8") as f:
    back = json.load(f)
chk = []
for r in rows:
    j = back["subsets"][r["subset"]]["grid"][r["progress_pct"] * len(SHIFTS) + SHIFTS.index(r["shift"])]
    assert (j["progress_pct"], j["shift"]) == (r["progress_pct"], r["shift"])
    ok = j["out_of_range"] == r["py_out_of_range"] and j["last_cycle"] == r["last_cycle"]
    if not r["py_out_of_range"]:
        ok &= j["rul_pred"] == r["py_rul_pred"] and j["recon_error"] == r["py_recon_error"] and j["alarm"] == r["py_alarm"]
    else:
        ok &= all(j[k] is None for k in OUTS)
    deg_same = None
    if r["shift"] == 0:  # shift 0은 진행도 표와 같아야 함
        dp = deg["subsets"][r["subset"]]["points"][r["progress_pct"]]
        deg_same = (dp["rul_pred"] == j["rul_pred"] and dp["recon_error"] == j["recon_error"]
                    and dp["alarm"] == j["alarm"] and dp["out_of_range"] == j["out_of_range"] and dp["cycle"] == j["last_cycle"])
        ok &= deg_same
    chk.append({"subset": r["subset"], "progress_pct": r["progress_pct"], "shift": r["shift"], "last_cycle": r["last_cycle"],
                "out_of_range_py": r["py_out_of_range"], "out_of_range_json": j["out_of_range"],
                "rul_pred_py": r["py_rul_pred"], "rul_pred_json": j["rul_pred"],
                "recon_error_py": r["py_recon_error"], "recon_error_json": j["recon_error"],
                "alarm_py": r["py_alarm"], "alarm_json": j["alarm"], "same_as_degradation_table": deg_same, "match": bool(ok)})
ck = pd.DataFrame(chk)
ck.to_csv(OUT_CHECK, index=False)
print(f"\n대조: 점 {len(ck)}, 일치 {int(ck.match.sum())}, 불일치 {int((~ck.match).sum())}; "
      f"shift 0 = degradation_table.json {int(ck.same_as_degradation_table.eq(True).sum())}/{int(ck['shift'].eq(0).sum())}")
# 범위 밖 판정 자체 점검: last_cycle > 학습 최대 <=> out_of_range (센서는 학습 범위 안 이력)
hi_map = {s: web["subsets"][s]["train_cycle_range"][1] for s in cm.SUBSETS}
assert (ck.out_of_range_py == (ck.last_cycle > ck.subset.map(hi_map))).all()
# 비단조 관찰(진행도 50%, 범위 안)
for s in cm.SUBSETS:
    v = ck[(ck.subset == s) & (ck.progress_pct == 50) & ~ck.out_of_range_py]
    print(f"  {s} 진행도 50%: " + ", ".join(f"c{c}={x:.1f}" for c, x in zip(v.last_cycle, v.rul_pred_py)))
print("JSON 크기", os.path.getsize(OUT_JSON), "bytes")
assert ck.match.all()
print("cycle_shift 완료")
