# =====================================================================
#  김따짐 전처리 비판 재계산 (README R1~R16)
# =====================================================================
# 입력: fitval_prep.csv, targets.csv, input_columns.csv (preprocess.py 출력, 읽기만 함)
#       test_labels_locked.csv 는 열지 않는다. test_inputs.csv 도 이 스크립트는 쓰지 않는다.
# 출력: review_checks_log.txt (stdout), events_r1.csv (fit+val 행별 수준·사건 표시)
# val 1단 출력(정답)을 처음 읽는 실행이다(분포·사건 비율만, 모델 성능 아님).
# 실행: python -X utf8 review_checks.py > review_checks_log.txt
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
SEED = 42
NEAR = 5                  # R3
LWIN, LMIN = 30, 10       # R1 수준: 과거 30초 중앙값, 유효 10개 이상
Q_LO, Q_HI = 1, 99        # R1 관리 범위 (fit L 퍼센타일)
SPIKE_Q = (0.5, 99.5)     # R1 짧은 튐
EV_MIN, EV_GAP = 10, 60   # R1 사건 최소 지속·합치는 틈
NORM_PAD = 60             # R4
PURGE = 360               # R7
REP = 0
pd.set_option("display.width", 220)
pd.set_option("display.max_columns", 40)


def title(s):
    print("\n" + "=" * 70 + "\n" + s + "\n" + "=" * 70)


def runs(mask):
    # True 연속 구간 [시작, 끝] (끝 포함)
    m = np.asarray(mask, dtype=int)
    d = np.diff(np.r_[0, m, 0])
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0] - 1))


def events(mask):
    # R1: 10초 이상 구간만 -> 틈 60초 미만이면 합침
    rr = [(s, e) for s, e in runs(mask) if e - s + 1 >= EV_MIN]
    out = []
    for s, e in rr:
        if out and s - out[-1][1] - 1 < EV_GAP:
            out[-1] = (out[-1][0], e)
        else:
            out.append((s, e))
    return out


def ev_mask(ev, n):
    m = np.zeros(n, bool)
    for s, e in ev:
        m[s:e + 1] = True
    return m


def hit_prob(starts, idx, H):
    # 무작위 1초 경보가 (t, t+H] 안 사건 시작을 맞힐 확률 = 그런 t의 비율 (idx = 평가 행 위치)
    cover = np.zeros(idx.max() + H + 2, bool)
    for s in starts:
        cover[max(s - H, 0):s] = True
    return cover[idx].mean()


fv = pd.read_csv(os.path.join(HERE, "fitval_prep.csv"))
tg = pd.read_csv(os.path.join(HERE, "targets.csv"))
inp = pd.read_csv(os.path.join(HERE, "input_columns.csv"))
ELIG = tg.loc[tg.eligible, "point"].tolist()
A = {k: f"Stage1.Output.Measurement{k}.U.Actual" for k in range(15)}
n = len(fv)
is_fit = (fv.part == "fit").to_numpy()
val_start = int(fv.loc[fv.part == "val", "t"].min())
val_eval = ((fv.part == "val") & (fv.t - val_start >= PURGE)).to_numpy()   # R7 purge 360
print("fit 행", is_fit.sum(), "/ val 평가 행(purge 360 뒤)", val_eval.sum())

# #####################################################################
title("1. 옛 정의(A1·A2: fit 강건 3σ, 3초 연속) 를 val에 그대로 적용")
# #####################################################################
old = []
line_old = {"fit": np.zeros(n, bool), "val": np.zeros(n, bool)}
for k in ELIG:
    r = tg.set_index("point").loc[k]
    y = fv[A[k]]
    valid = y.notna() & (fv.sp_zero == 0)
    out = (valid & ((y < r.lo) | (y > r.hi))).to_numpy()
    rr = [(s, e) for s, e in runs(out) if e - s + 1 >= 3]
    m = ev_mask(rr, n)
    line_old["fit"] |= m
    row = {"point": k}
    for nm, seg in [("fit", is_fit), ("val", val_eval)]:
        row[f"{nm}_1s_out"] = round(out[seg & valid.to_numpy()].mean(), 4)
        row[f"{nm}_event_sec"] = round(m[seg].mean(), 4)
    old.append(row)
old = pd.DataFrame(old)
print(old.to_string(index=False))
print(f"라인(하나라도) 이탈 초 비율: fit {line_old['fit'][is_fit].mean():.3f} / val {line_old['fit'][val_eval].mean():.3f}")

# #####################################################################
title("2. 누락 구간 모양 (fit, 적격 지점, R3)")
# #####################################################################
shape = []
for k in ELIG:
    miss = (fv[A[k]].isna() & (fv.sp_zero == 0)).to_numpy() & is_fit
    rr = runs(miss)
    L = np.array([e - s + 1 for s, e in rr]) if rr else np.array([0])
    shape.append(dict(point=k, miss_cells=int(miss.sum()), runs=len(rr), single_cell_runs=int((L == 1).sum()),
                      len_median=float(np.median(L)), len_max=int(L.max()),
                      cells_in_runs_ge60=int(L[L >= 60].sum())))
print(pd.DataFrame(shape).to_string(index=False))
y13 = fv[A[13]]
low = (y13 > 0.001) & (y13 < 0.316) & is_fit
missing13 = y13.isna().to_numpy()
near13 = pd.Series(missing13).rolling(2 * NEAR + 1, center=True, min_periods=1).max().astype(bool).to_numpy()
print(f"\n지점 13의 0.001 < v < 0.316 값: {int(low.sum())}칸, 그중 누락 앞뒤 {NEAR}초 안: {int((low & near13).sum())}칸")


def near_mask(miss, nn):
    if nn == 0:
        return np.zeros(len(miss), bool)
    return pd.Series(miss).rolling(2 * nn + 1, center=True, min_periods=1).max().astype(bool).to_numpy() & ~miss


# #####################################################################
title("3. 새 정의(R1·R3) 수준·사건 — fit / val")
# #####################################################################
def build(nn):
    lev, rng, ev, spk = {}, {}, {}, {}
    for k in ELIG:
        y = fv[A[k]].where(fv.sp_zero == 0)
        miss = y.isna().to_numpy()
        y = y.mask(near_mask(miss, nn))
        L = y.rolling(LWIN, min_periods=LMIN).median()        # 과거 30초(현재 포함)만
        lo, hi = np.nanpercentile(L[is_fit], [Q_LO, Q_HI])
        outL = ((L < lo) | (L > hi)).to_numpy()
        ev[k] = events(outL)
        slo, shi = np.nanpercentile(y[is_fit], SPIKE_Q)
        spk[k] = (((y < slo) | (y > shi)).to_numpy() & ~outL & L.notna().to_numpy())
        lev[k], rng[k] = L, (lo, hi)
    return lev, rng, ev, spk


lev, rng, ev, spk = build(NEAR)
rows = []
for k in ELIG:
    m = ev_mask(ev[k], n)
    st = np.array([s for s, _ in ev[k]])
    rows.append(dict(point=k, L_lo=round(rng[k][0], 3), L_hi=round(rng[k][1], 3),
                     fit_events=int((st < is_fit.sum()).sum()), fit_event_sec=round(m[is_fit].mean(), 4),
                     val_events=int(np.isin(st, np.where(val_eval)[0]).sum()), val_event_sec=round(m[val_eval].mean(), 4),
                     fit_spike_sec=int(spk[k][is_fit].sum()), val_spike_sec=int(spk[k][val_eval].sum()),
                     L_defined_fit=round(lev[k][is_fit].notna().mean(), 4)))
r1 = pd.DataFrame(rows)
print(r1.to_string(index=False))

masks = {k: ev_mask(ev[k], n) for k in ELIG}
prim = masks[REP]
cnt_all = sum(masks[k].astype(int) for k in ELIG)
cnt_no1 = sum(masks[k].astype(int) for k in ELIG if k != 1)
lines = {"주: 지점 0 단독": events(prim),
         "보조: 2개 이상 동시(지점 1 포함)": events(cnt_all >= 2),
         "보조: 2개 이상 동시(지점 1 제외)": events(cnt_no1 >= 2)}
print("\n라인 단위(R2). 사건은 다시 10초·60초 규칙 적용. 시간당 = 사건 시작 수 / 시간")
fit_idx, val_idx = np.where(is_fit)[0], np.where(val_eval)[0]
summ = []
for nm, e in lines.items():
    m = ev_mask(e, n)
    st = np.array([s for s, _ in e])
    row = {"정의": nm}
    for seg, idx in [("fit", fit_idx), ("val", val_idx)]:
        s_in = st[np.isin(st, idx)] if len(st) else st
        row[f"{seg}_사건"] = len(s_in)
        row[f"{seg}_시간당"] = round(len(s_in) / (len(idx) / 3600), 2)
        row[f"{seg}_사건초비율"] = round(m[idx].mean(), 4)
        for H in (60, 300):
            row[f"{seg}_무작위적중H{H}"] = round(hit_prob(s_in, idx, H), 3) if len(s_in) else 0.0
    summ.append(row)
summ = pd.DataFrame(summ)
print(summ.T.to_string())

# #####################################################################
title("4. A4 정상 행 (R4: fit, 지점 0 수준 정의됨 + 앞뒤 60초 주 사건 없음)")
# #####################################################################
pad = pd.Series(prim).rolling(2 * NORM_PAD + 1, center=True, min_periods=1).max().astype(bool).to_numpy()
normal = is_fit & lev[REP].notna().to_numpy() & ~pad
print(f"정상 행 {int(normal.sum())} / fit {int(is_fit.sum())} = {normal[is_fit].mean():.3f}")
pad_old = pd.Series(line_old["fit"]).rolling(2 * NORM_PAD + 1, center=True, min_periods=1).max().astype(bool).to_numpy()
print(f"(참고) 옛 정의 라인 '하나라도' 기준 정상 행: {int((is_fit & ~pad_old).sum())}")

# #####################################################################
title("5. 민감도 (기준은 바꾸지 않음)")
# #####################################################################
for nn in (0, 5, 10):
    _, _, e2, _ = build(nn)
    m0 = ev_mask(e2[REP], n)
    ma = sum(ev_mask(e2[k], n).astype(int) for k in ELIG) >= 2
    print(f"R3 누락 앞뒤 {nn:>2}초 제외: 지점 0 사건초 fit {m0[is_fit].mean():.4f} val {m0[val_eval].mean():.4f}"
          f" / 2개 이상 동시 fit {ma[is_fit].mean():.4f} val {ma[val_eval].mean():.4f}")
for th in (0.15, 0.20, 0.25):
    print(f"R12 누락 문턱 {th:.0%}: 적격 {tg.loc[tg.zero_rate <= th, 'point'].tolist()}")

# #####################################################################
title("6. setpoint 0 인 56행 (R13)")
# #####################################################################
INPUTS = inp.loc[inp.use, "column"].tolist()
sp = np.where(fv.sp_zero == 1)[0]
for s, e in runs(fv.sp_zero == 1):
    around = np.r_[max(s - 300, 0):s, e + 1:min(e + 301, n)]
    a_lo, a_hi = fv.iloc[around][INPUTS].min(), fv.iloc[around][INPUTS].max()
    med = fv.iloc[s:e + 1][INPUTS].median()
    outside = INPUTS and [c for c in INPUTS if not (a_lo[c] <= med[c] <= a_hi[c])]
    nn_act = fv.iloc[s:e + 1][[A[k] for k in range(15)]].notna().sum().sum()
    print(f"행 {s}~{e} ({e - s + 1}행, {fv.time_stamp[s]}~{fv.time_stamp[e]}): 1단 Actual 유효 칸 {nn_act}"
          f" / 입력 중앙값이 앞뒤 5분 범위 밖인 컬럼 {len(outside)}개 {outside}")

ev_df = pd.DataFrame({"t": fv.t, "part": fv.part, "val_eval": val_eval.astype(int), "L0": lev[REP].round(4),
                      "ev_rep0": prim.astype(int), "ev_ge2": (cnt_all >= 2).astype(int),
                      "ev_ge2_no1": (cnt_no1 >= 2).astype(int), "a4_normal": normal.astype(int)})
path = os.path.join(HERE, "events_r1.csv")
assert not os.path.exists(path), "events_r1.csv가 이미 있다. 덮어쓰지 않는다."
ev_df.to_csv(path, index=False)
print("\n저장:", path, ev_df.shape)
