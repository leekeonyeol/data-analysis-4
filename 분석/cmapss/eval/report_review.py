# =====================================================================
#  보고서 비판(05_report_ttajim) 김파고 몫 — 저장 파일·fit 엔진만 읽음. 새 지표 = "결과를 본 뒤 추가"(추정 이하)
# =====================================================================
# 읽는 파일: test_predictions.csv, eval_alarm.csv, review_bands_ci.csv, ../model/sim_samples.csv,
#   ../prep/train_prep.csv 중 fit 엔진(R7 엔진 수, eda_common의 V2 정의 그대로). test 원본·val 행은 읽지 않는다.
# 실행: python -W ignore -X utf8 report_review.py > report_review_output.txt
import datetime
import os
import sys

import numpy as np
import pandas as pd
from scipy.stats import binomtest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "eda"))
import eda_common as ec  # noqa: E402

pd.set_option("display.width", 220)
print("실행 시각:", datetime.datetime.now().isoformat(timespec="seconds"))
p = pd.read_csv(os.path.join(HERE, "test_predictions.csv"))
assert len(p) == 707

# ---- 1번: 예측 <= 30 엔진, 늦음/이름 대수 + 정확 이항검정(50% 기준, 양측)
lp = p[p.rul_pred <= 30].assign(d=lambda x: x.rul_pred - x.rul_true)  # + = 늦은 예측(실제가 더 짧음)
rows = []
for s, g in list(lp.groupby("subset")) + [("전체", lp)]:
    late = int((g.d > 0).sum())
    rows.append({"subset": s, "pred<=30": len(g), "late(실제<예측)": late, "late>5": int((g.d > 5).sum()),
                 "late>10": int((g.d > 10).sum()), "early(실제>예측)": int((g.d < 0).sum()),
                 "early>5": int((g.d < -5).sum()), "early>10": int((g.d < -10).sum()), "same": int((g.d == 0).sum()),
                 "binom_p(late vs 50%)": binomtest(late, len(g), 0.5).pvalue, "해석보류": len(g) < 30})
t1 = pd.DataFrame(rows)
print("\n=== 1번 예측 <= 30 엔진: 늦음/이름 (d = 예측 - 실제 RUL, 상한 전 정답) + 정확 이항검정 ===")
print(t1.round(3).to_string(index=False))
bc = pd.read_csv(os.path.join(HERE, "review_bands_ci.csv"))
print("\n0~30 묶음별 평균 부호 오차와 구간 (review_bands_ci.csv):")
print(bc[bc.band == "0~30"].round(2).to_string(index=False))

# ---- 2번: 이른 경보율 묶음별 + M10의 '이른 경보 <= 5%' 판정 (놓침·리드타임은 test 측정 불가)
a = pd.read_csv(os.path.join(HERE, "eval_alarm.csv"))
a["early_per_alarmed"] = a.early_alarms / a.alarmed
a["M10_early<=5%"] = np.where(a.early_alarms < 10, "해석 보류(이른 경보 10건 미만)",
                              np.where(a.early_rate <= 0.05, "충족", "초과"))
print("\n=== 2번 이른 경보 (eval_alarm.csv) + M10 이른 경보 기준만 판정. 조합 규칙(AE OR IQR) = 미측정 ===")
print(a[["subset", "rule", "denominator", "alarmed", "early_alarms", "early_rate", "ci", "early_per_alarmed",
         "M10_early<=5%"]].round(3).to_string(index=False))

# ---- 3번: R7 표본을 엔진 수로 (fit, eda_common V2 정의 그대로)
tr, sensors = ec.load()
fit = tr[tr.part == "fit"]
fz = ec.with_z(fit, ec.fit_stats(fit, sensors))
edges = ec.tertile_edges(fz)
chk = ec.top_top(fz, edges)
r7 = []
for s in ec.SUBSETS:
    d = fz[fz.subset == s]
    hi11 = d.sensor_11 > edges[s]["sensor_11"][1]
    hi4 = d.sensor_4 > edges[s]["sensor_4"][1]
    r7.append({"subset": s, "fit 엔진": d.unit.nunique(), "상상 행": int((hi11 & hi4).sum()),
               "상상 행이 있는 엔진": d[hi11 & hi4].unit.nunique(), "상상 비율": d.near[hi11 & hi4].mean(),
               "s11상 전체 비율": d.near[hi11].mean(), "기준선": d.near.mean()})
r7 = pd.DataFrame(r7)
assert (r7["상상 행"].values == chk["상상 행"].values).all()  # EDA 출력과 같은 정의인지 점검
print("\n=== 3번 R7 (fit 엔진, V2 정의) 엔진 수 ===")
print(r7.round(3).to_string(index=False))

# ---- 5번: B-1 진행도별 전형 RUL·예측·차이 (sim_samples.csv = sim_slider_degradation.csv에서 뽑은 값)
sm = pd.read_csv(os.path.join(ROOT, "model", "sim_samples.csv"))
b1 = sm[sm.kind == "열화 진행도"][["subset", "setting", "cycle", "rul_typical", "rul_pred"]].copy()
b1["diff(예측-전형)"] = b1.rul_pred - b1.rul_typical
sl = pd.read_csv(os.path.join(ROOT, "model", "sim_slider_degradation.csv"))
for s in b1.subset.unique():  # sim_slider_degradation.csv와 같은 값인지 점검
    m = sl[sl.subset == s].set_index("cycle")
    x = b1[b1.subset == s]
    assert np.allclose(m.loc[x.cycle, "rul_pred"].values, x.rul_pred.values)
print("\n=== 5번 B-1 진행도별 전형 RUL·예측·차이 (설명용 예시, 전형 엔진 = fit 중앙값 궤적·단일 조건) ===")
print(b1.pivot(index="setting", columns="subset", values="diff(예측-전형)")
      .reindex([f"{k}%" for k in range(0, 101, 10)]).round(1).to_string())
print(b1.round(1).to_string(index=False))
b1.to_csv(os.path.join(HERE, "report_b1_progress.csv"), index=False)
