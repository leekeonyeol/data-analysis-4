# =====================================================================
#  HTML r3 김따짐 비판(redesign6/06) 김파고 몫 — 6장 치우침·NASA score·AE "넘었지만 3연속 아님" 엔진
# =====================================================================
# 읽는 파일: eval/test_predictions.csv(test 열람 1회 결과, 저장 파일)만. test 원본(cmapss_test_rul.csv) 재열람 0.
# 출력: html_r6_bias.csv(묶음별 치우침·NASA), html_r6_ae_over.csv(넘었지만 경보 없는 엔진), html_r6_bias_output.txt
# 실행: python -W ignore -X utf8 html_r6_bias.py > html_r6_bias_output.txt
import datetime
import os
import sys

import numpy as np
import pandas as pd
from scipy.stats import binomtest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "model"))
import common as cm  # noqa: E402

pd.set_option("display.width", 220)
print("실행 시각:", datetime.datetime.now().isoformat(timespec="seconds"))
p = pd.read_csv(os.path.join(HERE, "test_predictions.csv"))
p["d"] = p.rul_pred - p.rul_true_capped          # + = 실제보다 길게(늦은 예측), M3·data6 err와 같은 정의
p["d_unc"] = p.rul_pred - p.rul_true               # 상한 없이(참고)

rows = []
for s, g in list(p.groupby("subset")) + [("전체", p)]:
    le = g[g.rul_true <= cm.CAP]                   # 정답 125 이하만(상한이 만든 음수 치우침 제외, 참고)
    rows.append({"subset": s, "engines": len(g),
                 "late_n": int((g.d > 0).sum()), "late_rate": (g.d > 0).mean(),
                 "early_n": int((g.d < 0).sum()), "zero_n": int((g.d == 0).sum()),
                 "late_gt20_n": int((g.d > 20).sum()), "early_gt20_n": int((g.d < -20).sum()),
                 "mean_d": g.d.mean(), "median_d": g.d.median(),
                 "le125_engines": len(le), "le125_late_n": int((le.d > 0).sum()), "le125_early_n": int((le.d < 0).sum()),
                 "le125_binom_p": binomtest(int((le.d > 0).sum()), int((le.d != 0).sum())).pvalue,  # 정확 이항, 양측, 50% 기준
                 "le125_mean_d": le.d.mean(),
                 "nasa": cm.nasa_score(g.rul_true_capped, g.rul_pred),
                 "nasa_late_part": cm.nasa_score(g.rul_true_capped[g.d > 0], g.rul_pred[g.d > 0]),
                 "nasa_ridge": cm.nasa_score(g.rul_true_capped, g.rul_pred_ridge)})
r = pd.DataFrame(rows)
print("\n=== 묶음별 치우침 (d = 예측 − 상한 정답, + = 실제보다 길게 = 정비가 늦어지는 쪽) ===")
print(r.round(3).T.to_string())

# 자체 점검: NASA score가 eval_rul.csv와 같은지
ev = pd.read_csv(os.path.join(HERE, "eval_rul.csv")).set_index("subset")
for _, x in r.iterrows():
    assert abs(x.nasa - ev.loc[x.subset, "nasa"]) < 1e-6, x.subset
    assert abs(x.nasa_ridge - ev.loc[x.subset, "ridge_nasa"]) < 1e-6, x.subset
assert r.late_n.add(r.early_n).add(r.zero_n).eq(r.engines).all()
print("\nassert 통과: NASA·Ridge NASA = eval_rul.csv, 늦음+이름+0 = 엔진 수")
r.to_csv(os.path.join(HERE, "html_r6_bias.csv"), index=False, encoding="utf-8-sig")

# AE: 짧은 관측 아님 + 경보 없음 + 마지막 재구성 오차 > 임계값 (predict.py: over = err > thr & cycle > 30, 3 cycle 연속이면 경보)
ae = p[~p.short_obs & p.ae_first_alarm_cycle.isna() & (p.last_recon_error > p.ae_threshold)]
ae = ae[["subset", "unit", "obs_len", "last_recon_error", "ae_threshold", "rul_true", "rul_pred", "base_first_alarm_cycle"]]
print("\n=== AE 넘었지만 경보 없음(마지막 cycle 기준) ===")
print(ae.groupby("subset").size().to_string())
print(ae.to_string(index=False))
le10 = ae[ae.rul_true <= 10]
print("\n그중 정답 RUL ≤ 10:", len(le10), "대 →", le10[["subset", "unit"]].values.tolist())
assert len(le10) == 8, "README 평가 비판 반영 1번(15대 중 8대)과 다름"
print("assert 통과: 정답 RUL ≤ 10 중 8대 = README 1번")
ae.to_csv(os.path.join(HERE, "html_r6_ae_over.csv"), index=False, encoding="utf-8-sig")
