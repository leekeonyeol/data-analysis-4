# =====================================================================
#  CNC experiment_01 탐색 분석(EDA)
# =====================================================================
# 데이터: data/experiment_01.csv (형님이 준 "CNC 비식별화 원본데이터" 중 실험 1번)
#   한 줄 = 한 시점으로 보고, 파일의 줄 순서를 시간 순서로 본다 (시각 열이 없음).
#   라벨(공구 마모·불량)은 이 파일에 없다. 그래서 관계만 보고 인과는 말하지 않는다.
#   단위는 파일에 없다. 그림의 축에는 "단위 미상"을 붙인다.
# 실행: python eda.py   (어느 위치에서 실행해도 됨)  -> 콘솔 출력 + figs/*.png
import csv
import os

import matplotlib

matplotlib.use("Agg")  # 창을 띄우지 않고 파일로만 그리는 모드 (pyplot 보다 먼저)
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data", "experiment_01.csv")
OUT = os.path.join(HERE, "figs")
os.makedirs(OUT, exist_ok=True)

# 한글 글꼴 설정 (안 하면 한글이 □□ 로 깨져요) - 레포 실습 파일과 같은 방식
for font_name in ("Malgun Gothic", "AppleGothic", "NanumGothic"):
    if font_name in {f.name for f in font_manager.fontManager.ttflist}:
        plt.rcParams["font.family"] = font_name
        break
plt.rcParams["axes.unicode_minus"] = False
pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 30)

AXES = ["X", "Y", "Z", "S"]
Z_CUT = 3  # 이상치 후보 기준: |Z| > 3 (03단원 3시그마 규칙)
R_CUT = 0.9  # 강한 상관 기준: |r| >= 0.9


def title(s):
    print("\n" + "=" * 70 + "\n" + s + "\n" + "=" * 70)


df = pd.read_csv(DATA, encoding="utf-8-sig")
num = df.select_dtypes("number").columns.tolist()

# #####################################################################
title("1. 기본 정보: 행·열·자료형·결측·중복·상수 열")
# #####################################################################
print("행 수:", len(df), "/ 열 수:", df.shape[1])
print("자료형별 열 수:", df.dtypes.astype(str).value_counts().to_dict())
print("숫자 아닌 열:", [c for c in df.columns if c not in num])
print("결측 칸 수(전체):", int(df.isna().sum().sum()))
print("완전 중복 행 수:", int(df.duplicated().sum()))
print("Z_OutputPower 열 존재:", "Z_OutputPower" in df.columns)
print("축별 열 수:", {a: sum(c.startswith(a + "_") for c in df.columns) for a in AXES})

const = [c for c in df.columns if df[c].nunique() == 1]
zero = [c for c in num if (df[c] == 0).all()]
print("\n상수 열(값이 하나뿐) %d개:" % len(const))
for c in const:
    print("   %-26s 값 = %s %s" % (c, df[c].iloc[0], "(전부 0)" if c in zero else ""))

# 값 '4'가 유난히 많다 -> 정지 상태의 0 대신 4가 찍힌 것일 수 있음 (확인 불가, 관찰만)
four = [c for c in num if c.endswith(("Velocity", "Acceleration"))]
print("\n속도·가속도 열에서 값이 정확히 4인 비율:")
print((df[four] == 4).mean().round(3).sort_values(ascending=False).to_string())

use = [c for c in num if c not in const]  # 아래 분석은 상수 열을 뺀 숫자 열로
print("\n분석에 쓰는 숫자 열(상수 열 제외):", len(use), "개")

# #####################################################################
title("2. Machining_Process: 행 수와 공정 흐름(순서)")
# #####################################################################
mp = df["Machining_Process"]
print(mp.value_counts().to_string())

seg_id = mp.ne(mp.shift()).cumsum()  # 공정이 바뀔 때마다 번호 +1 -> 연속 구간
seg = (
    df.assign(seg=seg_id, row=df.index)
    .groupby("seg")
    .agg(
        공정=("Machining_Process", "first"),
        시작행=("row", "min"),
        끝행=("row", "max"),
        행수=("row", "size"),
        이송속도=("M_CURRENT_FEEDRATE", lambda s: "/".join(map(str, sorted(s.unique())))),
        seq_최소=("M_sequence_number", "min"),
        seq_최대=("M_sequence_number", "max"),
    )
)
print("\n연속 구간(파일 줄 순서 기준, 행 번호는 0부터):")
print(seg.to_string(index=False))
print("\n흐름:", " -> ".join(seg["공정"]))
print("M_sequence_number 단조 증가 여부:", df["M_sequence_number"].is_monotonic_increasing)
sq = df["M_sequence_number"]
drop = sq.diff() < 0  # 앞 줄보다 작아진 줄
print("  앞 줄보다 작아진 줄: %d개, 그 줄의 값 분포: %s" % (drop.sum(), sq[drop].value_counts().to_dict()))
print("  작아진 줄 사이 간격(줄 수) 분포:", pd.Series(np.diff(np.flatnonzero(drop))).value_counts().head(5).to_dict())

# #####################################################################
title("3. 축별 추종 오차 = Actual - Set")
# #####################################################################
rows = []
for a in AXES:
    for q in ("Position", "Velocity", "Acceleration"):
        e = df[f"{a}_Actual{q}"] - df[f"{a}_Set{q}"]
        rows.append(
            {
                "축": a,
                "항목": q,
                "평균": e.mean(),
                "표준편차": e.std(),
                "평균절대오차": e.abs().mean(),
                "절대오차_95%": e.abs().quantile(0.95),
                "최대절대오차": e.abs().max(),
                "오차0_비율": (e == 0).mean(),
            }
        )
err = pd.DataFrame(rows)
print(err.round(4).to_string(index=False))

# 값이 대부분 유효숫자 3자리로 기록돼 있다(예: 166, 82.4, 0.0632). 그 자리 한 칸 = 유효숫자 3자리 눈금.
print("\n위치 오차가 '유효숫자 3자리 눈금' 1칸 이하인 줄의 비율 (눈금 = 10^(floor(log10|Set|)-2)):")
for a in AXES:
    sp = df[f"{a}_SetPosition"].abs()
    step = 10.0 ** (np.floor(np.log10(sp.where(sp > 0))) - 2)
    e = (df[f"{a}_ActualPosition"] - df[f"{a}_SetPosition"]).abs()
    nz = e > 0
    in1 = nz & (e <= step * 1.0001)
    print("  %s: 전체 줄 기준 %.4f / 오차 0 아닌 줄 기준 %.4f  (오차 0 아닌 줄 %d개 중 1칸 이하 %d개)"
          % (a, (e <= step * 1.0001).mean(), in1.sum() / nz.sum(), nz.sum(), in1.sum()))


def sig_digits(text):
    """csv에 적힌 글자 그대로의 유효숫자 자리수 (예: '82.4' -> 3, '0.0632' -> 3, '1.42E-06' -> 3)"""
    m = text.strip().lower().split("e")[0].replace("-", "").replace("+", "")
    if "." in m:
        d = m.replace(".", "").lstrip("0")
    else:
        d = m.lstrip("0").rstrip("0")  # 정수의 끝 0은 자리수로 셀지 알 수 없어서 뺀다
    return len(d)


# 반올림 해석의 근거: 파일 글자 그대로의 유효숫자 자리수를 센다 (09단원 csv 방식으로 원문 읽기)
with open(DATA, "r", encoding="utf-8-sig") as f:
    raw = list(csv.reader(f))
head, body = raw[0], raw[1:]
print("\n유효숫자 자리수 분포 (csv 글자 그대로, 값 0은 자리수 0):")
dig_all = {}
for c in [f"{a}_{k}Position" for a in AXES for k in ("Actual", "Set")]:
    i = head.index(c)
    vc = pd.Series([sig_digits(r[i]) for r in body]).value_counts().sort_index()
    print("  %-17s %s" % (c, vc.to_dict()))
for c in num:
    i = head.index(c)
    for v in (sig_digits(r[i]) for r in body):
        dig_all[v] = dig_all.get(v, 0) + 1
tot = sum(dig_all.values())
print("  숫자 열 %d개 전체 칸 %d개: %s" % (len(num), tot, {k: dig_all[k] for k in sorted(dig_all)}))
print("  3자리 이하 칸 비율: %.4f / 4자리 이상: %.4f" % (sum(v for k, v in dig_all.items() if k <= 3) / tot, sum(v for k, v in dig_all.items() if k >= 4) / tot))

# S 위치 오차 부호: 한쪽(Actual < Set)으로 치우쳤는지
es = df["S_ActualPosition"] - df["S_SetPosition"]
print("\nS 위치 오차 부호: <0 %d줄, =0 %d줄, >0 %d줄 / 0 이하 비율 %.4f / 오차 0 아닌 줄 중 음수 비율 %.4f"
      % ((es < 0).sum(), (es == 0).sum(), (es > 0).sum(), (es <= 0).mean(), (es < 0).sum() / (es != 0).sum()))

# Z 위치 오차가 어느 공정에 있는지: 비가공(Starting·Prep·Repositioning·end) vs 가공(Layer*)
ez = (df["Z_ActualPosition"] - df["Z_SetPosition"]).abs()
is_cut = df["Machining_Process"].str.startswith("Layer")
print("\nZ 위치 오차 0 아닌 줄의 위치:")
for name, m in (("비가공", ~is_cut), ("가공", is_cut)):
    print("  %-4s n=%4d  오차≠0 %3d줄 (구간 안 비율 %.4f)  평균절대오차 %.4f  최대 %.4g"
          % (name, m.sum(), (ez[m] > 0).sum(), (ez[m] > 0).mean(), ez[m].mean(), ez[m].max()))
print("  오차≠0 줄 중 비가공 비중: %.4f" % (((ez > 0) & ~is_cut).sum() / (ez > 0).sum()))

print("\n위치 추종 오차의 평균절대오차, 공정별 (행 수 n 포함):")
pos_err = pd.DataFrame(
    {a: (df[f"{a}_ActualPosition"] - df[f"{a}_SetPosition"]).abs() for a in AXES}
)
pos_err["Machining_Process"] = mp
order = list(dict.fromkeys(mp))  # 처음 나온 순서 = 공정 흐름 순서
t = pos_err.groupby("Machining_Process")[AXES].mean().reindex(order)
t["n"] = mp.value_counts().reindex(order)
print(t.round(3).to_string())

# #####################################################################
title("4. 주요 변수의 공정별 통계")
# #####################################################################
KEY = [
    "X_CurrentFeedback",
    "Y_CurrentFeedback",
    "S_CurrentFeedback",
    "X_OutputPower",
    "Y_OutputPower",
    "S_OutputPower",
    "S_ActualVelocity",
    "M_CURRENT_FEEDRATE",
]
for c in KEY:
    s = df.groupby("Machining_Process")[c].agg(["count", "mean", "std", "min", "median", "max"])
    print("\n[%s]" % c)
    print(s.reindex(order).to_string(float_format=lambda v: "%.4g" % v))

cut = mp.str.startswith("Layer")
SV = ["S_ActualVelocity", "S_CurrentFeedback", "S_OutputPower"]

# 스핀들 상태: 전체 줄(Prep·end 포함)에서 속도로 나눈다
#   정속 = 가공 구간 중앙값의 95% 이상 / 정지 = 4 ± 0.01 (정지 때 4가 찍힘, §1) / 그 사이 = 변속(기동·감속)
cut_med = df.loc[cut, "S_ActualVelocity"].median()
sv = df["S_ActualVelocity"]
state = pd.Series(np.where(sv >= 0.95 * cut_med, "정속", np.where((sv - 4).abs() <= 0.01, "정지", "변속")), index=df.index)
print("\n스핀들 상태 (전체 줄, 가공 구간 S_ActualVelocity 중앙값 %.4g의 95%% = %.4g 이상이면 정속, 4±0.01이면 정지):"
      % (cut_med, 0.95 * cut_med))
print(pd.crosstab(mp, state).reindex(order).to_string())
chg = state == "변속"
print("변속 줄: %s" % df.index[chg].tolist())
# 변속 직후 첫 정속 줄도 전류가 튀므로(아래 표) 과도 구간에 넣는다
trans = chg | (chg.shift(1, fill_value=False) & (state == "정속"))
print("과도 구간(변속 줄 + 직후 정속 1줄): %s" % df.index[trans].tolist())
print(df.loc[trans | trans.shift(-1, fill_value=False), ["Machining_Process"] + SV].to_string())

print("\nend 구간 (행 %d~%d) 스핀들 값 - 감속이 기록됐는지 확인:" % (seg["시작행"].iloc[-1], seg["끝행"].iloc[-1]))
print(df.loc[mp == "end", ["Machining_Process"] + SV + ["S_SetVelocity", "Z_ActualPosition"]].to_string())

l1 = mp == "Layer 1 Up"
print("\nLayer 1 Up S_CurrentFeedback 표준편차: 전체 %.4g (n=%d) / 과도 구간 뺀 뒤 %.4g (n=%d)"
      % (df.loc[l1, "S_CurrentFeedback"].std(), l1.sum(), df.loc[l1 & ~trans, "S_CurrentFeedback"].std(), (l1 & ~trans).sum()))

# Z 접근 구간: 가공 구간인데 Z 위치가 그 Layer의 최저 위치(가공 깊이)보다 위에 있는 줄
print("\n가공 구간 안에서 Z가 그 Layer 최저 위치보다 위인 줄 (Z 하강 중 추정):")
z_app = pd.Series(False, index=df.index)
for p in [o for o in order if o.startswith("Layer")]:
    g = df.loc[mp == p, "Z_ActualPosition"]
    hi = g[g > g.min()]
    z_app[hi.index] = True
    where = "행 %d~%d" % (hi.index.min(), hi.index.max()) if len(hi) else "-"
    print("  %-13s n=%3d  최저 Z=%.4g  위인 줄 %2d개  %s (구간 시작행 %d)" % (p, len(g), g.min(), len(hi), where, g.index.min()))

# 가공(정상) = Layer 줄 - Z 접근 줄 - 스핀들 과도 줄
clean = cut & ~z_app & ~trans
print("\n가공(정상) 줄 = Layer %d - Z 접근 %d - 과도 %d (겹침 %d) = %d"
      % (cut.sum(), (cut & z_app).sum(), (cut & trans).sum(), (cut & z_app & trans).sum(), clean.sum()))

# Repositioning vs 가공: 스핀들 신호가 절삭 부하를 가르는지
grp = pd.Series(np.select([clean, cut & z_app & ~trans, (mp == "Repositioning") & (state == "정속")],
                          ["가공(정상)", "Z 접근", "Repositioning(정속)"], "기타"), index=df.index)
print("\n스핀들 신호 비교 (과도 줄 제외, Z 접근 = Z 접근 줄 - 과도 줄):")
g3 = df[grp != "기타"].groupby(grp[grp != "기타"])[SV].agg(["count", "mean", "median", "std"])
print(g3.reindex(["가공(정상)", "Z 접근", "Repositioning(정속)"]).to_string(float_format=lambda v: "%.4g" % v))
a_, b_ = df.loc[grp == "가공(정상)"], df.loc[grp == "Repositioning(정속)"]
for c in SV[1:]:
    d = a_[c].mean() - b_[c].mean()
    print("  %-18s 평균 차(가공-Repositioning) %.4g / 가공 표준편차 %.4g / 차÷표준편차 %.3f" % (c, d, a_[c].std(), d / a_[c].std()))
same = all(abs(a_[c].mean() - b_[c].mean()) < 0.5 * a_[c].std() for c in SV[1:])
print("  판정(평균 차 < 0.5×표준편차):", "스핀들 신호로는 절삭 부하가 구분되지 않는다" if same else "스핀들 신호에 차이가 있다")

# 가공(정상) 줄만: Up vs Down (중앙값 + 산포)
dirn = mp[clean].str.split().str[-1]
print("\n가공(정상) 줄만, 방향별 (Up n=%d / Down n=%d) - 줄들은 시계열이라 서로 독립이 아님:" % ((dirn == "Up").sum(), (dirn == "Down").sum()))
for c in ["X_CurrentFeedback", "Y_CurrentFeedback"]:
    u, d = df.loc[clean & mp.str.endswith("Up"), c], df.loc[clean & mp.str.endswith("Down"), c]
    print("  %-18s 중앙값 Up %.4g / Down %.4g | 평균 Up %.4g / Down %.4g | 표준편차 Up %.4g / Down %.4g | 평균차 %.4g, 평균차÷큰 표준편차 %.3f | Up 양수 비율 %.3f, Down 음수 비율 %.3f"
          % (c, u.median(), d.median(), u.mean(), d.mean(), u.std(), d.std(), u.mean() - d.mean(), (u.mean() - d.mean()) / max(u.std(), d.std()), (u > 0).mean(), (d < 0).mean()))

# #####################################################################
title("5. 이상치 후보: |Z| > %d (열 전체 평균·표준편차 기준)" % Z_CUT)
# #####################################################################
z = (df[use] - df[use].mean()) / df[use].std()
flag = z.abs() > Z_CUT
cnt = flag.sum().sort_values(ascending=False)
print("열별 이상치 후보 개수 (0개인 열 생략):")
print(cnt[cnt > 0].to_string())
print("\n이상치 후보가 하나라도 있는 행: %d / %d" % (flag.any(axis=1).sum(), len(df)))
by_p = pd.DataFrame({"n": mp.value_counts(), "후보행": mp[flag.any(axis=1)].value_counts()}).reindex(order).fillna(0)
by_p["후보행_비율"] = by_p["후보행"] / by_p["n"]
print("\n공정별 이상치 후보 행 (n=공정 행 수):")
print(by_p.round(3).to_string())

edge = seg_id.ne(seg_id.shift()) | seg_id.ne(seg_id.shift(-1))  # 구간 첫 줄·끝 줄
near = edge | edge.shift(1, fill_value=False) | edge.shift(-1, fill_value=False)  # ±1줄
fr = flag.any(axis=1)
print("\n공정 경계 ±1줄 안의 행: %d개 중 후보 %d개 (%.1f%%)" % (near.sum(), (fr & near).sum(), 100 * (fr & near).sum() / near.sum()))
print("그 밖의 행        : %d개 중 후보 %d개 (%.1f%%)" % ((~near).sum(), (fr & ~near).sum(), 100 * (fr & ~near).sum() / (~near).sum()))

# 5-2. 비가공 공정(Starting·Prep·Repositioning·end)은 이송속도부터 달라 전부 후보로 잡힌다.
#      그래서 가공 구간(Layer*) 줄만 모아 그 안의 평균·표준편차로 다시 본다.
lay = df.loc[cut, [c for c in use if df.loc[cut, c].nunique() > 1]]
zl = (lay - lay.mean()) / lay.std()
fl = zl.abs() > Z_CUT
cl = fl.sum().sort_values(ascending=False)
rl = fl.any(axis=1)
print("\n[5-2] 가공 구간만 (%d줄, 그 안의 평균·표준편차 기준, 가공 구간에서 상수인 열 제외 %d열):" % (len(lay), lay.shape[1]))
print("  후보 행: %d / %d (%.1f%%)" % (rl.sum(), len(lay), 100 * rl.mean()))


def chance(k):
    """열 k개가 서로 독립인 정규분포일 때 한 줄이 우연히 |Z|>3에 1번 이상 걸릴 확률"""
    return 1 - 0.9973 ** k


print("  우연 기대 비율(열 %d개 독립·정규 가정, 1-0.9973^%d): %.1f%%" % (lay.shape[1], lay.shape[1], 100 * chance(lay.shape[1])))
print("  그중 과도 구간 줄: %d / %d, Z 접근 줄: %d / %d" % ((rl & trans[cut]).sum(), (cut & trans).sum(), (rl & z_app[cut]).sum(), (cut & z_app).sum()))
print("  공정별 후보 행:", mp[cut][rl].value_counts().reindex(order).dropna().astype(int).to_dict())
print("  열별 후보 개수 상위 10:")
print(cl[cl > 0].head(10).to_string())

# 5-3. 위 후보에서 Z 접근 줄·과도 줄을 뺀 나머지
rest = rl & clean[cut]
print("\n[5-3] 5-2 후보에서 Z 접근·과도 줄을 뺀 나머지: %d / %d줄 (%.1f%%)" % (rest.sum(), clean.sum(), 100 * rest.sum() / clean.sum()))
print("  공정별:", mp[cut][rest].value_counts().reindex(order).dropna().astype(int).to_dict())
print("  걸린 열(개수):", fl[rest].sum()[lambda s: s > 0].sort_values(ascending=False).to_dict())
print("  줄당 걸린 열 수 분포:", fl[rest].sum(axis=1).value_counts().sort_index().to_dict())

# 5-4. 가공(정상) 줄만, 연속형 열만 다시: 이산 열(값 20종 이하)·IQR=0 열은 정규분포 가정이 안 맞아 뺀다
cl_df = df.loc[clean, use]
cont = [c for c in use if cl_df[c].nunique() > 20 and cl_df[c].quantile(0.75) - cl_df[c].quantile(0.25) > 0]
drop_c = [c for c in use if c not in cont]
print("\n[5-4] 가공(정상) %d줄, 연속형 열 %d개만 (뺀 열 %d개: 값 20종 이하 또는 IQR=0)" % (clean.sum(), len(cont), len(drop_c)))
print("  뺀 열:", drop_c)
x = cl_df[cont]
f_z = ((x - x.mean()) / x.std()).abs() > Z_CUT
mad = (x - x.median()).abs().median()
f_m = ((x - x.median()).abs() / (1.4826 * mad)).abs() > Z_CUT  # 1.4826*MAD = 정규분포일 때의 표준편차
for name, f in (("평균·표준편차 |Z|>3", f_z), ("중앙값·MAD |Z|>3", f_m)):
    r_ = f.any(axis=1)
    print("  %-18s 후보 행 %3d / %d (%.1f%%), 우연 기대 %.1f%% | 상위 열 %s"
          % (name, r_.sum(), len(x), 100 * r_.mean(), 100 * chance(len(cont)), f.sum().sort_values(ascending=False).head(5).to_dict()))

iqr0 = [c for c in use if df[c].quantile(0.75) - df[c].quantile(0.25) == 0]
print("\n참고: IQR이 0이라 IQR 규칙을 쓸 수 없는 열 %d개:" % len(iqr0), iqr0)

# #####################################################################
title("6. 강한 상관 쌍: |Pearson r| >= %.1f (상수 열 제외)" % R_CUT)
# #####################################################################
corr = df[use].corr()
pairs = []
for i, c1 in enumerate(use):
    for c2 in use[i + 1 :]:
        r = corr.loc[c1, c2]
        if abs(r) >= R_CUT:
            same = c1.replace("Actual", "Set") == c2 or c2.replace("Actual", "Set") == c1
            pairs.append((c1, c2, r, "Set-Actual 짝" if same else ""))
pairs = pd.DataFrame(pairs, columns=["열1", "열2", "r", "비고"]).sort_values("r", key=abs, ascending=False)
print("전체 %d쌍 (그중 같은 신호의 Set-Actual 짝 %d쌍)" % (len(pairs), (pairs["비고"] != "").sum()))
print(pairs.round(4).to_string(index=False))

# 스핀들 꺼짐(Prep 등)/켜짐 두 덩어리만으로도 r이 커질 수 있어서, 가공 구간 줄만으로 다시 계산
print("\nSet-Actual 짝이 아닌 쌍, 줄 범위를 줄여 다시 계산한 r:")
print("  (A 전체 n=%d / B Layer n=%d / C Layer-과도 n=%d / D 가공(정상) n=%d)" % (len(df), cut.sum(), (cut & ~trans).sum(), clean.sum()))
for _, p in pairs[pairs["비고"] == ""].iterrows():
    # 한쪽 열이 상수면 r은 정의되지 않는다(계산값 0 근처는 의미 없음)
    rr = ["상수-정의안됨" if df.loc[m, [p["열1"], p["열2"]]].nunique().min() == 1 else "%.4f" % df.loc[m, p["열1"]].corr(df.loc[m, p["열2"]])
          for m in (cut, cut & ~trans, clean)]
    print("  %-18s ~ %-18s A %.4f / B %s / C %s / D %s" % (p["열1"], p["열2"], p["r"], *rr))
print("  가공(정상) 줄의 S_SetVelocity 값 종류:", df.loc[clean, "S_SetVelocity"].value_counts().to_dict())

# #####################################################################
title("7. 그래프 저장")
# #####################################################################
idx = df.index
# 공정 색: 비가공은 서로 다른 진한 색, Layer는 층마다 같은 계열(Up 진하게 / Down 연하게)
cmap = {
    "Starting": "#000000", "Prep": "#ff7f0e", "Repositioning": "#17becf", "end": "#d62728",
    "Layer 1 Up": "#2ca02c", "Layer 1 Down": "#98df8a",
    "Layer 2 Up": "#9467bd", "Layer 2 Down": "#c5b0d5",
    "Layer 3 Up": "#8c564b", "Layer 3 Down": "#c49c94",
}
BG_ALPHA = 0.3  # 배경 띠와 범례 견본이 같은 투명도를 쓴다
SHORT = {"Starting": "Start", "Prep": "Prep", "Repositioning": "Repo.", "end": "end"}


def shade(ax, names=False):
    """공정 구간을 배경색으로 칠하기. names=True면 좁은 띠(40줄 미만) 위쪽에 공정 이름을 쓴다"""
    for _, r in seg.iterrows():
        ax.axvspan(r["시작행"] - 0.5, r["끝행"] + 0.5, color=cmap[r["공정"]], alpha=BG_ALPHA, lw=0, zorder=0)  # 띠는 맨 뒤로
        if names and r["행수"] < 40:
            ax.text((r["시작행"] + r["끝행"]) / 2, 0.98, SHORT.get(r["공정"], r["공정"]), transform=ax.get_xaxis_transform(),
                    rotation=90, ha="center", va="top", fontsize=8)


def bg_legend(ax):
    """배경 공정색 범례를 그림 밖 오른쪽에 (이미 있는 범례는 유지)"""
    if ax.get_legend() is not None:
        ax.add_artist(ax.get_legend())
    hs = [plt.Rectangle((0, 0), 1, 1, color=cmap[p], alpha=BG_ALPHA) for p in order]
    ax.legend(hs, order, title="배경 = 공정 구간", loc="upper left", bbox_to_anchor=(1.01, 1), fontsize=8, title_fontsize=8)


XLAB = "행 번호 (파일 순서, 시간 간격 미상)"

# 1) 공정 흐름 + 축 위치
fig, ax = plt.subplots(2, 1, figsize=(13, 7), sharex=True)
for a in ("X", "Y", "Z"):
    ax[0].plot(idx, df[f"{a}_ActualPosition"], label=f"{a}_ActualPosition", lw=1)
shade(ax[0], names=True)
ax[0].set_ylabel("위치 (단위 미상)")
ax[0].legend(loc="upper left", bbox_to_anchor=(1.01, 1), fontsize=8)
ax[0].set_title("experiment_01: 축 위치와 공정 구간 (배경색 = Machining_Process)")
ax[1].plot(idx, df["S_CurrentFeedback"], lw=0.8, color="k", label="S_CurrentFeedback")
shade(ax[1])
ax[1].set_ylabel("S_CurrentFeedback (단위 미상)")
ax[1].set_xlabel(XLAB)
bg_legend(ax[1])
fig.tight_layout()
fig.savefig(os.path.join(OUT, "01_공정흐름_축위치.png"), dpi=120)
plt.close(fig)

# 2) 위치 추종 오차 - S는 크기(최대 10)가 달라 X·Y·Z를 가리므로 패널을 나눔
fig, ax = plt.subplots(2, 1, figsize=(13, 6), sharex=True)
for a in ("X", "Y", "Z"):
    ax[0].plot(idx, df[f"{a}_ActualPosition"] - df[f"{a}_SetPosition"], lw=0.8, label=a)
ax[1].plot(idx, df["S_ActualPosition"] - df["S_SetPosition"], lw=0.8, color="tab:red", label="S")
for k in (0, 1):
    shade(ax[k], names=(k == 0))
    ax[k].set_ylabel("위치 오차 (단위 미상)")
    ax[k].legend(loc="lower right")
bg_legend(ax[0])
ax[0].set_title("X·Y·Z축 위치 추종 오차 (Actual - Set, 값은 유효숫자 약 3자리로 기록됨, 배경색 = 공정 구간, 그림 01과 같음)")
ax[1].set_title("S축(스핀들) 위치 추종 오차 (Actual - Set, |Set|≥1000이면 기록 눈금 10)")
ax[1].set_xlabel(XLAB)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "02_위치추종오차.png"), dpi=120)
plt.close(fig)

# 3) 공정별 상자그림: 스핀들 전류·전력
fig, ax = plt.subplots(1, 2, figsize=(13, 5.5))
labels = ["%s\n(n=%d)" % (p, (mp == p).sum()) for p in order]
for k, c in enumerate(["S_CurrentFeedback", "S_OutputPower"]):
    ax[k].boxplot([df.loc[mp == p, c] for p in order], tick_labels=labels)
    ax[k].set_title(f"공정별 {c} (원 라벨 기준, 과도 행 포함)")
    ax[k].set_ylabel(f"{c} (단위 미상)")
    ax[k].set_xlabel("Machining_Process")
    ax[k].tick_params(axis="x", rotation=45, labelsize=8)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "03_공정별_스핀들전류_전력.png"), dpi=120)
plt.close(fig)

# 4) 상관 히트맵
fig, ax = plt.subplots(figsize=(13, 11))
im = ax.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
ax.set_xticks(range(len(use)), use, rotation=90, fontsize=7)
ax.set_yticks(range(len(use)), use, fontsize=7)
fig.colorbar(im, ax=ax, label="Pearson r (단위 없음)")
ax.set_title("숫자 열 상관 - 전체 %d행 기준(비가공·스핀들 정지 포함), 상수 열 %d개 제외" % (len(df), len(const)))
fig.tight_layout()
fig.savefig(os.path.join(OUT, "04_상관히트맵.png"), dpi=120)
plt.close(fig)

# 5) 이상치 후보 개수: 행별 후보 열 수
fig, ax = plt.subplots(figsize=(13, 4))
ax.bar(idx, flag.sum(axis=1), width=1.0, color="#333333")
shade(ax, names=True)
bg_legend(ax)
ax.set_title("행별 이상치 후보 열 수 (%d열, 전체 %d행의 평균·표준편차 기준 %d시그마 밖)" % (flag.shape[1], len(df), Z_CUT))
ax.set_xlabel(XLAB)
ax.set_ylabel("후보 열 수 (개)")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "05_행별_이상치후보.png"), dpi=120)
plt.close(fig)

print("저장 폴더:", OUT)
for f in sorted(os.listdir(OUT)):
    print("  ", f)

# 자가 점검: 구간 행 수 합 = 전체 행 수, 공정 행 수 합 = 전체 행 수
assert seg["행수"].sum() == len(df)
assert by_p["n"].sum() == len(df)
print("\n자가 점검 통과")
