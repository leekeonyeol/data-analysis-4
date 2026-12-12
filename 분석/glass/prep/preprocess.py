# =====================================================================
#  Liveline 전처리: 점검 -> 시간 분할(60/20/20, purge) -> 목표 지점 적격 -> 허용 폭 -> 저장
# =====================================================================
# 입력: ../liveline.csv (전처리 전 기준 데이터, 읽기만 함)
# 출력: fitval_prep.csv      fit+val 행 (입력 + 1단 Actual(0 -> 빈 값) + setpoint + 표시 컬럼)
#       test_inputs.csv      test 행 입력만 (1단 Actual 없음)
#       test_labels_locked.csv  test 행 1단 Actual 원문 그대로. 이 스크립트는 값을 옮기기만 하고 통계를 내지 않는다.
#       targets.csv          지점별 적격 판정·허용 폭 (fit 구간만으로 계산)
#       input_columns.csv    입력 후보 컬럼과 제외 이유
# 결정 근거: ../README.md P1~P11, A1~A5 (P5는 1회차 진단 뒤 사후 수정). test 정답 열람 0회(P4).
# 1회차(P5 수정 전) 출력은 prep_log_run1_stopped.txt 에 기록용 보존.
# 실행: python -X utf8 preprocess.py > prep_log.txt
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
FIT_END, VAL_END = 8452, 11270   # P3: int(n*0.6), int(n*0.8)
PURGE = 120                      # P3
ZERO_MAX, NUNIQ_MIN, STD_MIN = 0.20, 20, 0.01   # P6 (zero_rate = 누락 비율)
MISS_MAX = 0.001   # P5 사후 수정(1회차 진단 뒤): Actual ≤ 0.001mm = 측정 누락. 0 근처 값·누락 경계 보간 흔적
K_MAD, RUN_MIN = 3 * 1.4826, 3   # A1, A2
IQR_K = 1.5                      # P10
pd.set_option("display.width", 220)
pd.set_option("display.max_columns", 40)
pd.set_option("display.max_rows", 200)


def title(s):
    print("\n" + "=" * 70 + "\n" + s + "\n" + "=" * 70)


raw = pd.read_csv(os.path.join(SRC, "liveline.csv"), dtype=str)
cols = list(raw.columns)
# notes_on_dataset.txt 열 범위
GROUPS = [("time", 0, 0), ("ambient", 1, 2), ("m1_raw", 3, 6), ("m1_proc", 7, 14), ("m2_raw", 15, 18),
          ("m2_proc", 19, 26), ("m3_raw", 27, 30), ("m3_proc", 31, 38), ("combiner", 39, 41),
          ("stage1_out", 42, 71), ("m4", 72, 78), ("m5", 79, 85), ("stage2_out", 86, 115)]
group_of = {cols[i]: g for g, a, b in GROUPS for i in range(a, b + 1)}
INPUT_CAND = cols[1:42]                                       # P9
S1_ACT = [f"Stage1.Output.Measurement{k}.U.Actual" for k in range(15)]
S1_SP = [f"Stage1.Output.Measurement{k}.U.Setpoint" for k in range(15)]
assert set(S1_ACT + S1_SP) == set(cols[42:72])

# #####################################################################
title("1. 처리 전 점검 (전체 행: 입력·setpoint / 1단 Actual은 fit만)")
# #####################################################################
print("행", len(raw), "/ 컬럼", raw.shape[1])
print(pd.Series({g: b - a + 1 for g, a, b in GROUPS}, name="컬럼 수").to_string())
num = raw.drop(columns="time_stamp").apply(pd.to_numeric, errors="coerce")
print("결측 칸:", int(raw.isna().sum().sum()), "/ 숫자로 안 읽히는 칸:", int(num.isna().sum().sum()),
      "/ 완전 중복 행:", int(raw.duplicated().sum()), "/ time_stamp 뺀 중복:", int(raw.iloc[:, 1:].duplicated().sum()))
ts = pd.to_datetime(raw.time_stamp)
print("기간:", ts.min(), "~", ts.max(), "/ 간격(초) 분포:", ts.diff().dt.total_seconds().value_counts().to_dict())
print("마지막-처음 초:", int((ts.max() - ts.min()).total_seconds()), "= 행 수 - 1:", len(raw) - 1)

df = num.copy()
df.insert(0, "time_stamp", raw.time_stamp)
df.insert(0, "t", np.arange(len(df)))
df["part"] = np.where(df.t < FIT_END, "fit", np.where(df.t < VAL_END, "val", "test"))
start = {"fit": 0, "val": FIT_END, "test": VAL_END}
df["purge"] = ((df.part != "fit") & (df.t - df.part.map(start) < PURGE)).astype(int)
df["sp_zero"] = (df[S1_SP] == 0).any(axis=1).astype(int)
print("\nsetpoint = 0 행(P7):", int(df.sp_zero.sum()), "/ 15개 지점이 같이 0인가:",
      bool(((df[S1_SP] == 0).all(axis=1) == df.sp_zero.astype(bool)).all()),
      "/ 구간:", df.loc[df.sp_zero == 1, "part"].value_counts().to_dict())
print("2단 setpoint 고유값:", df[[c for c in cols[86:116] if c.endswith("Setpoint")]].nunique().unique().tolist())

# #####################################################################
title("2. 시간 분할 (P3)")
# #####################################################################
seg = df.groupby("part", sort=False).agg(행=("t", "size"), 시작=("time_stamp", "first"), 끝=("time_stamp", "last"),
                                        purge=("purge", "sum"), sp_zero=("sp_zero", "sum"))
seg["라벨 후보 행"] = seg.행 - seg.purge - seg.sp_zero
print(seg)
assert seg.행.sum() == len(raw)

fit = df[(df.part == "fit") & (df.sp_zero == 0)]     # 목표 기준 계산 행 (purge는 fit에 없음)

# #####################################################################
title("3. 입력 후보 41개 (P9·P10: 전체 행, 입력은 정답이 아님)")
# #####################################################################
inp = pd.DataFrame(index=INPUT_CAND)
inp["group"] = [group_of[c] for c in INPUT_CAND]
inp["fit_nunique"] = df.loc[df.part == "fit", INPUT_CAND].nunique()
inp["fit_min"] = df.loc[df.part == "fit", INPUT_CAND].min()
inp["fit_max"] = df.loc[df.part == "fit", INPUT_CAND].max()
inp["fit_skew"] = df.loc[df.part == "fit", INPUT_CAND].skew().round(2)
inp["neg_all"] = (df[INPUT_CAND] < 0).sum()            # 물리적으로 불가능 후보(온도·압력·전류·회전수 음수)
inp["zero_all"] = (df[INPUT_CAND] == 0).sum()
q1, q3 = df.loc[df.part == "fit", INPUT_CAND].quantile(.25), df.loc[df.part == "fit", INPUT_CAND].quantile(.75)
lo, hi = q1 - IQR_K * (q3 - q1), q3 + IQR_K * (q3 - q1)
inp["fit_iqr_out"] = ((df.loc[df.part == "fit", INPUT_CAND] < lo) | (df.loc[df.part == "fit", INPUT_CAND] > hi)).sum()
for p in ["val", "test"]:   # fit 범위 밖 (학습 범위 밖 표시용)
    x = df.loc[df.part == p, INPUT_CAND]
    inp[f"{p}_out_of_fit_range"] = ((x < inp.fit_min) | (x > inp.fit_max)).sum()
inp["use"] = inp.fit_nunique > 1
inp["drop_reason"] = np.where(inp.use, "", "fit 상수(고유값 1)")
print(inp.to_string())
print("\n음수 값이 있는 입력 컬럼:", inp.index[inp.neg_all > 0].tolist())
INPUTS = inp.index[inp.use].tolist()
print("입력 후보 남은 수:", len(INPUTS), "/ 제외:", inp.index[~inp.use].tolist())

# #####################################################################
title("4. 1단 출력 지점 적격 (P5·P6, fit 구간 sp_zero 제외 행만)")
# #####################################################################
rows = []
for k, (a, s) in enumerate(zip(S1_ACT, S1_SP)):
    v = fit[a]
    nz = v[v > MISS_MAX]
    sp = fit[s].iloc[0]
    e = nz - sp
    med, mad = e.median(), (e - e.median()).abs().median()
    r = dict(point=k, setpoint=sp, fit_rows=len(v), zero_rate=round((v <= MISS_MAX).mean(), 4),
             n_zero=int((v == 0).sum()), n_neg_tiny=int(((v < 0) & (v >= -0.1)).sum()),
             n_neg_clear=int((v < -0.1).sum()), n_pos_tiny=int(((v > 0) & (v <= MISS_MAX)).sum()), nz_nunique=nz.nunique(), nz_std=round(nz.std(), 4),
             nz_min=nz.min(), nz_median=nz.median(), nz_max=nz.max(), nz_skew=round(nz.skew(), 2),
             err_median=round(med, 4), mad=round(mad, 4), tol=round(K_MAD * mad, 4))
    r["lo"], r["hi"] = round(sp + med - r["tol"], 4), round(sp + med + r["tol"], 4)
    r["eligible"] = bool(r["zero_rate"] <= ZERO_MAX and r["nz_nunique"] >= NUNIQ_MIN and r["nz_std"] > STD_MIN)
    rows.append(r)
tg = pd.DataFrame(rows)
assert (tg[["n_zero", "n_neg_tiny", "n_neg_clear", "n_pos_tiny"]].sum(axis=1) == (tg.zero_rate * tg.fit_rows).round()).all()
print("누락으로 처리한 칸 종류별 합(fit): 0", tg.n_zero.sum(), "/ 음수 -0.1 이상", tg.n_neg_tiny.sum(),
      "/ 뚜렷한 음수(< -0.1)", tg.n_neg_clear.sum(), tg.loc[tg.n_neg_clear > 0, ["point", "n_neg_clear"]].values.tolist(),
      "/ 0 < v ≤ 0.001", tg.n_pos_tiny.sum())
elig = tg[tg.eligible]
rep = int(elig.sort_values(["zero_rate", "point"]).point.iloc[0]) if len(elig) else None
tg["representative"] = tg.point == rep
print(tg.to_string(index=False))
print("\n적격 지점:", elig.point.tolist(), f"({len(elig)}개) / 대표 지점(P6):", rep)
print("부적격 이유:")
for _, r in tg[~tg.eligible].iterrows():
    why = [f"누락 비율 {r.zero_rate:.1%} > 20%" if r.zero_rate > ZERO_MAX else "",
           f"고유값 {r.nz_nunique} < 20" if r.nz_nunique < NUNIQ_MIN else "",
           f"표준편차 {r.nz_std} ≤ 0.01" if r.nz_std <= STD_MIN else ""]
    print(f"  지점 {r.point}:", ", ".join(w for w in why if w))
print("\n참고(경보 정의 A1): setpoint와 fit 중앙값의 차 = err_median. |차| > tol 인 지점은 setpoint ± tol 로 잡으면 평소 대부분이 이탈이 된다:",
      tg.loc[tg.err_median.abs() > tg.tol, "point"].tolist())

# #####################################################################
title("5. 품질 이탈 사건 (A1·A2, fit 구간만, 기록용)")
# #####################################################################
def runs(mask, min_len):
    # mask가 min_len 이상 연속인 구간 [시작, 끝] 목록
    m = mask.to_numpy().astype(int)
    d = np.diff(np.r_[0, m, 0])
    st, en = np.where(d == 1)[0], np.where(d == -1)[0]
    keep = (en - st) >= min_len
    return list(zip(st[keep], en[keep] - 1))


fitall = df[df.part == "fit"].reset_index(drop=True)
line_ex = np.zeros(len(fitall), bool)
ev = []
for _, r in tg.iterrows():
    a = S1_ACT[int(r.point)]
    valid = (fitall[a] > MISS_MAX) & (fitall.sp_zero == 0)
    out = valid & ((fitall[a] < r.lo) | (fitall[a] > r.hi))
    rr = runs(out, RUN_MIN)
    in_ev = np.zeros(len(fitall), bool)
    for s, e in rr:
        in_ev[s:e + 1] = True
    if r.eligible:
        line_ex |= in_ev
    ev.append(dict(point=int(r.point), eligible=r.eligible, out_1s_rate=round(out[valid].mean(), 4),
                   events=len(rr), event_sec=int(in_ev.sum()),
                   median_len=float(np.median([e - s + 1 for s, e in rr])) if rr else 0))
ev = pd.DataFrame(ev)
print(ev.to_string(index=False))
lr = runs(pd.Series(line_ex), 1)
print(f"\n라인 단위 이탈(A3, 적격 지점 중 하나라도 사건 중): {int(line_ex.sum())}초 / {len(fitall)}초 = {line_ex.mean():.3f}, 구간 {len(lr)}개")
tg = tg.merge(ev.drop(columns="eligible"), on="point")

# #####################################################################
title("6. 저장 + assert")
# #####################################################################
FLAGS = ["t", "time_stamp", "part", "purge", "sp_zero"]
fv = df[df.part != "test"][FLAGS + INPUTS + S1_ACT + S1_SP].copy()
fv[S1_ACT] = fv[S1_ACT].mask(fv[S1_ACT] <= MISS_MAX)   # P5(사후 수정): ≤ 0.001mm = 측정 누락
te_in = df[df.part == "test"][FLAGS + INPUTS + S1_SP]
te_lab = raw.loc[df.part == "test", S1_ACT].copy()    # 원문 문자열 그대로 (통계 계산 없음, P4)
te_lab.insert(0, "t", df.loc[df.part == "test", "t"])

assert len(fv) + len(te_in) == len(raw) and len(te_lab) == len(te_in)
assert not fv.duplicated(subset=["t"]).any() and not df.drop(columns=["t"]).duplicated().any()
assert fv[INPUTS].notna().all().all() and te_in[INPUTS].notna().all().all()   # 입력은 빈 값 0
assert (df[S1_SP].isin([0]) | (df[S1_SP] > 0)).all().all()
print("assert 통과: 행 합 = 원본, 중복 0, 입력 빈 값 0, setpoint ≥ 0")
print("fit+val 1단 Actual 빈 값(= 0 누락, 지점별, fit만):", fv[fv.part == "fit"][S1_ACT].isna().sum().tolist())
print("처리 전후 행:", len(raw), "->", len(fv) + len(te_in), "(지운 행 0)")
print("처리 전후 컬럼: 116 ->", fv.shape[1], "(fit+val) /", te_in.shape[1], "(test 입력) /", te_lab.shape[1], "(test 라벨)")

for name, obj in [("fitval_prep.csv", fv), ("test_inputs.csv", te_in), ("test_labels_locked.csv", te_lab),
                  ("targets.csv", tg), ("input_columns.csv", inp.rename_axis("column").reset_index())]:
    path = os.path.join(HERE, name)
    assert not os.path.exists(path), f"{name}이 이미 있다. 덮어쓰지 않는다."
    obj.to_csv(path, index=False)
    print("저장:", path, obj.shape)
