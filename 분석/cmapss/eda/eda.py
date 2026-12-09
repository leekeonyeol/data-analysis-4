# =====================================================================
#  C-MAPSS 탐색 분석(EDA) v2 — fit 엔진 567대
# =====================================================================
# 입력: ../prep/train_prep.csv, ../prep/split_engines.csv, ../prep/test_prep.csv(라벨 없음, 분포 비교만)
#       ../cmapss_test_rul.csv(test 정답)는 열지 않는다. val 엔진은 여기서 쓰지 않는다(val은 val_check.py 1회).
# 결정 근거: ../README.md "결정 기록 (EDA)" E1~E8, "EDA 2차" G1~G5·V1~V6
# v1(김따짐 EDA 비판·김고와 그래프 확인 전)은 eda_v1.py / eda_output_v1.txt / figs_v1/ 에 기록용 보존.
# 합성(시뮬레이션) 데이터다. 관계만 보고 인과는 말하지 않는다.
# 실행: python -W ignore -X utf8 eda.py > eda_output.txt   -> 콘솔 출력 + figs/*.png
import os

import matplotlib

matplotlib.use("Agg")  # 창을 띄우지 않고 파일로만 그리는 모드 (pyplot 보다 먼저)
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager
from matplotlib.patches import Rectangle

import eda_common as ec

HERE = os.path.dirname(os.path.abspath(__file__))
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

SUBSETS, KEY, NEAR, EARLY = ec.SUBSETS, ec.KEY, ec.NEAR, ec.EARLY
# 김고와 지시: Okabe-Ito 색 + 선 모양 (색약 구분)
COLOR = {"FD001": "#0072B2", "FD002": "#E69F00", "FD003": "#009E73", "FD004": "#D55E00"}
LS = {"FD001": "-", "FD002": "--", "FD003": ":", "FD004": "-."}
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


tr, SENSORS = ec.load()
fit = tr[tr.part == "fit"].copy()
assert fit.groupby("subset").unit.nunique().sum() == 567
print("fit 행:", len(fit), "/ fit 엔진:", fit.groupby(["subset", "unit"]).ngroups, "(val 엔진은 사용 안 함)")
st = ec.fit_stats(fit, SENSORS)
USE = st["use"]
fit_z = ec.with_z(fit, st)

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
print(f"\n전체 fit 기준선 RUL<={NEAR} 비율: {fit_z.near.mean():.4f}")
print(f"주의: RUL<={NEAR} 행은 엔진마다 정확히 {NEAR + 1}행 -> 기준선 = {NEAR + 1}/평균수명. "
      "구간 비율의 '기준선 대비 배수'는 최대 1/기준선이 상한이라 서브셋끼리 비교하지 않는다.")
print("엔진별 RUL<=30 행 수:", fit_z[fit_z.near].groupby(["subset", "unit"]).size().unique().tolist())
print("\n누수 점검: 불량 유형 컬럼 없음. rul은 라벨(입력 금지). cycle + rul = 엔진 수명(train에서만 앎) -> "
      "cycle은 예측 시점에 아는 값이라 누수는 아니나, 수명 정보와 얽혀 있음을 모델링에서 주의.")
life = fit.groupby(["subset", "unit"]).cycle.max().rename("life").reset_index()
for s in SUBSETS:
    L = life[life.subset == s]
    print(f"  {s}: spearman(unit, 수명) = {L.unit.corr(L.life, method='spearman'):.3f} (엔진 {len(L)})")

# #####################################################################
title("2. 엔진 수명 분포 (fit)")
# #####################################################################
print(life.groupby("subset").life.describe()[["count", "min", "25%", "50%", "75%", "max"]])
fig, ax = plt.subplots(figsize=(9, 4.4))
bins = np.arange(120, 560, 20)
for s in SUBSETS:
    v = life.loc[life.subset == s, "life"]
    ax.hist(v, bins=bins, histtype="step", lw=2, color=COLOR[s], ls=LS[s], density=True,
            label=f"{s} (엔진 {len(v)}대, 중앙값 {v.median():g})")
ax.set_xlabel("고장까지 운전 사이클 (cycle)")
ax.set_ylabel("엔진 비율 (밀도)")
ax.set_title("엔진 수명 분포 — 학습용(fit) 엔진 567대 (서브셋별 엔진 수가 달라 비율로 그림)")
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
print("주의: FD003·FD004의 s7·12·15·20·21은 엔진마다 두 갈래로 갈려(11절) 평균·Spearman이 섞인 값이다.")

rbin_edges = np.arange(0, 380, 10)
fit_z["rbin"] = pd.cut(fit_z.rul, rbin_edges, right=False)
SHOW = ["sensor_4", "sensor_11", "sensor_7", "sensor_12", "sensor_9", "sensor_14", "sensor_6", "sensor_10"]
fig, axes = plt.subplots(2, 4, figsize=(16, 7.4), sharex=True, sharey=True)
for ax, c in zip(axes.ravel(), SHOW):
    for s in SUBSETS:
        if c not in USE[s]:
            continue
        g = fit_z[fit_z.subset == s].groupby("rbin", observed=True)[c].agg(["mean", "size"])
        g = g[g["size"] >= MIN_N]
        ax.plot([iv.left + 5 for iv in g.index], g["mean"], color=COLOR[s], ls=LS[s], lw=1.8, label=s)
    ax.axvline(NEAR, color="grey", ls=":", lw=1)
    ax.axvline(100, color="#BBBBBB", ls="-", lw=0.8)
    note = "\n(FD003·004: 두 갈래가 섞인 평균)" if c in ("sensor_7", "sensor_12") else ""
    ax.set_title(f"{c} ({SENSOR_INFO[c]}){note}", fontsize=10)
    ax.set_xlim(370, 0)
    ax.set_ylim(-2.2, 2.3)
for ax in axes[1]:
    ax.set_xlabel("남은 수명 RUL (cycle) → 고장")
for ax in axes[:, 0]:
    ax.set_ylabel("z점수 (fit, 서브셋·조건별)")
h, l_ = axes[0, 0].get_legend_handles_labels()
h += [plt.Line2D([], [], color="grey", ls=":"), plt.Line2D([], [], color="#BBBBBB")]
l_ += ["점선 = RUL 30 (고장 임박 기준)", "연한 선 = RUL 100"]
fig.legend(h, l_, loc="lower center", ncol=6, frameon=False, bbox_to_anchor=(0.5, -0.02))
fig.suptitle("고장이 다가올수록 센서가 어떻게 움직이나 — RUL 10 cycle 구간 평균 (구간 행 30 미만은 안 그림)", fontsize=12)
fig.tight_layout(rect=(0, 0.04, 1, 1))
save(fig, "02_센서추세_RUL.png",
     "s4·s11·s9·s14는 네 서브셋 모두 고장 쪽으로 오르고 RUL 100 안쪽에서 가팔라진다. FD003·004의 s4·s11은 RUL 350~200에서도 천천히 오른다. "
     "s7·s12는 FD001·002에선 내려가고, FD003·004의 평균 상승은 두 갈래가 섞인 값이다(11절). s10은 FD003·004에서만 RUL 약 80부터 오른다.")

# #####################################################################
title("4. 열화 시작 RUL — (가) v1 규칙(E5) 민감도 (나) 엔진 단위 재측정(V4)")
# #####################################################################
print("(가) v1 규칙: RUL>기준 구간 평균 ± 폭*std 를 위에서 내려오며 처음 벗어나는 5칸 RUL, 센서 중앙값. 기록용.")
fit_z["rb5"] = (fit_z.rul // 5) * 5
sens_rows = []
for ref_cut in (200, 250):
    for width in (0.5, 1.0):
        for s in SUBSETS:
            d = fit_z[fit_z.subset == s]
            ref = d[d.rul > ref_cut]
            vals = []
            for c in strong[s]:
                m0, s0 = ref[c].mean(), ref[c].std()
                g = d.groupby("rb5")[c].agg(["mean", "size"])
                g = g[(g["size"] >= MIN_N) & (g.index <= ref_cut)]
                out = g.index[(g["mean"] - m0).abs() > width * s0]
                vals.append(float(out.max()) if len(out) else np.nan)
            sens_rows.append({"기준": f">{ref_cut}", "폭": width, "subset": s,
                              "기준 구간 엔진 수": ref.unit.nunique(), "기준 구간 행": len(ref),
                              "센서 중앙값": np.nanmedian(vals) if len(vals) else np.nan,
                              "기준 상한 근처(=기준값-25 이상) 센서 수": int(np.sum(np.array(vals) >= ref_cut - 25))})
sens = pd.DataFrame(sens_rows)
print(sens.pivot_table(index="subset", columns=["기준", "폭"], values="센서 중앙값").to_string())
print(sens[["기준", "폭", "subset", "기준 구간 엔진 수", "기준 구간 행"]].drop_duplicates(["기준", "subset"]).to_string(index=False))
print("-> 기준 구간(RUL>200·>250)에 들어가는 엔진 수가 서브셋마다 다르다(긴 엔진만 들어감). 구성 편향 가능.")

print("\n(나) V4 엔진 단위: HI = s2·s3·s4·s11·s17 z 평균, 이동평균, 자기 초기(cycle<=30) 평균 + k*std 를 끝까지 넘는 첫 cycle")
on_rows = []
onsets = {}
for k in (0.5, 1.0, 2.0):
    for win in (5, 10):
        o = ec.onset_rul(fit_z, k=k, win=win)
        onsets[(k, win)] = o
        for s in SUBSETS:
            v = o.loc[o.subset == s, "onset_rul"]
            on_rows.append({"k": k, "창": win, "subset": s, "엔진": len(v), "못찾음": int(v.isna().sum()),
                            "중앙값": v.median(), "25%": v.quantile(0.25), "75%": v.quantile(0.75)})
on = pd.DataFrame(on_rows)
print(on.round(1).to_string(index=False))
main = onsets[(1.0, 10)]
print("주 설정(k=1, 창 10) 서브셋별 중앙값:", main.groupby("subset").onset_rul.median().to_dict())
print("주 설정 차이 (FD003·004 중앙값 평균) - (FD001·002 중앙값 평균):",
      round(main.groupby("subset").onset_rul.median()[["FD003", "FD004"]].mean()
            - main.groupby("subset").onset_rul.median()[["FD001", "FD002"]].mean(), 1))
print("수명과 열화 시작 RUL의 Spearman(주 설정):",
      {s: round(main[main.subset == s].life.corr(main[main.subset == s].onset_rul, method="spearman"), 3) for s in SUBSETS})
for c_ in (125, 130):
    print(f"  상한 {c_}: fit 행 중 rul > {c_} 비율 {(fit_z.rul > c_).mean():.3f}")
print("G2: 상한은 125 서브셋 공통으로 결정(김팀장, H5 본 뒤). 위 값은 기록용.")

fig, ax = plt.subplots(figsize=(9, 4.6))
data = [main.loc[main.subset == s, "onset_rul"].dropna() for s in SUBSETS]
bp = ax.boxplot(data, vert=False, tick_labels=SUBSETS, widths=0.5, patch_artist=True, showfliers=True,
                medianprops=dict(color="#000000", linewidth=1.5))
for patch, s in zip(bp["boxes"], SUBSETS):
    patch.set_facecolor(COLOR[s])
    patch.set_alpha(0.45)
v1_med = {"FD001": 115, "FD002": 112.5, "FD003": 160, "FD004": 145}
for i, s in enumerate(SUBSETS):
    ax.scatter([v1_med[s]], [i + 1], marker="x", color="black", s=60, zorder=3,
               label="v1 규칙 값(기준 구간 구성 영향 가능)" if i == 0 else None)
ax.axvline(125, color="#555555", ls="--", lw=1.2)
ax.text(125, 4.55, " 상한 125 (결정)", fontsize=10, color="#555555", va="bottom")
ax.set_xlabel("자기 초기(첫 30 cycle) 수준을 넘어 끝까지 머무는 시점의 RUL (cycle) — 엔진 1대 = 1개")
ax.set_title("엔진마다 잰 '초기 수준 이탈' 시점 — 규칙(k=1, 이동평균 10)으로 정의한 값")  # 김술술 다듬기 대상
ax.legend(frameon=False, loc="lower right")
ax.set_ylim(0.4, 4.9)
save(fig, "03_RUL상한_열화시작.png", "엔진 단위 이탈 시점 분포와 v1 규칙 값(×), 결정된 상한 125를 나란히 본다. 값은 4절 (나).")

# #####################################################################
title("5. 상관 히트맵 (fit z점수, 서브셋별) — |r| >= 0.9 쌍")
# #####################################################################
ALL = [c for c in SENSORS]  # 17개 같은 순서
fig, axes = plt.subplots(1, 4, figsize=(21, 5.8), constrained_layout=True)
for ax, s in zip(axes, SUBSETS):
    d = fit_z.loc[fit_z.subset == s, USE[s]]
    r = d.corr().reindex(index=ALL, columns=ALL)
    pairs = [(a, b, round(r.loc[a, b], 3)) for i, a in enumerate(USE[s]) for b in USE[s][i + 1:]
             if abs(r.loc[a, b]) >= R_CUT]
    print(f"  {s}: |r|>={R_CUT} 쌍 {pairs if pairs else '없음'}")
    ax.imshow(np.where(r.isna(), np.nan, r), cmap="RdBu_r", vmin=-1, vmax=1)
    ax.imshow(np.where(r.isna(), 1.0, np.nan), cmap="Greys", vmin=0, vmax=5)  # 빠진 센서 회색
    for a, b, v in pairs:
        for (x, y) in ((ALL.index(b), ALL.index(a)), (ALL.index(a), ALL.index(b))):
            ax.add_patch(Rectangle((x - 0.5, y - 0.5), 1, 1, fill=False, ec="black", lw=1.5))
        ax.text(ALL.index(b), ALL.index(a), f"{v:.3f}", ha="center", va="center", fontsize=8, color="white")
    lab = [c.replace("sensor_", "s") for c in ALL]
    ax.set_xticks(range(len(lab)), lab, rotation=90, fontsize=9)
    ax.set_yticks(range(len(lab)), lab, fontsize=9)
    ax.set_title(s)
sm_ = plt.cm.ScalarMappable(cmap="RdBu_r", norm=plt.Normalize(-1, 1))
fig.colorbar(sm_, ax=axes, shrink=0.8, label="상관계수 r")
fig.suptitle("센서끼리 같은 정보를 담는가 — 서브셋별 상관(z점수). 회색 = 그 서브셋에서 값이 일정해 제외, 검정 테두리 = |r|≥0.9", fontsize=12)
save(fig, "04_상관히트맵.png", "|r|>=0.9 쌍: s9-s14 네 서브셋 모두, s8-s13 FD002~004, s7-s12 FD003·004.")

# #####################################################################
title("6. 구간별 고장 임박 비율 + 행 AUC (서브셋 안에서만 해석)")
# #####################################################################
rows = []
for s in SUBSETS:
    d = fit_z[fit_z.subset == s]
    b = d.near.mean()
    for c in USE[s]:
        if d[c].nunique() < 10:
            continue
        g = d.groupby(pd.qcut(d[c], 10, duplicates="drop"), observed=True).near.agg(["size", "sum", "mean"])
        top, bot = g.iloc[-1], g.iloc[0]
        both = (top["mean"] >= 2 * b) and (bot["mean"] >= 2 * b)
        rows.append({"subset": s, "sensor": c, "기준선": round(b, 3), "배수 상한(1/기준선)": round(1 / b, 2),
                     "위끝10% 비율": top["mean"], "위끝 n": int(top["size"]),
                     "아래끝10% 비율": bot["mean"], "아래끝 n": int(bot["size"]),
                     "분류": "양방향(양 끝 모두 2배+)" if both else ("위쪽" if top["mean"] >= 2 * b else
                                                           ("아래쪽" if bot["mean"] >= 2 * b else "약함")),
                     "행 AUC(z 클수록 임박)": ec.roc_auc_score(d.near, d[c])})
bt = pd.DataFrame(rows)
print("10분위 양 끝의 RUL<=30 비율·분류·행 AUC. 배수는 1/기준선이 상한이라 서브셋끼리 비교하지 않는다:")
print(bt.round(3).to_string(index=False))
print("\n양방향으로 분류된 센서:", bt.loc[bt["분류"].str.startswith("양방향"), ["subset", "sensor"]].values.tolist())
print("\nV1 센서(s2·s3·s4·s11·s17) 행 AUC (fit):")
print(ec.auc_table(fit_z).round(3).to_string())

TOP = "sensor_11"  # 전처리 로그를 보고 고른 센서(해석 보류 조건) -> val_check V1에서 다시 잼
fig, axes = plt.subplots(1, 4, figsize=(17, 4.2), sharey=True)
for ax, s in zip(axes, SUBSETS):
    d = fit_z[fit_z.subset == s]
    g = d.groupby(pd.qcut(d[TOP], 10, duplicates="drop"), observed=True).near.agg(["size", "sum", "mean"])
    x = np.arange(len(g))
    ax.bar(x, g["mean"], color=COLOR[s], alpha=0.85)
    ax.axhline(d.near.mean(), color="black", ls="--", lw=1)
    ax.set_xticks(x, [f"{i + 1}" for i in x], fontsize=10)
    ax.set_xlabel(f"{TOP} z점수 10분위 (1=낮음, 10=높음)", fontsize=10)
    ax.set_title(f"{s}\n점선=기준선 {d.near.mean():.3f} · 구간 행 {int(g['size'].min()):,}~{int(g['size'].max()):,}", fontsize=10)
axes[0].set_ylabel(f"RUL≤{NEAR} 행 비율", fontsize=10)
fig.suptitle(f"{TOP}({SENSOR_INFO[TOP]}) 구간별 고장 임박 행 비율 — 서브셋 안에서만 비교", fontsize=12)
fig.tight_layout()
save(fig, "05_구간별_고장임박비율_s11.png", "s11 위 10% 구간의 RUL<=30 비율 0.91/0.88/0.88/0.83(FD001~004). 서브셋 간 비교는 하지 않는다(기준선이 달라 배수 상한이 다름).")

# #####################################################################
title("7. 조건 겹침: s11 x s4 3분위 (fit 경계)")
# #####################################################################
edges = ec.tertile_edges(fit_z)
for s in SUBSETS:
    d = fit_z[fit_z.subset == s]
    a = pd.cut(d.sensor_11, [-np.inf, *edges[s]["sensor_11"], np.inf], labels=["하", "중", "상"])
    b = pd.cut(d.sensor_4, [-np.inf, *edges[s]["sensor_4"], np.inf], labels=["하", "중", "상"])
    g = d.groupby([a, b], observed=True).near.agg(["size", "sum", "mean"])
    g["배"] = g["mean"] / d.near.mean()
    g["표본"] = [flag(n, p) for n, p in zip(g["size"], g["sum"])]
    print(f"\n[{s}] 행=s11 3분위, 열=s4 3분위, 기준선 {d.near.mean():.3f}")
    print(g.round(3).to_string())
print("\nV2 요약(fit):")
print(ec.top_top(fit_z, edges).round(3).to_string())

# #####################################################################
title("8. 조건별 정규화 전후 (V5, FD002·FD004 s11)")
# #####################################################################
print(ec.pooled_rho(fit, fit_z).round(3).to_string())
print("조건 안 Spearman은 z 변환 전후가 같다(단조 변환) -> v1의 조건별 ρ·임박 비율 표는 정규화 근거가 아니어서 삭제.")

# #####################################################################
title("9. 이상값 재계산 (E6 초기 구간 기준) + 첫 경보(V6) + 엔진 단위 H10 + (ii) 정상 행 0개 엔진")
# #####################################################################
lo, hi = ec.early_iqr(fit_z, SENSORS)
later = fit_z[fit_z.cycle > EARLY].copy()
out = ec.out_count(later, lo, hi, USE)
later["n_out"] = out.sum(axis=1)
later["any_out"] = later.n_out > 0
later["rband"] = pd.cut(later.rul, [-1, 30, 60, 100, 150, 200, 600],
                        labels=["0-30", "31-60", "61-100", "101-150", "151-200", "201+"])
g = later.groupby(["subset", "rband"], observed=True).agg(행=("any_out", "size"), 엔진=("unit", "nunique"),
                                                          범위밖비율=("any_out", "mean"), 평균범위밖센서수=("n_out", "mean"))
print("초기 범위 밖(행 단위), RUL 구간별:")
print(g.round(3).to_string())
fz_out = ec.out_count(fit_z, lo, hi, USE).sum(axis=1)
alarm = ec.first_alarm(fit_z, fz_out)
print("\nV6 첫 경보(범위 밖 3개+ 가 3 cycle 연속) RUL, 서브셋별 엔진 분포:")
print(alarm.groupby("subset").alarm_rul.describe()[["count", "min", "25%", "50%", "75%", "max"]].round(0))
print("못 찾은 엔진:", alarm.alarm_rul.isna().groupby(alarm.subset).sum().to_dict())
h = later[later.rul > 150].groupby(["subset", "unit"]).any_out.mean()
print("\nH10 엔진 단위: 엔진별 (cycle>30 & RUL>150) 행 중 범위 밖 비율의 중앙값·25~75%:")
print(h.groupby("subset").describe()[["count", "25%", "50%", "75%"]].round(3))
print("RUL>150 & cycle>30 행이 있는 엔진 수:", h.groupby("subset").size().to_dict())
for s, v in v1_med.items():
    L = life[life.subset == s].life
    print(f"  (ii) 정상 행 0개 엔진({s}, RUL>{v} 행 없음 = 수명 <= {v}+1): {int((L <= v + 1).sum())} / {len(L)}")
fig, ax = plt.subplots(figsize=(9, 4.2))
for s in SUBSETS:
    gg = g.loc[s]
    ax.plot(range(len(gg)), gg["평균범위밖센서수"], marker="o", color=COLOR[s], ls=LS[s], label=s)
ax.set_xticks(range(len(gg)), gg.index)
ax.invert_xaxis()
ax.set_xlabel("남은 수명 RUL 구간 (cycle) → 고장")
ax.set_ylabel("초기 범위 밖 센서 수 (행 평균)")
ax.set_title("건강할 때(첫 30 cycle) 범위를 벗어난 센서 수 — 고장에 가까울수록")
ax.legend(frameon=False)
save(fig, "06_초기기준_이상값.png", "초기 범위 밖 센서 수는 RUL 101 이상에서 행당 0.1~0.8개, RUL 0-30에서 6.5~9.0개. 추세의 다른 표현이다.")

# #####################################################################
title("10. test 분포 비교 (라벨 없음, 엔진 단위): 마지막 관측 cycle의 s11 z")
# #####################################################################
te = pd.read_csv(os.path.join(ec.PREP, "test_prep.csv"))
te_z = pd.concat([te[["subset", "unit", "cycle"]], ec.zscore(te, st)], axis=1)
last = te_z.loc[te_z.groupby(["subset", "unit"]).cycle.idxmax()]
curve = fit_z.groupby(["subset", "rbin"], observed=True).sensor_11.median()
for s in SUBSETS:
    t = last.loc[last.subset == s, "sensor_11"]
    nf = fit_z.loc[(fit_z.subset == s) & fit_z.near, "sensor_11"]
    q25 = nf.quantile(0.25)
    c_ = curve.loc[s]
    cross = [iv.left for iv, v in c_.items() if v <= t.median()]
    print(f"  {s}: test {len(t)}대 마지막 s11 z 중앙값 {t.median():.2f} | fit 전체 행 중앙값 "
          f"{fit_z.loc[fit_z.subset == s, 'sensor_11'].median():.2f} | fit RUL<=30 행 중앙값 {nf.median():.2f}, 25% {q25:.2f} | "
          f"fit RUL<=30 25%를 넘는 test 엔진 {int((t > q25).sum())}/{len(t)} | "
          f"fit RUL별 s11 중앙값 곡선에서 test 중앙값에 해당하는 RUL ≈ {min(cross) if cross else 'NA'}~{min(cross) + 10 if cross else ''}")
q25_all = {s: fit_z.loc[(fit_z.subset == s) & fit_z.near, "sensor_11"].quantile(0.25) for s in SUBSETS}
n_over = sum(int((last.loc[last.subset == s, "sensor_11"] > q25_all[s]).sum()) for s in SUBSETS)
print(f"전체: fit RUL<=30 25%를 넘는 test 엔진 {n_over}/{len(last)}")
fig, axes = plt.subplots(1, 4, figsize=(17, 4.0), sharey=True, sharex=True)
for ax, s in zip(axes, SUBSETS):
    fa = fit_z.loc[fit_z.subset == s, "sensor_11"]
    nf = fit_z.loc[(fit_z.subset == s) & fit_z.near, "sensor_11"]
    t = last.loc[last.subset == s, "sensor_11"]
    ax.hist(fa, bins=60, density=True, alpha=0.35, color="grey", label="fit 전체 행")
    ax.hist(nf, bins=40, density=True, alpha=0.25, color="black", label="fit 고장 임박(RUL≤30) 행")
    ax.hist(t, bins=30, density=True, histtype="step", lw=2, color=COLOR[s], label="test 엔진 마지막 cycle")
    ax.axvline(t.median(), color=COLOR[s], lw=2)
    ax.axvline(fa.median(), color="#666666", ls="--", lw=1.5)
    ax.axvline(nf.median(), color="black", ls=":", lw=1.8)
    ax.set_title(f"{s} (test {len(t)}대)")
    ax.set_xlabel("sensor_11 z점수")
    ax.set_xlim(-3, 4)
axes[0].set_ylabel("밀도")
h, l_ = axes[0].get_legend_handles_labels()
h += [plt.Line2D([], [], color="black", lw=2), plt.Line2D([], [], color="#666666", ls="--"),
      plt.Line2D([], [], color="black", ls=":")]
l_ += ["세로 실선 = test 중앙값", "파선 = fit 전체 중앙값", "점선 = fit 고장 임박 중앙값"]
fig.legend(h, l_, loc="lower center", ncol=6, frameon=False, fontsize=9, bbox_to_anchor=(0.5, -0.06))
fig.suptitle("test 엔진이 잘린 시점의 상태 — 학습 데이터 분포와 비교 (정답 사용 안 함)", fontsize=12)
fig.tight_layout(rect=(0, 0.04, 1, 1))
save(fig, "07_test_마지막cycle_분포.png", "test 마지막 cycle의 s11 중앙값(실선)은 fit 전체 중앙값(파선)보다 약간 오른쪽, fit 고장 임박 중앙값(점선)보다 훨씬 왼쪽. 수치는 10절.")

# #####################################################################
title("11. 두 갈래(H3+H4): 엔진별 마지막 10 cycle 평균 z — 음수 비율·분류 (V3)")
# #####################################################################
tw = ec.two_way_table(fit_z)
print(tw.round(3).to_string(index=False))
endv = ec.end_values(fit_z, ec.H3_SENSORS)
PANEL = ["sensor_7", "sensor_12", "sensor_15", "sensor_20"]
fig, axes = plt.subplots(1, 4, figsize=(19, 4.2), sharey=True)
clip_note = []
for ax, c in zip(axes, PANEL):
    for s in SUBSETS:
        v = endv.loc[endv.subset == s, c]
        n_cut = int(((v < -4) | (v > 4)).sum())
        if n_cut:
            clip_note.append(f"{c} {s} {n_cut}대")
        ax.hist(v.clip(-4, 4), bins=np.linspace(-4, 4, 33), histtype="step", lw=2, color=COLOR[s], ls=LS[s],
                density=True, label=f"{s} (n={len(v)})")
    ax.set_title(f"{c} ({SENSOR_INFO[c]})")
    ax.set_xlabel("마지막 10 cycle 평균 z점수")
    ax.set_xlim(-4, 4)
axes[0].set_ylabel("엔진 비율 (밀도)")
axes[0].legend(frameon=False)
print("x축 ±4 밖이라 끝에 붙여 그린 엔진:", clip_note or "없음")
fig.suptitle("고장 직전 값이 엔진마다 두 무리로 갈리나 — 고장 모드 단서(라벨 없음). x축 ±4 밖 엔진은 끝 칸에 붙임: " + (", ".join(clip_note) or "없음"), fontsize=12)
fig.tight_layout()
save(fig, "08_고장직전_분포_모드단서.png",
     "FD003·FD004에서 s15는 약 -3과 +2, s20은 약 -2와 +2 두 무리. s7·s12도 FD003·004에서 두 무리. FD001·002는 한 무리. 고장 모드 단서일 뿐(라벨 없음).")
print("\n끝.")
