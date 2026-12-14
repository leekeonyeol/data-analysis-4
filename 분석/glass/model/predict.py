# =====================================================================
#  예측 함수 (시뮬레이터·HTML용): 공정 입력 이력 -> 초별 60초 뒤 1단 측정값 예측·학습 범위 밖 수·AE 표시
# =====================================================================
# 사용:
#   import sys; sys.path.insert(0, r"C:\Users\이건열\Desktop\agent\분석\glass\model")
#   from predict import run_history
#   table = run_history(history_df)            # 9개 지점 전부
# 입력 history_df: 1초 간격, 시간 순서. 컬럼 = 입력 36개(models/point0.joblib 의 "inputs", 원본 단위 그대로).
#   과거 60·300초 평균을 함수 안에서 계산하므로 앞쪽 300행은 이력이 짧다(있는 만큼 평균).
# 출력: 행마다 pred_point{k}(그 행 시점 + 60초 측정값 예측, mm), n_out(학습 min~max 밖 입력 수),
#   recon_error, ae_flag(임계값 초과 10초 연속 완성 행부터 True). 표시용이며 경보 성능 판정은 없음(README B0).
# 모델: models/point{k}.joblib, models/ae.joblib (final.py val 이 저장, fit 8,452행으로 학습, SEED 42)
import os

import joblib
import numpy as np
import pandas as pd

from common import POINTS, features, recon_error, run_flag

HERE = os.path.dirname(os.path.abspath(__file__))


def load_bundles():
    return ({k: joblib.load(os.path.join(HERE, "models", f"point{k}.joblib")) for k in POINTS},
            joblib.load(os.path.join(HERE, "models", "ae.joblib")))


def run_history(history, bundles=None):
    pts, ae = bundles or load_bundles()
    cols = ae["inputs"]
    missing = [c for c in cols if c not in history.columns]
    if missing:
        raise ValueError(f"입력 컬럼 없음: {missing}")
    h = history[cols].reset_index(drop=True)
    X = features(h, cols)
    out = pd.DataFrame(index=h.index)
    for k, b in pts.items():
        out[f"pred_point{k}"] = b["model"].predict(X[b["features"]])
    out["n_out"] = ((h < ae["train_lo"][cols]) | (h > ae["train_hi"][cols])).sum(axis=1)
    err = recon_error(ae["ae"], ((h - ae["mu"]) / ae["sd"]).clip(-10, 10).to_numpy())   # Q10′: final.py와 같은 z ±10 자르기(sd 하한은 저장값에 반영됨)
    out["recon_error"] = err
    out["ae_flag"] = run_flag(err > ae["threshold"], ae["run"])
    return out
