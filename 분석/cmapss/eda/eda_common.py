# =====================================================================
#  eda.py(fit)와 val_check.py(fit vs val)가 같이 쓰는 측정 함수
# =====================================================================
# 같은 정의로 fit·val을 재려고 한 파일에 모았다 (README "val 재측정 조건" V1~V6).
# 정규화 기준(평균·표준편차·초기 IQR·3분위 경계)은 언제나 fit 엔진에서만 구한다.
import os

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

HERE = os.path.dirname(os.path.abspath(__file__))
PREP = os.path.join(os.path.dirname(HERE), "prep")
SUBSETS = ["FD001", "FD002", "FD003", "FD004"]
KEY = ["subset", "op_cond"]
NEAR = 30          # E3
EARLY = 30         # E6·G3: 초기 구간 cycle <= 30
HI_SENSORS = ["sensor_2", "sensor_3", "sensor_4", "sensor_11", "sensor_17"]  # V1·V4
H3_SENSORS = ["sensor_7", "sensor_12", "sensor_15", "sensor_20", "sensor_21"]  # V3


def load():
    tr = pd.read_csv(os.path.join(PREP, "train_prep.csv"))
    split = pd.read_csv(os.path.join(PREP, "split_engines.csv"))
    tr = tr.merge(split, on=["subset", "unit"], validate="many_to_one")
    sensors = [c for c in tr.columns if c.startswith("sensor_")]
    return tr, sensors


def fit_stats(fit, sensors):
    """fit 엔진으로 정하는 기준값 전부: 조건별 평균·표준편차, 서브셋별 입력 센서(D10)."""
    nu = fit.groupby(KEY)[sensors].nunique()
    use = {s: [c for c in sensors if not (nu.loc[s, c] == 1).all()] for s in SUBSETS}
    return {"mu": fit.groupby(KEY)[sensors].mean(), "sd": fit.groupby(KEY)[sensors].std(ddof=0),
            "use": use, "sensors": sensors}


def zscore(df, st):
    s_ = st["sensors"]
    idx = pd.MultiIndex.from_frame(df[KEY])
    m = st["mu"].reindex(idx).set_index(df.index)
    s = st["sd"].reindex(idx).set_index(df.index)
    z = (df[s_] - m) / s.replace(0, np.nan)
    return z.where(s > 0, 0.0)


def with_z(df, st):
    out = pd.concat([df[["subset", "unit", "cycle", "op_cond", "rul"]], zscore(df, st)], axis=1)
    out["near"] = out.rul <= NEAR
    return out


def auc_table(dz, sensors=HI_SENSORS):
    """V1: 행 AUC (z가 클수록 고장 임박이라는 방향; 0.5 미만이면 반대 방향)."""
    return pd.DataFrame({s: [roc_auc_score(dz.loc[dz.subset == s, "near"], dz.loc[dz.subset == s, c])
                             for c in sensors] for s in SUBSETS}, index=sensors)


def tertile_edges(fitz):
    """V2: fit에서 s11·s4 3분위 경계."""
    return {s: {c: fitz.loc[fitz.subset == s, c].quantile([1 / 3, 2 / 3]).values for c in ["sensor_11", "sensor_4"]}
            for s in SUBSETS}


def top_top(dz, edges):
    rows = []
    for s in SUBSETS:
        d = dz[dz.subset == s]
        hi11 = d.sensor_11 > edges[s]["sensor_11"][1]
        hi4 = d.sensor_4 > edges[s]["sensor_4"][1]
        b = d.near.mean()
        rows.append({"subset": s, "기준선": b, "상상 행": int((hi11 & hi4).sum()),
                     "상상 비율": d.near[hi11 & hi4].mean(), "상상/기준선": d.near[hi11 & hi4].mean() / b,
                     "s11상·s4비상 행": int((hi11 & ~hi4).sum()), "s11상·s4비상 비율": d.near[hi11 & ~hi4].mean(),
                     "s11상 전체 비율": d.near[hi11].mean()})
    return pd.DataFrame(rows).set_index("subset")


def end_values(dz, sensors):
    return dz[dz.rul < 10].groupby(["subset", "unit"])[sensors].mean().reset_index()


def classify_frac(p):
    if p <= 0.05 or p >= 0.95:
        return "한 방향"
    if 0.2 <= p <= 0.8:
        return "두 갈래"
    return "애매"


def two_way_table(dz, sensors=H3_SENSORS):
    """V3: 엔진별 마지막 10 cycle 평균 z가 음수인 엔진 비율과 분류."""
    ev = end_values(dz, sensors)
    rows = []
    for s in SUBSETS:
        e = ev[ev.subset == s]
        for c in sensors:
            p = (e[c] < 0).mean()
            rows.append({"subset": s, "sensor": c, "엔진": len(e), "음수 비율": p, "분류": classify_frac(p)})
    return pd.DataFrame(rows)


def onset_rul(dz, k=1.0, win=10):
    """V4: 엔진별 열화 시작 RUL. HI = HI_SENSORS z 평균, win cycle 이동평균,
    자기 초기(cycle<=30) HI 평균 + k*표준편차를 넘어 끝까지 계속 위인 첫 cycle."""
    rows = []
    for (s, u), d in dz.sort_values("cycle").groupby(["subset", "unit"]):
        hi = d[HI_SENSORS].mean(axis=1).values
        cyc = d.cycle.values
        base = hi[cyc <= EARLY]
        thr = base.mean() + k * base.std()
        sm = pd.Series(hi).rolling(win, min_periods=win).mean().values
        above = (sm > thr) & (cyc > EARLY)
        # 끝에서부터 연속으로 위인 구간의 시작
        if not above[-1]:
            rows.append({"subset": s, "unit": u, "life": cyc.max(), "onset_rul": np.nan})
            continue
        i = len(above) - 1
        while i > 0 and above[i - 1]:
            i -= 1
        rows.append({"subset": s, "unit": u, "life": cyc.max(), "onset_rul": cyc.max() - cyc[i]})
    return pd.DataFrame(rows)


def early_iqr(fitz, sensors):
    early = fitz[fitz.cycle <= EARLY]
    q1 = early.groupby(KEY)[sensors].quantile(0.25)
    q3 = early.groupby(KEY)[sensors].quantile(0.75)
    return q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)


def out_count(dz, lo, hi, use):
    sensors = list(lo.columns)
    idx = pd.MultiIndex.from_frame(dz[KEY])
    L = lo.reindex(idx).set_index(dz.index)
    H = hi.reindex(idx).set_index(dz.index)
    mask = pd.DataFrame({c: dz.subset.map(lambda s, c=c: c in use[s]) for c in sensors})
    out = ((dz[sensors] < L) | (dz[sensors] > H)) & mask
    return out


def first_alarm(dz, n_out, need=3, run=3):
    """V6: cycle>30에서 범위 밖 센서 need개 이상이 run cycle 연속인 첫 시점의 RUL."""
    d = dz.assign(flag=(n_out >= need) & (dz.cycle > EARLY)).sort_values(["subset", "unit", "cycle"])
    rows = []
    for (s, u), g in d.groupby(["subset", "unit"]):
        r = g.flag.rolling(run, min_periods=run).sum().values
        hit = np.where(r == run)[0]
        rows.append({"subset": s, "unit": u,
                     "alarm_rul": g.rul.values[hit[0] - run + 1] if len(hit) else np.nan})
    return pd.DataFrame(rows)


def pooled_rho(df_raw, dz, subsets=("FD002", "FD004"), c="sensor_11"):
    """V5: 조건을 합친 상태의 Spearman(원값 vs z) + 조건 평균의 흩어짐."""
    rows = []
    for s in subsets:
        m = df_raw.subset == s
        rows.append({"subset": s,
                     "rho 원값": df_raw.loc[m, c].corr(df_raw.loc[m, "rul"], method="spearman"),
                     "rho z": dz.loc[m, c].corr(dz.loc[m, "rul"], method="spearman"),
                     "조건평균 흩어짐 원값": df_raw[m].groupby("op_cond")[c].mean().std(),
                     "조건평균 흩어짐 z": dz[m].groupby("op_cond")[c].mean().std()})
    return pd.DataFrame(rows).set_index("subset")
