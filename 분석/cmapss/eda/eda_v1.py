# =====================================================================
#  C-MAPSS 탐색 분석(EDA) — fit 엔진 567대
# =====================================================================
# 입력: ../prep/train_prep.csv, ../prep/split_engines.csv, ../prep/test_prep.csv(라벨 없음, 분포 비교만)
#       ../cmapss_test_rul.csv(test 정답)는 열지 않는다. val 엔진은 쓰지 않는다(README E1).
# 결정 근거: ../README.md "결정 기록 (EDA)" E1~E8 (eda.py 첫 실행 전 작성)
# 합성(시뮬레이션) 데이터다. 관계만 보고 인과는 말하지 않는다.
# 실행: python -X utf8 eda.py > eda_output.txt   -> 콘솔 출력 + figs/*.png
import os

import matplotlib

matplotlib.use("Agg")  # 창을 띄우지 않고 파일로만 그리는 모드 (pyplot 보다 먼저)
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager

HERE = os.path.dirname(os.path.abspath(__file__))
PREP = os.path.join(os.path.dirname(HERE), "prep")
OUT = os.path.join(HERE, "figs")
os.makedirs(OUT, exist_ok=True)

# 한글 글꼴 설정 (안 하면 한글이 □□ 로 깨져요) - 레포 실습 파일과 같은 방식
for font_name in ("Malgun Gothic", "AppleGothic", "NanumGothic"):
    if font_name in {f.name for f in font_manager.fontManager.ttflist}:
        plt.rcParams["font.family"] = font_name
        break
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.dpi"] = 110
plt.rcParams["savefig.dpi"] = 150
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False
pd.set_option("display.width", 220)
pd.set_option("display.max_columns", 40)
pd.set_option("display.max_rows", 300)

SUBSETS = ["FD001", "FD002", "FD003", "FD004"]
COLOR = {"FD001": "#1f77b4", "FD002": "#ff7f0e", "FD003": "#2ca02c", "FD004": "#d62728"}
KEY = ["subset", "op_cond"]
NEAR = 30      # E3: 고장 임박 대용 구분
EARLY = 30     # E6: 초기 구간 cycle <= 30
R_CUT = 0.9    # E8
SP_CUT = 0.5   # E5
MIN_N, MIN_POS = 30, 10  # 공통 정의 표본 부족
SENSOR_INFO = {"sensor_2": "T24 LPC출구온도", "sensor_3": "T30 HPC출구온도", "sensor_4": "T50 LPT출구온도",
               "sensor_6": "P15 바이패스압력", "sensor_7": "P30 HPC출구압력", "sensor_8": "Nf 팬회전수",
               "sensor_9": "Nc 코어회전수", "sensor_10": "epr 압력비", "sensor_11": "Ps30 HPC정압",
               "sensor_12": "phi 연료/Ps30", "sensor_13": "NRf 보정팬회전수", "sensor_14": "NRc 보정코어회전수",
               "sensor_15": "BPR 바이패스비", "sensor_16": "farB 연소기연공비", "sensor_17": "htBleed 블리드엔탈피",
               "sensor_20": "W31 HPT냉각블리드", "sensor_21": "W32 LPT냉각블리드"}  # 논문 Table 2 순서 가정


def title(s):
    print("\n" + "=" * 70 + "\n" + s + "\n" + "=" * 70)


def save(fig, name, seen):
    path = os.path.join(OUT, name)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    print(f"[그림] {path}\n  본 것: {seen}")


def flag(n, pos):
    return "해석 보류" if (n < MIN_N or pos < MIN_POS) else ""


tr = pd.read_csv(os.path.join(PREP, "train_prep.csv"))
te = pd.read_csv(os.path.join(PREP, "test_prep.csv"))
split = pd.read_csv(os.path.join(PREP, "split_engines.csv"))
SENSORS = [c for c in tr.columns if c.startswith("sensor_")]
tr = tr.merge(split, on=["subset", "unit"], validate="many_to_one")
fit = tr[tr.part == "fit"].copy()
assert fit.groupby("subset").unit.nunique().sum() == 567
print("fit 행:", len(fit), "/ fit 엔진:", fit.groupby(["subset", "unit"]).ngroups, "(val 엔진은 사용 안 함)")

# D10: 서브셋별 입력 센서(fit 엔진, 그 서브셋 묶음 전부에서 고유값 1개면 제외)
nu = fit.groupby(KEY)[SENSORS].nunique()
USE = {s: [c for c in SENSORS if not (nu.loc[s, c] == 1).all()] for s in SUBSETS}

# E2: fit 기준 (subset, op_cond)별 z점수
mu = fit.groupby(KEY)[SENSORS].mean()
sd = fit.groupby(KEY)[SENSORS].std(ddof=0)


def zscore(df):
    idx = pd.MultiIndex.from_frame(df[KEY])
    m = mu.reindex(idx).set_index(df.index)
    s = sd.reindex(idx).set_index(df.index)
    z = (df[SENSORS] - m) / s.replace(0, np.nan)
    return z.where(s > 0, 0.0)


Z = zscore(fit)
fit_z = pd.concat([fit[["subset", "unit", "cycle", "op_cond", "rul"]], Z], axis=1)
fit_z["near"] = fit_z.rul <= NEAR

# #####################################################################
title("1. 시작 표: 변수별 평균·범위·왜도 (원값, fit) + 고장 임박 비율")
# #####################################################################
for s in SUBSETS:
    d = fit[fit.subset == s]
    t = pd.DataFrame({"평균": d[USE[s]].mean(), "최소": d[USE[s]].min(), "최대": d[USE[s]].max(),
                      "왜도": d[USE[s]].skew()})
    print(f"\n[{s}] 행 {len(d)}, 엔진 {d.unit.nunique()}, RUL<={NEAR} 비율 {(d.rul <= NEAR).mean():.4f}"
          f" (정상 {int((d.rul > NEAR).sum())} : 임박 {int((d.rul <= NEAR).sum())})")
    print(t.round(4).to_string())
base_all = fit_z.near.mean()
print(f"\n전체 fit 기준선 RUL<={NEAR} 비율: {base_all:.4f}")
print("\n누수 점검: 불량 유형 컬럼 없음. rul은 라벨(입력 금지). cycle + rul = 엔진 수명(train에서만 앎) -> "
      "cycle은 예측 시점에 아는 값이라 누수는 아니나, 수명 정보와 얽혀 있음을 모델링에서 주의.")
print("unit 번호와 수명의 상관(ID가 정보를 갖는지):")
life = fit.groupby(["subset", "unit"]).cycle.max().rename("life").reset_index()
for s in SUBSETS:
    L = life[life.subset == s]
    print(f"  {s}: spearman(unit, 수명) = {L.unit.corr(L.life, method='spearman'):.3f} (엔진 {len(L)})")

# #####################################################################
title("2. 엔진 수명 분포 (fit)")
# #####################################################################
print(life.groupby("subset").life.describe()[["count", "min", "25%", "50%", "75%", "max"]])
fig, ax = plt.subplots(figsize=(9, 4.2))
bins = np.arange(120, 560, 20)
for s in SUBSETS:
    ax.hist(life.loc[life.subset == s, "life"], bins=bins, histtype="step", lw=2, color=COLOR[s],
            label=f"{s} (n={int((life.subset == s).sum())}, 중앙값 {life.loc[life.subset == s, 'life'].median():g})")
ax.set_xlabel("고장까지 운전 사이클 (cycle)")
ax.set_ylabel("엔진 수")
ax.set_title("엔진 수명 분포 — 학습용(fit) 엔진 567대")
ax.legend(frameon=False)
save(fig, "01_엔진수명분포.png", "수명 중앙값 FD001 199·FD002 199.5·FD003 221.5·FD004 230 cycle, 최대 525·543(FD003·004). 최소 128.")

# #####################################################################
title("3. 센서 추세: RUL 구간별 z점수 평균 (서브셋별) + RUL과의 Spearman")
# #####################################################################
sp = pd.DataFrame({s: [fit_z.loc[fit_z.subset == s, c].corr(fit_z.loc[fit_z.subset == s, "rul"], method="spearman")
                       if c in USE[s] else np.nan for c in SENSORS] for s in SUBSETS}, index=SENSORS)
print("Spearman(z점수, rul) — 음수면 고장에 가까울수록(rul 작을수록) 값이 커짐:")
print(sp.round(3).to_string())
strong = {s: sp.index[sp[s].abs() >= SP_CUT].tolist() for s in SUBSETS}
for s in SUBSETS:
    print(f"  {s} |rho|>={SP_CUT}: {strong[s]}")

rbin_edges = np.arange(0, 380, 10)
fit_z["rbin"] = pd.cut(fit_z.rul, rbin_edges, right=False)
SHOW = ["sensor_4", "sensor_11", "sensor_7", "sensor_12", "sensor_9", "sensor_14", "sensor_6", "sensor_10"]
fig, axes = plt.subplots(2, 4, figsize=(16, 7), sharex=True)
for ax, c in zip(axes.ravel(), SHOW):
    for s in SUBSETS:
        if c not in USE[s]:
            continue
        g = fit_z[fit_z.subset == s].groupby("rbin", observed=True)[c].agg(["mean", "size"])
        g = g[g["size"] >= MIN_N]
        x = [iv.left + 5 for iv in g.index]
        ax.plot(x, g["mean"], color=COLOR[s], lw=1.8, label=s)
    ax.axvline(NEAR, color="grey", ls=":", lw=1)
    ax.set_title(f"{c} ({SENSOR_INFO[c]})", fontsize=10)
    ax.invert_xaxis()
    ax.set_xlim(370, 0)
for ax in axes[1]:
    ax.set_xlabel("남은 수명 RUL (cycle) → 고장")
for ax in axes[:, 0]:
    ax.set_ylabel("z점수 (fit, 서브셋·조건별)")
axes[0, 0].legend(frameon=False, fontsize=9)
fig.suptitle("고장이 다가올수록 센서가 어떻게 움직이나 — RUL 10 cycle 구간 평균 (구간 행 30 미만은 안 그림)", fontsize=12)
fig.tight_layout()
save(fig, "02_센서추세_RUL.png",
     "s4·s11·s9·s14는 네 서브셋 모두 고장 쪽으로 오르고 RUL 약 100 안쪽에서 가팔라진다. s7·s12는 FD001·002에선 내려가고 FD003·004에선 평균상 오른다(방향 반대). s10은 FD003·004에서만 RUL 약 80부터 오른다.")

# #####################################################################
title("4. RUL 상한 후보 (E5 규칙: 열화 시작 RUL)")
# #####################################################################
cap_rows = []
fit_z["rb5"] = (fit_z.rul // 5) * 5
for s in SUBSETS:
    d = fit_z[fit_z.subset == s]
    ref = d[d.rul > 200]
    if len(ref) < MIN_N:
        print(f"  {s}: RUL>200 행 {len(ref)} -> 해석 보류")
        continue
    for c in strong[s]:
        m0, s0 = ref[c].mean(), ref[c].std()
        g = d.groupby("rb5")[c].agg(["mean", "size"])
        g = g[(g["size"] >= MIN_N) & (g.index <= 200)].sort_index(ascending=False)
        out = g.index[(g["mean"] - m0).abs() > 0.5 * s0]
        cap_rows.append({"subset": s, "sensor": c, "RUL>200 행": len(ref),
                         "열화시작RUL": float(out.max()) if len(out) else np.nan})
cap = pd.DataFrame(cap_rows)
print(cap.to_string(index=False))
cap_sum = cap.groupby("subset")["열화시작RUL"].agg(["median", "min", "max", "count"])
print("\n서브셋별 열화 시작 RUL (센서 중앙값):")
print(cap_sum.to_string())
# 엔진 단위 확인: RUL 125 / 130 상한일 때 상한에 걸리는 행 비율
for c_ in (125, 130):
    print(f"  상한 {c_}: fit 행 중 rul > {c_} 비율 {(fit_z.rul > c_).mean():.3f}")
fig, ax = plt.subplots(figsize=(9, 4.2))
for i, s in enumerate(SUBSETS):
    v = cap.loc[cap.subset == s, "열화시작RUL"].dropna()
    ax.scatter(v, np.full(len(v), i) + np.random.default_rng(42).uniform(-0.12, 0.12, len(v)),
               color=COLOR[s], s=40, alpha=0.8)
    if len(v):
        ax.scatter([v.median()], [i], marker="|", s=600, color="black")
ax.axvline(125, color="grey", ls="--", lw=1)
ax.axvline(130, color="grey", ls=":", lw=1)
ax.text(125, -0.45, "125 ", ha="right", fontsize=9, color="grey")
ax.text(130, -0.45, " 130", ha="left", fontsize=9, color="grey")
ax.set_ylim(-0.6, 3.4)
ax.set_yticks(range(4), SUBSETS)
ax.set_xlabel("센서가 '건강할 때(RUL>200)' 범위를 처음 벗어나는 RUL")
ax.set_title("열화가 보이기 시작하는 시점 — 점 = 센서 1개(|ρ|≥0.5), 검은 막대 = 중앙값")
save(fig, "03_RUL상한_열화시작.png", "열화 시작 RUL 중앙값 FD001 115, FD002 112.5, FD003 160, FD004 145. FD003·004는 125·130보다 일찍 움직인다.")

# #####################################################################
title("5. 상관 히트맵 (fit z점수, 서브셋별) — |r| >= 0.9 쌍")
# #####################################################################
fig, axes = plt.subplots(1, 4, figsize=(20, 5.2))
for ax, s in zip(axes, SUBSETS):
    d = fit_z.loc[fit_z.subset == s, USE[s]]
    r = d.corr()
    pairs = [(a, b, round(r.loc[a, b], 3)) for i, a in enumerate(USE[s]) for b in USE[s][i + 1:]
             if abs(r.loc[a, b]) >= R_CUT]
    print(f"  {s}: |r|>={R_CUT} 쌍 {pairs if pairs else '없음'}")
    im = ax.imshow(r, cmap="RdBu_r", vmin=-1, vmax=1)
    lab = [c.replace("sensor_", "s") for c in USE[s]]
    ax.set_xticks(range(len(lab)), lab, rotation=90, fontsize=8)
    ax.set_yticks(range(len(lab)), lab, fontsize=8)
    ax.set_title(s)
fig.colorbar(im, ax=axes, shrink=0.8, label="상관계수 r")
fig.suptitle("센서끼리 같은 정보를 담는가 — 서브셋별 상관(z점수)", fontsize=12)
save(fig, "04_상관히트맵.png", "|r|>=0.9 쌍: s9-s14 네 서브셋 모두, s8-s13 FD002~004, s7-s12 FD003·004.")

# #####################################################################
title("6. 구간별 고장 임박(RUL<=30) 비율 — 10분위(주) vs 등간격 10칸(확인)")
# #####################################################################
rows = []
for s in SUBSETS:
    d = fit_z[fit_z.subset == s]
    b = d.near.mean()
    for c in USE[s]:
        if d[c].nunique() < 10:
            continue
        for kind, cut in [("분위", pd.qcut(d[c], 10, duplicates="drop")), ("등간격", pd.cut(d[c], 10))]:
            g = d.groupby(cut, observed=True).near.agg(["size", "sum", "mean"])
            ok = g[(g["size"] >= MIN_N) & (g["sum"] >= MIN_POS)]  # 등간격 양 끝은 표본 부족이 많아 통과 구간만
            top, bot = g.iloc[-1], g.iloc[0]
            rows.append({"subset": s, "sensor": c, "구간": kind, "기준선": round(b, 3),
                         "위끝 비율": top["mean"], "위끝 n": int(top["size"]), "위끝 임박": int(top["sum"]),
                         "아래끝 비율": bot["mean"], "아래끝 n": int(bot["size"]), "아래끝 임박": int(bot["sum"]),
                         "표본통과 구간 중 최대 배": ok["mean"].max() / b if len(ok) else np.nan,
                         "그 구간 위치(0=아래 끝)": g.index.get_loc(ok["mean"].idxmax()) / (len(g) - 1) if len(ok) else np.nan})
bt = pd.DataFrame(rows)
print("센서 z점수 양 끝 구간과, 표본 기준(행>=30·임박>=10)을 넘는 구간 중 RUL<=30 비율이 가장 높은 구간:")
print(bt.round(3).to_string(index=False))
piv = bt.pivot_table(index=["subset", "sensor"], columns="구간",
                     values=["표본통과 구간 중 최대 배", "그 구간 위치(0=아래 끝)"])
pos = piv["그 구간 위치(0=아래 끝)"]
mx = piv["표본통과 구간 중 최대 배"]
piv["유지"] = ((pos["분위"] - 0.5) * (pos["등간격"] - 0.5) > 0) & (mx.min(axis=1) > 2)
print("\n구간 기준을 바꿔도 '같은 쪽 끝에서 2배 넘게 몰림'이 유지되는지:")
print(piv.round(2).to_string())
print("유지 안 된 것:", piv.index[~piv["유지"]].tolist())

TOP = "sensor_11"
fig, axes = plt.subplots(1, 4, figsize=(17, 4), sharey=True)
for ax, s in zip(axes, SUBSETS):
    d = fit_z[fit_z.subset == s]
    g = d.groupby(pd.qcut(d[TOP], 10, duplicates="drop"), observed=True).near.agg(["size", "sum", "mean"])
    x = np.arange(len(g))
    ax.bar(x, g["mean"], color=COLOR[s], alpha=0.85)
    ax.axhline(d.near.mean(), color="black", ls="--", lw=1)
    for xi, (n, p, m) in enumerate(zip(g["size"], g["sum"], g["mean"])):
        ax.text(xi, m + 0.01, f"{n}", ha="center", fontsize=7, rotation=90)
    ax.set_xticks(x, [f"{i + 1}" for i in x])
    ax.set_xlabel(f"{TOP} z점수 10분위 (1=낮음)")
    ax.set_title(f"{s} (점선=기준선 {d.near.mean():.3f})")
axes[0].set_ylabel(f"RUL≤{NEAR} 비율")
fig.suptitle(f"{TOP}({SENSOR_INFO[TOP]})가 높을수록 고장 임박 행 비율 — 막대 위 숫자 = 구간 행 수", fontsize=12)
fig.tight_layout()
save(fig, "05_구간별_고장임박비율_s11.png", "s11 상위 10% 구간의 RUL<=30 비율 0.91/0.88/0.88/0.83(FD001~004), 기준선 0.13~0.15의 약 6~7배. 구간 행 수 1,587~4,848.")

# #####################################################################
title("7. 조건 겹침: 두 센서가 동시에 높을 때만 터지는가 (s11 x s4, 서브셋별 3분위)")
# #####################################################################
for s in SUBSETS:
    d = fit_z[fit_z.subset == s]
    a = pd.qcut(d.sensor_11, 3, labels=["하", "중", "상"])
    b = pd.qcut(d.sensor_4, 3, labels=["하", "중", "상"])
    g = d.groupby([a, b], observed=True).near.agg(["size", "sum", "mean"])
    g["배"] = g["mean"] / d.near.mean()
    g["표본"] = [flag(n, p) for n, p in zip(g["size"], g["sum"])]
    print(f"\n[{s}] 행=s11 3분위, 열=s4 3분위, 기준선 {d.near.mean():.3f}")
    print(g.round(3).to_string())

# #####################################################################
title("8. 그룹별 차이: 운전 조건별 고장 임박 비율·s11 추세 (FD002·FD004)")
# #####################################################################
for s in ["FD002", "FD004"]:
    d = fit_z[fit_z.subset == s]
    g = d.groupby("op_cond").agg(행=("near", "size"), 임박비율=("near", "mean"),
                                 s11_rho=("sensor_11", lambda x: x.corr(d.loc[x.index, "rul"], method="spearman")))
    print(f"[{s}]")
    print(g.round(3).to_string())

# #####################################################################
title("9. 이상값 재계산 (E6: 초기 구간 cycle<=30 기준 IQR, 김따짐 비판 4)")
# #####################################################################
early = fit_z[fit_z.cycle <= EARLY]
q1 = early.groupby(KEY)[SENSORS].quantile(0.25)
q3 = early.groupby(KEY)[SENSORS].quantile(0.75)
lo, hi = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
later = fit_z[fit_z.cycle > EARLY].copy()
idx = pd.MultiIndex.from_frame(later[KEY])
L = lo.reindex(idx).set_index(later.index)
H = hi.reindex(idx).set_index(later.index)
use_mask = pd.DataFrame({c: later.subset.map(lambda s, c=c: c in USE[s]) for c in SENSORS})
out = ((later[SENSORS] < L) | (later[SENSORS] > H)) & use_mask
later["n_out"] = out.sum(axis=1)
later["any_out"] = later.n_out > 0
later["rband"] = pd.cut(later.rul, [-1, 30, 60, 100, 150, 200, 600],
                        labels=["0-30", "31-60", "61-100", "101-150", "151-200", "201+"])
g = later.groupby(["subset", "rband"], observed=True).agg(행=("any_out", "size"), 범위밖비율=("any_out", "mean"),
                                                          평균범위밖센서수=("n_out", "mean"))
print("초기 범위 밖(한 센서라도) 비율, RUL 구간별:")
print(g.round(3).to_string())
eng_first = later[later.n_out >= 3].groupby(["subset", "unit"]).rul.max()
print("\n엔진별 '초기 범위 밖 센서 3개 이상'이 처음 나온 RUL (엔진 수, 분포):")
print(eng_first.groupby("subset").describe()[["count", "min", "25%", "50%", "75%", "max"]].round(0))
print("fit 엔진 수:", fit.groupby("subset").unit.nunique().to_dict())
early_any = later[later.rul > 150].groupby(["subset", "unit"]).any_out.any()
print("RUL>150(건강 구간)에서도 한 센서라도 범위 밖이 나온 엔진 비율:", early_any.groupby("subset").mean().round(3).to_dict())
fig, ax = plt.subplots(figsize=(9, 4.2))
for s in SUBSETS:
    gg = g.loc[s]
    ax.plot(range(len(gg)), gg["평균범위밖센서수"], marker="o", color=COLOR[s], label=s)
ax.set_xticks(range(len(gg)), gg.index)
ax.invert_xaxis()
ax.set_xlabel("남은 수명 RUL 구간 (cycle) → 고장")
ax.set_ylabel("초기 범위 밖 센서 수 (행 평균)")
ax.set_title("건강할 때(첫 30 cycle) 범위를 벗어난 센서 수 — 고장에 가까울수록")
ax.legend(frameon=False)
save(fig, "06_초기기준_이상값.png", "초기 범위 밖 센서 수는 RUL 101 이상에서 행당 0.1~0.8개, RUL 0-30에서 6.5~9.0개. FD003·004는 RUL 201+에서도 0.66~0.82개로 FD001·002(0.12)보다 높다.")

# #####################################################################
title("10. test 분포 비교 (라벨 없음): 마지막 관측 cycle의 z점수 vs fit")
# #####################################################################
Zte = zscore(te)
te_z = pd.concat([te[["subset", "unit", "cycle"]], Zte], axis=1)
last = te_z.loc[te_z.groupby(["subset", "unit"]).cycle.idxmax()]
for s in SUBSETS:
    print(f"  {s}: test 마지막 cycle s11 z 중앙값 {last.loc[last.subset == s, 'sensor_11'].median():.2f} | "
          f"fit 전체 행 s11 z 중앙값 {fit_z.loc[fit_z.subset == s, 'sensor_11'].median():.2f} | "
          f"fit RUL<=30 행 중앙값 {fit_z.loc[(fit_z.subset == s) & fit_z.near, 'sensor_11'].median():.2f}")
fig, axes = plt.subplots(1, 4, figsize=(17, 3.8), sharey=True)
for ax, s in zip(axes, SUBSETS):
    ax.hist(fit_z.loc[fit_z.subset == s, "sensor_11"], bins=60, density=True, alpha=0.4, color="grey", label="fit 전체 행")
    ax.hist(last.loc[last.subset == s, "sensor_11"], bins=30, density=True, histtype="step", lw=2, color=COLOR[s],
            label="test 엔진 마지막 cycle")
    ax.set_title(s)
    ax.set_xlabel("sensor_11 z점수")
axes[0].legend(frameon=False, fontsize=8)
fig.suptitle("test 엔진이 잘린 시점의 상태 — 학습 데이터 분포와 비교 (정답 사용 안 함)", fontsize=12)
fig.tight_layout()
save(fig, "07_test_마지막cycle_분포.png", "test 마지막 cycle의 s11 z 중앙값 0.15~0.18: fit 전체(-0.09~-0.16)보다 조금 높고 fit RUL<=30(1.58~1.78)보다 훨씬 낮다.")

# #####################################################################
title("11. 고장 모드 단서: 수명 끝(마지막 10 cycle) z점수 분포, FD001 vs FD003")
# #####################################################################
endv = fit_z[fit_z.rul < 10].groupby(["subset", "unit"])[SENSORS].mean().reset_index()
for c in ["sensor_6", "sensor_10", "sensor_15", "sensor_20", "sensor_21", "sensor_11"]:
    msg = []
    for s in SUBSETS:
        v = endv.loc[endv.subset == s, c]
        msg.append(f"{s} 중앙 {v.median():+.2f} 음수비율 {(v < 0).mean():.2f}")
    print(f"  {c}: " + " | ".join(msg))
fig, axes = plt.subplots(1, 3, figsize=(15, 3.8))
for ax, c in zip(axes, ["sensor_15", "sensor_20", "sensor_6"]):
    for s in SUBSETS:
        ax.hist(endv.loc[endv.subset == s, c], bins=25, histtype="step", lw=2, color=COLOR[s], label=s)
    ax.set_title(f"{c} ({SENSOR_INFO[c]})")
    ax.set_xlabel("마지막 10 cycle 평균 z점수 (엔진 1대 = 1개)")
axes[0].legend(frameon=False)
fig.suptitle("고장 직전 값이 엔진마다 두 갈래로 갈리나 — FD003·004(고장 모드 2개) 확인용", fontsize=12)
fig.tight_layout()
save(fig, "08_고장직전_분포_모드단서.png", "FD003·FD004에서 s15·s20의 고장 직전 값이 두 무리(약 -3과 +2)로 갈린다. FD001·002는 한 무리.")
print("\n끝.")
