# =====================================================================
#  모델링 공통: 정규화(D8) -> 창 피처(M5) -> 컷 평가(M2) -> 오토인코더(M7~M9) -> 지표(M3)
# =====================================================================
# cv.py(fit 안 GroupKFold), final.py(최종 학습·val 1회), predict.py(시뮬레이터용)가 같이 쓴다.
# 정규화 값·초기 IQR·임계값은 언제나 "그때의 학습 엔진"에서만 구한다.
import os

import numpy as np
import pandas as pd
from sklearn.neural_network import MLPRegressor

HERE = os.path.dirname(os.path.abspath(__file__))
PREP = os.path.join(os.path.dirname(HERE), "prep")
SUBSETS = ["FD001", "FD002", "FD003", "FD004"]
KEY = ["subset", "op_cond"]
CAP = 125         # G2
EARLY = 30        # G3: 정상 구간 cycle <= 30
W_LONG, W_SHORT = 30, 5   # M5
N_CUTS = 5        # M2
SEED = 42
OPS = ["op_setting_1", "op_setting_2", "op_setting_3"]
OP_ROUND = {"op_setting_1": 0, "op_setting_2": 2, "op_setting_3": 0}  # prep D2
# prep_log.txt 2절의 조건 번호 (train에 나온 조합만)
COND_ID = {(0.0, 0.0, 100.0): 0, (10.0, 0.25, 100.0): 1, (20.0, 0.7, 100.0): 2,
           (25.0, 0.62, 60.0): 3, (35.0, 0.84, 100.0): 4, (42.0, 0.84, 100.0): 5}


def load_train():
    tr = pd.read_csv(os.path.join(PREP, "train_prep.csv"))
    split = pd.read_csv(os.path.join(PREP, "split_engines.csv"))
    tr = tr.merge(split, on=["subset", "unit"], validate="many_to_one")
    return tr, [c for c in tr.columns if c.startswith("sensor_")]


def add_op_cond(df):
    """prep D2 규칙 그대로. train에 없는 조합이면 에러(E7과 별개로 조건 자체가 처음 보는 것)."""
    r = df[OPS].round(OP_ROUND) + 0.0
    keys = list(zip(r.op_setting_1, r.op_setting_2, r.op_setting_3))
    unknown = set(keys) - set(COND_ID)
    if unknown:
        raise ValueError(f"학습에 없는 운전 조건: {unknown}")
    return df.assign(op_cond=[COND_ID[k] for k in keys])


def fit_norm(train_df, sensors, subset):
    """학습 엔진에서 정규화 값(D8)·입력 센서(D10)·초기 IQR·학습 범위(E7)를 구한다."""
    d = train_df[train_df.subset == subset]
    nu = d.groupby("op_cond")[sensors].nunique()
    use = [c for c in sensors if not (nu[c] == 1).all()]
    early = d[d.cycle <= EARLY]
    q1, q3 = early.groupby("op_cond")[use].quantile(0.25), early.groupby("op_cond")[use].quantile(0.75)
    return {"subset": subset, "use": use,
            "mu": d.groupby("op_cond")[use].mean(), "sd": d.groupby("op_cond")[use].std(ddof=0),
            "iqr_lo": q1 - 1.5 * (q3 - q1), "iqr_hi": q3 + 1.5 * (q3 - q1),
            "min": d.groupby("op_cond")[use].min(), "max": d.groupby("op_cond")[use].max()}


def zscore(df, nrm):
    use = nrm["use"]
    m = nrm["mu"].reindex(df.op_cond.values).set_index(df.index)
    s = nrm["sd"].reindex(df.op_cond.values).set_index(df.index)
    z = (df[use] - m) / s.replace(0, np.nan)
    return z.where(s > 0, 0.0)


def out_of_range(df, nrm):
    """E7: 학습 범위(조건별 min~max) 밖 센서가 하나라도 있는 행."""
    use = nrm["use"]
    lo = nrm["min"].reindex(df.op_cond.values).set_index(df.index)
    hi = nrm["max"].reindex(df.op_cond.values).set_index(df.index)
    return ((df[use] < lo) | (df[use] > hi)).any(axis=1)


def features(df, nrm):
    """M5: 엔진별 cycle 순서로 짧은 창 평균·긴 창 평균·긴 창 기울기 + cycle. 각 행은 그 시점까지의 이력만 쓴다."""
    df = df.sort_values(["unit", "cycle"])
    z = zscore(df, nrm)
    use = nrm["use"]
    g = z.groupby(df.unit.values)
    m5 = g.rolling(W_SHORT, min_periods=1).mean().reset_index(level=0, drop=True)
    m30 = g.rolling(W_LONG, min_periods=1).mean().reset_index(level=0, drop=True)
    t = df.cycle.astype(float)
    tz = pd.concat([z.mul(t, axis=0)], axis=1)
    gt = t.groupby(df.unit.values)
    mt = gt.rolling(W_LONG, min_periods=1).mean().reset_index(level=0, drop=True)
    mtt = (t * t).groupby(df.unit.values).rolling(W_LONG, min_periods=1).mean().reset_index(level=0, drop=True)
    mtx = tz.groupby(df.unit.values).rolling(W_LONG, min_periods=1).mean().reset_index(level=0, drop=True)
    var_t = (mtt - mt * mt)
    slope = (mtx.sub(m30.mul(mt, axis=0))).div(var_t.replace(0, np.nan), axis=0).fillna(0.0)
    X = pd.concat([m5.add_suffix("_m5"), m30.add_suffix("_m30"), slope.add_suffix("_slope")], axis=1)
    X["cycle"] = df.cycle.values
    X = X.loc[df.index]
    cols = [f"{c}_m5" for c in use] + [f"{c}_m30" for c in use] + [f"{c}_slope" for c in use] + ["cycle"]
    return X[cols]


def cut_rows(df, seed=SEED):
    """M2: 평가 엔진마다 관측 길이 [31, 수명]에서 5번 무작위 -> 그 cycle 행의 인덱스."""
    idx = []
    for (s, u), g in df.groupby(["subset", "unit"]):
        life = int(g.cycle.max())
        rng = np.random.default_rng([seed, SUBSETS.index(s), int(u)])
        cuts = rng.integers(W_LONG + 1, life + 1, size=N_CUTS)
        sel = g.set_index("cycle").loc[cuts, "row_id"].values
        idx.extend(sel)
    return np.array(idx)


def rmse(y, p):
    return float(np.sqrt(np.mean((np.asarray(p) - np.asarray(y)) ** 2)))


def nasa_score(y, p):
    d = np.asarray(p) - np.asarray(y)
    return float(np.sum(np.where(d < 0, np.exp(-d / 13) - 1, np.exp(d / 10) - 1)))


def rul_metrics(rul_true, pred):
    capped = np.minimum(rul_true, CAP)
    return {"rmse": rmse(capped, pred), "rmse_uncapped": rmse(rul_true, pred),
            "nasa": nasa_score(capped, pred), "n": len(pred)}


# ---------------- 오토인코더 (M7~M9) ----------------
def make_ae(seed):
    return MLPRegressor(hidden_layer_sizes=(8, 3, 8), activation="tanh", max_iter=500,
                        early_stopping=True, random_state=seed)


def recon_error(ae, Z):
    return np.mean((ae.predict(Z) - Z) ** 2, axis=1)


def first_alarm_rul(df, flag, n):
    """M9: cycle>30에서 flag가 n cycle 연속인 첫 시점의 실제 RUL (없으면 NaN = 놓침)."""
    d = df.assign(flag=flag & (df.cycle > EARLY)).sort_values(["unit", "cycle"])
    out = {}
    for u, g in d.groupby("unit"):
        r = g.flag.astype(int).rolling(n, min_periods=n).sum().values
        hit = np.where(r == n)[0]
        out[u] = float(g.rul.values[hit[0]]) if len(hit) else np.nan  # 연속이 완성된 시점(경보가 실제로 울리는 때)
    return pd.Series(out)


def alarm_metrics(lead):
    lead = pd.Series(lead)
    return {"engines": int(len(lead)), "early_rate": float((lead > CAP).mean()),
            "miss_rate": float(lead.isna().mean()), "lead_median": float(lead.median()),
            "lead_q25": float(lead.quantile(0.25)), "lead_q75": float(lead.quantile(0.75))}


def iqr_flag(df, nrm, need=3):
    """M10 기준 모델: 초기 IQR 밖 센서가 need개 이상인 행."""
    use = nrm["use"]
    lo = nrm["iqr_lo"].reindex(df.op_cond.values).set_index(df.index)
    hi = nrm["iqr_hi"].reindex(df.op_cond.values).set_index(df.index)
    return ((df[use] < lo) | (df[use] > hi)).sum(axis=1) >= need
