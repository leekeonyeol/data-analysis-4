# =====================================================================
#  김따짐 비판 3번 확인 (fit 안 4겹만, val·test 안 읽음)
# =====================================================================
# (1) 겹별 검증 라벨 중 학습 라벨 범위(min~max) 밖 비율, 학습·검증 라벨 중앙값
# (2) 지점 1·13: 겹 4 학습 구간 안 누락 비율(학습 라벨 유효 비율)
# 실행: python -W ignore -X utf8 fold_check.py > fold_check_output.txt
import numpy as np
import pandas as pd

from common import FIT_END, POINTS, folds, label, load

fv, _, _ = load()
fit = fv.iloc[:FIT_END]
rows = []
for k in POINTS:
    y = label(fit, k)
    for (i, a, b, c) in folds():
        ytr = y[(fit.t < a) & y.notna()]
        yva = y[(fit.t >= b) & (fit.t < c) & y.notna()]
        out = ((yva < ytr.min()) | (yva > ytr.max())).mean()
        rows.append({"point": k, "fold": i, "n_train": len(ytr), "n_val": len(yva),
                     "train_valid_rate": len(ytr) / int((fit.t < a).sum()),
                     "train_lo": ytr.min(), "train_hi": ytr.max(), "train_med": ytr.median(),
                     "val_med": yva.median(), "val_out_of_train_range": out})
r = pd.DataFrame(rows)
pd.set_option("display.width", 220)
print("겹별 라벨 범위 (mm, fit 안)")
print(r.round(4).to_string(index=False))
r.to_csv("fold_check.csv", index=False)

# (3) 지점 1·13 겹 4: 선택 HGB 예측 분포 vs 정답 (train 0.048/0.094 vs 겹 4 1.47/0.44 원인 확인)
import json
from cv import hgb
from common import features
X = features(fit, _main := load()[1])
ch = json.load(open("cv_choice.json", encoding="utf-8"))["hgb"]
_, a, b, c = folds()[-1]
print("\n지점 1·13 겹 4 예측 분포 (mm)")
for k in (1, 13):
    y = label(fit, k)
    tr, va = (fit.t < a) & y.notna(), (fit.t >= b) & (fit.t < c) & y.notna()
    m = hgb(ch[str(k)]["lr"], ch[str(k)]["leaf"]).fit(X[tr], y[tr])
    p, yv = m.predict(X[va]), y[va].to_numpy()
    err = np.abs(p - yv)
    q = np.percentile(p, [1, 50, 99])
    print(f"지점 {k}: 정답 중앙 {np.median(yv):.2f} (1~99% {np.percentile(yv, 1):.2f}~{np.percentile(yv, 99):.2f}) / "
          f"예측 중앙 {q[1]:.2f} (1~99% {q[0]:.2f}~{q[2]:.2f}) / 오차 > 1mm 행 비율 {np.mean(err > 1):.3f} / "
          f"오차 상위 10% 행이 전체 절대오차에서 차지하는 몫 {np.sort(err)[-len(err)//10:].sum() / err.sum():.3f}")
