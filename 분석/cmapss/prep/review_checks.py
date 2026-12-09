# =====================================================================
#  김따짐 전처리 비판 반영용 재계산 (1·2·5번)
# =====================================================================
# 입력: ../cmapss_train.csv, ../cmapss_test.csv, train_prep.csv(op_cond·rul 재사용)
#       ../cmapss_test_rul.csv(test 정답)는 열지 않는다.
# 출력: 콘솔 -> review_checks_log.txt  (preprocess.py 실행 뒤에 돌린다)
# 1절 표는 train 전체·라벨을 본 값 -> 이걸 보고 바꾼 D3는 '결과를 보고 고른 조건'(해석 보류)
# 실행: python -X utf8 review_checks.py > review_checks_log.txt
import os

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
SENSORS = [f"sensor_{i}" for i in range(1, 22)]
KEY = ["subset", "op_cond"]
NEAR_FAIL = 30
SEED = 42
pd.set_option("display.width", 220)
pd.set_option("display.max_columns", 40)
pd.set_option("display.max_rows", 300)


def title(s):
    print("\n" + "=" * 70 + "\n" + s + "\n" + "=" * 70)


raw_tr = pd.read_csv(os.path.join(SRC, "cmapss_train.csv"), dtype=str)
raw_te = pd.read_csv(os.path.join(SRC, "cmapss_test.csv"), dtype=str)
step = {c: 10.0 ** -int(raw_tr[c].str.extract(r"\.(\d+)$")[0].str.len().fillna(0).max()) for c in SENSORS}
prep_tr = pd.read_csv(os.path.join(HERE, "train_prep.csv"))
prep_te = pd.read_csv(os.path.join(HERE, "test_prep.csv"))
tr = raw_tr.drop(columns="subset").apply(pd.to_numeric)
tr.insert(0, "subset", raw_tr.subset)
te = raw_te.drop(columns="subset").apply(pd.to_numeric)
te.insert(0, "subset", raw_te.subset)
# preprocess.py와 같은 행 순서라 op_cond·rul을 그대로 붙인다(키로 검산)
assert (tr[["subset", "unit", "cycle"]].values == prep_tr[["subset", "unit", "cycle"]].values).all()
assert (te[["subset", "unit", "cycle"]].values == prep_te[["subset", "unit", "cycle"]].values).all()
tr["op_cond"], tr["rul"], te["op_cond"] = prep_tr.op_cond, prep_tr.rul, prep_te.op_cond
tr["engine"] = tr.subset + "_" + tr.unit.astype(str)
te["engine"] = te.subset + "_" + te.unit.astype(str)
near = tr.rul <= NEAR_FAIL

# #####################################################################
title("1. 비판 1: 지운 센서 10·16 vs 남긴 센서, 같은 표 (FD003·FD004, (subset,op_cond)별)")
# #####################################################################
# 지표 A: 최빈값이 아닌 값이 나온 행 -> 그 행의 RUL<=30 비율, 행·엔진 수 (모든 센서에 같은 정의 적용)
# 지표 B: 묶음 안 Spearman(값, rul) -> 추세 세기 (고유값이 적은 센서도 잴 수 있음)
# 주의: 둘 다 train 전체(709대)·라벨을 본 값. 이걸 보고 D3를 바꾸면 "결과를 보고 고른 조건" -> 해석 보류.
CHECK = ["sensor_10", "sensor_16", "sensor_6", "sensor_2", "sensor_11", "sensor_15", "sensor_17", "sensor_9"]
rows = []
for (s, k), d in tr[tr.subset.isin(["FD003", "FD004"])].groupby(KEY):
    nf = d.rul <= NEAR_FAIL
    for c in CHECK:
        nm = d[c] != d[c].mode().iloc[0]
        rows.append({"subset": s, "op_cond": k, "sensor": c, "고유값": d[c].nunique(),
                     "최빈값 아닌 행": int(nm.sum()), "그 행 비율": nm.mean(),
                     "그 행 엔진 수": d.loc[nm, "engine"].nunique(), "엔진 수": d.engine.nunique(),
                     "그 행 RUL<=30 비율": nf[nm].mean() if nm.any() else np.nan,
                     "묶음 기준선": nf.mean(),
                     "spearman(값,rul)": d[c].corr(d.rul, method="spearman")})
t = pd.DataFrame(rows)
t["배수"] = t["그 행 RUL<=30 비율"] / t["묶음 기준선"]
print(t.round(3).to_string(index=False))
print("\n센서별 요약(FD003·FD004 묶음 7개 평균, NaN 묶음 제외 — sensor_16은 FD004 2개 묶음 평균):|spearman|, 배수, 최빈값 아닌 행 비율")
summ = t.assign(abs_sp=t["spearman(값,rul)"].abs()).groupby("sensor")[["abs_sp", "배수", "그 행 비율"]].mean()
print(summ.loc[CHECK].round(3).to_string())
print("\n참고 FD001·FD002 sensor_10·16 묶음별 |spearman| (FD001은 상수라 NaN):")
for (s, k), d in tr[tr.subset.isin(["FD001", "FD002"])].groupby(KEY):
    print(f"  {s} op{k}: s10 {abs(d.sensor_10.corr(d.rul, method='spearman')):.3f}, "
          f"s16 {abs(d.sensor_16.corr(d.rul, method='spearman')):.3f}")

# #####################################################################
title("2. 비판 2: test가 train 범위 밖인 행 — (subset, op_cond)별 train min~max 기준")
# #####################################################################
KEEP = [c for c in prep_te.columns if c.startswith("sensor_")]
bounds_lo = tr.groupby(KEY)[KEEP].min()
bounds_hi = tr.groupby(KEY)[KEEP].max()
idx = pd.MultiIndex.from_frame(te[KEY])
blo = bounds_lo.reindex(idx).set_index(te.index)
bhi = bounds_hi.reindex(idx).set_index(te.index)
assert blo.notna().all().all()
outm = (te[KEEP] < blo) | (te[KEEP] > bhi)
per = pd.DataFrame({"행": outm.sum(), "엔진": [te.loc[outm[c], "engine"].nunique() for c in KEEP]})
print("센서별 (test 104,897행·707대 중):")
print(per[per["행"] > 0].to_string())
anyo = outm.any(axis=1)
print(f"\n한 센서라도 범위 밖 행: {int(anyo.sum())} ({anyo.mean():.4f}), 엔진 {te.loc[anyo, 'engine'].nunique()}대")
g = te.assign(o=anyo).groupby(KEY).agg(행=("o", "size"), 범위밖행=("o", "sum"),
                                     범위밖엔진=("engine", lambda e: e[anyo.loc[e.index]].nunique()))
print("\n(subset, op_cond)별:")
print(g.to_string())
print("\n참고 — 합친 범위(처음 계산 방식):", int(((te[KEEP] < tr[KEEP].min()) | (te[KEEP] > tr[KEEP].max())).sum().sum()), "칸")

# #####################################################################
title("3. 비판 5: D7 엔진 분할 뒤 학습용 엔진만으로 D3 재판정")
# #####################################################################
eng = tr[["subset", "unit", "engine"]].drop_duplicates().reset_index(drop=True)
fit_e, val_e = train_test_split(eng, test_size=0.2, stratify=eng.subset, random_state=SEED)
split = pd.concat([fit_e.assign(part="fit"), val_e.assign(part="val")]).sort_values(["subset", "unit"])
assert split.engine.is_unique and len(split) == 709
print(split.groupby(["subset", "part"]).size().unstack())
# split_engines.csv 는 preprocess.py가 쓴다. 여기선 같은지만 확인
saved = pd.read_csv(os.path.join(HERE, "split_engines.csv"))
assert saved[["subset", "unit", "part"]].reset_index(drop=True).equals(split[["subset", "unit", "part"]].reset_index(drop=True))
print("split_engines.csv(preprocess.py 출력)와 같은 분할: 확인")


def d3(df, by):
    sd = df.groupby(by)[SENSORS].std(ddof=0)
    return sorted([c for c in SENSORS if (sd[c] < step[c]).all()], key=lambda c: int(c.split("_")[1]))


fit = tr[tr.engine.isin(fit_e.engine)]
full_drop, fit_drop = d3(tr, KEY), d3(fit, KEY)
print("v1 D3 제거(train 709대):", full_drop)
print("v1 D3 제거(학습용", fit_e.shape[0], "대만):", fit_drop, "-> 같음" if full_drop == fit_drop else "-> 다름")
print("sensor_10 묶음내 std 최대: 709대", round(tr.groupby(KEY).sensor_10.std(ddof=0).max(), 4),
      "/ 학습용", round(fit.groupby(KEY).sensor_10.std(ddof=0).max(), 4))
print("\nv1 기준(참고, 표준편차 < 최소 단위) 서브셋별 판정, 학습용 엔진 기준:")
for s in ["FD001", "FD002", "FD003", "FD004"]:
    print(f"  {s}:", d3(fit[fit.subset == s], KEY))
