# =====================================================================
#  모델링 공통: 데이터 읽기 -> 창 피처(Q3) -> 라벨(Q2) -> 기준선(Q4) -> 겹(Q6) -> 범위 밖·로트(Q8) -> AE(Q10)
# =====================================================================
# cv.py(fit 안 블록 앞->뒤 4겹), final.py(최종 학습·val 1회), predict.py(시뮬레이터용)가 같이 쓴다.
# 표준화·학습 범위·로트 목록·AE 임계값은 언제나 "그때의 학습 행"에서만 구한다.
# test_inputs.csv·test_labels_locked.csv 는 이 단계에서 읽지 않는다.
import os

import numpy as np
import pandas as pd
from sklearn.neural_network import MLPRegressor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PREP = os.path.join(ROOT, "prep")
SEED = 42
H = 60                    # R6: 60초 뒤
PURGE = 360               # R7
NEAR = 5                  # R3
WINS = (60, 300)          # Q3
FIT_END, VAL_END = 8452, 11270
N_BLOCKS = 5              # Q6
AE_RUN = 10               # Q10
POINTS = [0, 1, 2, 3, 4, 8, 9, 10, 13]   # targets.csv eligible (Q1)
REP = 0
ENV = ["AmbientConditions.AmbientHumidity.U.Actual", "AmbientConditions.AmbientTemperature.U.Actual"]
LOT_COLS = [f"Machine{m}.RawMaterial.Property{p}" for m in (1, 2, 3) for p in (1, 2, 3, 4)]


def act(k):
    return f"Stage1.Output.Measurement{k}.U.Actual"


def load():
    fv = pd.read_csv(os.path.join(PREP, "fitval_prep.csv"))
    ev = pd.read_csv(os.path.join(PREP, "events_r1.csv"))
    assert (fv.t.values == ev.t.values).all()
    fv["a4_normal"], fv["val_eval"] = ev.a4_normal.values, ev.val_eval.values
    lot = pd.read_csv(os.path.join(ROOT, "liveline.csv"), usecols=LOT_COLS, nrows=VAL_END)  # 입력값만
    fv["lot"] = lot.astype(str).agg("|".join, axis=1).values
    tg = pd.read_csv(os.path.join(PREP, "targets.csv"))
    assert tg.loc[tg.eligible, "point"].tolist() == POINTS
    inp = pd.read_csv(os.path.join(PREP, "input_columns.csv"))
    all_in = inp.loc[inp.use, "column"].tolist()
    main_in = [c for c in all_in if c not in ENV]
    assert len(all_in) == 38 and len(main_in) == 36
    return fv, main_in, all_in


def features(df, cols):
    """현재 값 + 과거 60·300초 평균(현재 포함, 미래 불포함)."""
    out = {}
    for c in cols:
        out[f"{c}|cur"] = df[c]
        for w in WINS:
            out[f"{c}|m{w}"] = df[c].rolling(w, min_periods=1).mean()
    return pd.DataFrame(out, index=df.index)


def valid_y(df, k):
    """라벨로 쓸 수 있는 Actual(P5 누락·sp_zero·누락 앞뒤 5초 제외 -> NaN)."""
    y = df[act(k)].where(df.sp_zero == 0)
    miss = y.isna()
    near = miss.astype(int).rolling(2 * NEAR + 1, center=True, min_periods=1).max().astype(bool) & ~miss
    return y.mask(near)


def label(df, k):
    return valid_y(df, k).shift(-H)        # 행 t의 정답 = t+60 Actual


def obs_y(df, k):
    """t 시점에 알 수 있는 측정값(P5 누락·sp_zero만 NaN). 누락 앞뒤 제외는 미래를 봐야 해서 피처엔 안 씀."""
    return df[act(k)].where(df.sp_zero == 0)


def ar_features(df, k):
    y = obs_y(df, k)
    return pd.DataFrame({f"ar{k}|last": y.ffill(), f"ar{k}|m60": y.rolling(60, min_periods=1).mean()}, index=df.index)


def persistence(df, k, fallback):
    return obs_y(df, k).ffill().fillna(fallback)


def folds(n_fit=FIT_END):
    """Q6: (학습 행 마스크 조건 = t < 시작-PURGE-H, 검증 = [시작+PURGE, 끝-H])"""
    edges = np.linspace(0, n_fit, N_BLOCKS + 1).astype(int)
    out = []
    for i in range(1, N_BLOCKS):
        s, e = edges[i], edges[i + 1]
        out.append((i, s - PURGE - H, s + PURGE, e - H))   # train t < a, val b <= t < c
    return out


def train_range(X_cur):
    return X_cur.min(), X_cur.max()


def n_out(df, cols, lo, hi):
    x = df[cols]
    return ((x < lo[cols]) | (x > hi[cols])).sum(axis=1)


def mae(y, p):
    return float(np.mean(np.abs(np.asarray(y) - np.asarray(p))))


def make_ae(seed=SEED):
    return MLPRegressor(hidden_layer_sizes=(16, 4, 16), activation="tanh", max_iter=500,
                        early_stopping=True, random_state=seed)


def recon_error(ae, Z):
    return ((ae.predict(Z) - Z) ** 2).mean(axis=1)


def run_flag(mask, n=AE_RUN):
    """n초 연속이 완성된 행부터 True."""
    s = pd.Series(np.asarray(mask, dtype=int))
    return (s.rolling(n, min_periods=n).sum() == n).to_numpy()
