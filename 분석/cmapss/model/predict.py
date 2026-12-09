# =====================================================================
#  예측 함수 (시뮬레이터·HTML용): 엔진 이력 -> cycle별 RUL 예측·재구성 오차·경보·학습 범위 밖 표시
# =====================================================================
# 사용:
#   import sys; sys.path.insert(0, r"C:\Users\이건열\Desktop\agent\분석\cmapss\model")
#   from predict import run_engine
#   table = run_engine(history_df, "FD001")
# 입력 history_df: 한 엔진의 이력(cycle 1부터 순서대로). 컬럼 = cycle, op_setting_1~3, sensor_2~21 중
#   그 서브셋 입력 센서(bundle["nrm"]["use"]). 단위는 원본 C-MAPSS 그대로(정규화는 함수 안에서).
# 출력: cycle별 rul_pred(cycle, 0~125), recon_error, over_thr, alarm(N cycle 연속 초과가 완성된 cycle부터 True),
#   out_of_range(E7: 학습 엔진 조건별 min~max 밖 센서가 하나라도 있거나, K4: cycle이 fit 학습 범위 밖이면 True)
# 모델: models/{subset}.joblib (final.py가 저장, fit 엔진 567대로 학습, SEED 42)
import os

import joblib
import numpy as np
import pandas as pd

import common as cm

MODEL_DIR = os.path.join(cm.HERE, "models")


def load_bundle(subset):
    return joblib.load(os.path.join(MODEL_DIR, f"{subset}.joblib"))


def run_engine(history, subset, bundle=None):
    b = bundle or load_bundle(subset)
    h = history.copy()
    h["subset"], h["unit"] = subset, h.get("unit", 0)
    if "op_cond" not in h:
        h = cm.add_op_cond(h)
    h = h.sort_values("cycle").reset_index(drop=True)
    missing = [c for c in b["nrm"]["use"] if c not in h]
    if missing:
        raise ValueError(f"입력 센서가 빠짐: {missing}")
    X = cm.features(h, b["nrm"])
    rul = np.clip(b["rul_model"].predict(X[b["feature_cols"]].values), 0, cm.CAP)
    Z = cm.zscore(h, b["nrm"]).values
    err = cm.recon_error(b["ae"], Z)
    over = (err > b["thr"]) & (h.cycle.values > cm.EARLY)
    run = pd.Series(over.astype(int)).rolling(b["N"], min_periods=b["N"]).sum().values == b["N"]
    alarm = np.maximum.accumulate(np.nan_to_num(run).astype(bool))  # 한 번 울리면 계속 켜 둠
    lo, hi = b["train_range_cycle"]  # K4: fit 학습 범위 밖 cycle도 표시 (HGB는 범위 밖에서 평평하게 외삽)
    oor = cm.out_of_range(h, b["nrm"]).values | ~h.cycle.between(lo, hi).values
    return pd.DataFrame({"cycle": h.cycle.values, "rul_pred": rul, "recon_error": err, "threshold": b["thr"],
                         "over_thr": over, "alarm": alarm, "out_of_range": oor})


if __name__ == "__main__":
    # 자체 점검: fit 엔진 하나를 넣어 모양·범위 확인 (val·test 안 읽음)
    tr, _ = cm.load_train()
    eng = tr[(tr.part == "fit") & (tr.subset == "FD001")]
    eng = eng[eng.unit == eng.unit.iloc[0]]
    out = run_engine(eng.drop(columns=["rul", "part"]), "FD001")
    assert len(out) == len(eng) and out.rul_pred.between(0, cm.CAP).all()
    # K4 점검: cycle만 학습 범위 밖으로 옮기면 out_of_range가 켜져야 함
    far = eng.drop(columns=["rul", "part"]).assign(cycle=lambda x: x.cycle + 1000)
    assert run_engine(far, "FD001").out_of_range.all() and not out.out_of_range.any()
    print(out.tail(5).to_string(index=False))
    print("predict.py 자체 점검 통과")
