# =====================================================================
#  시뮬레이터: predict.run_engine에 조건(엔진 이력)을 넣고 그래프·조건 기록·대조표·웹용 표를 저장
# =====================================================================
# 모델·예측 함수는 ../model/predict.py, common.py, models/*.joblib를 그대로 불러 쓴다(고치지 않음).
# 읽는 파일: ../model/sim_slider_degradation.csv, sim_samples.csv, ../prep/train_prep.csv + split_engines.csv(fit 엔진만),
#   ../eval/test_predictions.csv·eval_rul.csv·review_alarm.csv·review_hit.csv·review_bands_ci.csv(test 저장 결과만).
#   val 엔진·test 원본·cmapss_test_rul.csv는 읽지 않는다.
# 출력: conditions.csv, figs/*.png, check_samples.csv, check_numbers.csv, web/degradation_table.json, web/check_json.csv
# 실행: python -W ignore -X utf8 simulator.py > simulator_output.txt
import json
import os
import sys

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.ticker  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MODEL, EVAL = os.path.join(ROOT, "model"), os.path.join(ROOT, "eval")
sys.path.insert(0, MODEL)
import common as cm  # noqa: E402
from predict import load_bundle, run_engine  # noqa: E402

FIGS, WEB = os.path.join(HERE, "figs"), os.path.join(HERE, "web")
for d in (FIGS, WEB):
    os.makedirs(d, exist_ok=True)
pd.set_option("display.width", 240)
plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False
# Okabe-Ito
BLUE, ORANGE, GREEN, VERM, SKY, PURPLE, GREY = "#0072B2", "#E69F00", "#009E73", "#D55E00", "#56B4E9", "#CC79A7", "#999999"
FOOT = "합성 데이터(NASA C-MAPSS), 시드 42 모델 하나(HGB·AE). RUL은 125 상한 기준(예측 0~125)."
BIAS = ("실제보다 늦게 예측(예측 > 실제)\n"
        "실제 남은 수명 0~30 구간 +1.79[추정], 31~60 구간 +4.23[확인됨] (test, 125 상한 기준)")  # 0~60 합친 값은 출처 없어 안 씀
BOX = dict(fc="white", ec=GREY, alpha=1.0)  # 김고와 1: 불투명 흰 배경
FS = 9  # 김고와 1: 각주·주석 9pt 이상
PCTS_FIG = [0, 25, 50, 75, 100]
B = {s: load_bundle(s) for s in cm.SUBSETS}
conditions = []
FIGV = {}  # 그림에 실제로 그린 숫자 -> check_numbers.csv 대조용


def model_input(df, s):
    """run_engine 입력 컬럼만: cycle, op_setting_1~3, 서브셋 입력 센서(원본 단위)."""
    return df[["cycle"] + cm.OPS + B[s]["nrm"]["use"]].reset_index(drop=True)


def simulate(df, s):
    return run_engine(model_input(df, s), s, B[s])


def guard(out, fig_name, s, desc):
    """학습 범위 밖 행이 하나라도 있으면 그리지 않고 조건표에 경고만 남김."""
    n = int(out.out_of_range.sum())
    if n:
        conditions.append({"figure": fig_name, "subset": s, "input": desc, "status": f"학습 범위 밖 {n}행 -> 그리지 않음"})
        print(f"  [경고] {fig_name} {s}: 학습 범위 밖 {n}행 -> 그리지 않음")
    return n == 0


def progress_cycle(p, life):
    return int(round(cm.W_LONG + 1 + p / 100 * (life - cm.W_LONG - 1)))  # sim_handoff.py와 같은 정의


def first_cycle(out, col):
    return int(out.cycle[out[col]].min()) if out[col].any() else None


slider = pd.read_csv(os.path.join(MODEL, "sim_slider_degradation.csv"))
tr, _ = cm.load_train()
fit = tr[tr.part == "fit"].copy()
assert set(fit.part) == {"fit"}

# =====================================================================
# (a) 열화 진행도별 전형 엔진: cycle에 따른 RUL 예측 + 재구성 오차·임계값·경보
# =====================================================================
print("=== (a) 전형 엔진 (설명용 예시) ===")
for s in cm.SUBSETS:
    hist = slider[slider.subset == s].sort_values("cycle")
    life = int(hist.cycle.max())
    out = simulate(hist, s)
    name = f"a_전형엔진_{s}.png"
    if not guard(out, name, s, "sim_slider_degradation.csv 전형 엔진 전체 이력"):
        continue
    pc = {p: progress_cycle(p, life) for p in PCTS_FIG}
    FIGV[("a", s, "임계값")] = (float(out.threshold.iloc[0]), None)
    al = first_cycle(out, "alarm")
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 7), sharex=True, gridspec_kw={"height_ratios": [3, 2]})
    truth = np.minimum(life - out.cycle, cm.CAP)
    ax1.plot(out.cycle, out.rul_pred, color=BLUE, lw=2, label="RUL 예측 (모델)", zorder=2)
    ax1.plot(out.cycle, truth, color="black", lw=1.2, ls="--", label="전형 RUL = 수명 중앙값 - cycle (125 상한)", zorder=3)
    for p, c in pc.items():
        r = out[out.cycle == c].iloc[0]
        ax1.plot(c, r.rul_pred, "o", color=VERM, ms=7, zorder=5)
        FIGV[("a", s, f"{p}% (cycle {c}) 예측")] = (float(r.rul_pred), c)
        below = min(life - c, cm.CAP) > r.rul_pred  # 정답선이 점 위에 있으면 라벨을 점 아래로 (김고와 3)
        if p in (50, 75):  # 김고와 재확인 1: 예측선을 가리지 않게 점 오른쪽 위
            xy, ha, va, box = (10, 6), "left", "bottom", dict(boxstyle="square,pad=0.15")
        else:
            xy, ha, va, box = (0, -12 if below else 10), "center", "top" if below else "bottom", {}
        ax1.annotate(f"{p}%\n예측 {r.rul_pred:.0f}", (c, r.rul_pred), textcoords="offset points", xytext=xy,
                     ha=ha, va=va, fontsize=FS, bbox=dict(fc="white", ec="none", alpha=0.85, **box), zorder=6)
    ax1.set_ylabel("남은 수명 RUL (cycle, 125 상한)")
    ax1.set_ylim(-5, 165)
    ax1.legend(loc="lower left", fontsize=FS)
    ax1.set_title(f"{s} 설명용 예시(전형 엔진, 모델 예측) — 수명 중앙값 {life} cycle, 열화 진행도 0%=cycle {pc[0]}, "
                  f"100%=cycle {pc[100]}", fontsize=10)
    ax1.text(0.99, 0.97, BIAS, transform=ax1.transAxes, ha="right", va="top", fontsize=FS, bbox=BOX, zorder=10)
    ax2.plot(out.cycle, out.recon_error, color=GREEN, lw=1.5, label="재구성 오차 (AE)")
    ax2.axhline(out.threshold.iloc[0], color=ORANGE, ls="-.", lw=1.2, label=f"임계값 {out.threshold.iloc[0]:.3f}")
    ax2.axvspan(0, cm.EARLY, color=GREY, alpha=0.15, label="cycle ≤ 30: 경보 판정 안 함")
    if al:
        for ax in (ax1, ax2):
            ax.axvline(al, color=VERM, ls=":", lw=1.5)
        ax2.plot([], [], color=VERM, ls=":", label=f"AE 경보 시작 cycle {al} (3 cycle 연속 초과)")
    else:
        ax2.plot([], [], " ", label="AE 경보 없음 (수명 끝까지 3 cycle 연속 초과 안 됨)")
    ax2.set_xlabel("운전 사이클 cycle")
    ax2.set_ylabel("재구성 오차 (z점수 평균제곱)")
    ax2.legend(loc="upper left", fontsize=FS)
    if s == "FD002":  # 김고와 재확인 2: 범례가 임계값 1.086 선을 가림
        ax2.set_ylim(-0.1, 2.2)
    fig.text(0.01, 0.005, FOOT + "\n전형 엔진 = fit 엔진 RUL별 센서 중앙값(실제 엔진보다 매끈함).", fontsize=FS)
    fig.tight_layout(rect=(0, 0.045, 1, 1))
    fig.savefig(os.path.join(FIGS, name), dpi=130)
    plt.close(fig)
    conditions.append({"figure": name, "subset": s, "input": "sim_slider_degradation.csv 전형 엔진 cycle 1~" + str(life),
                       "condition": "진행도 " + ", ".join(f"{p}%=cycle {c}" for p, c in pc.items())
                       + f"; 운전 조건 {int(hist.op_cond.iloc[0])}",
                       "status": "그림", "note": f"AE 경보 시작 cycle {al}" if al else "AE 경보 없음"})
    print(f"  {s}: life {life}, " + ", ".join(f"{p}%(c{c})={out[out.cycle == c].rul_pred.iloc[0]:.1f}" for p, c in pc.items())
          + f", 경보 cycle {al}")

# =====================================================================
# (b) fit 엔진 실제 이력: 실제 RUL vs 예측, AE 경보 vs 기준 IQR 3x3 경보
# =====================================================================
print("\n=== (b) fit 엔진 실제 이력 (학습에 쓴 엔진, 성능 근거 아님) ===")
rng = np.random.default_rng(cm.SEED)
for s in cm.SUBSETS:
    d = fit[fit.subset == s]
    units = rng.choice(np.sort(d.unit.unique()), size=2, replace=False)
    for u in sorted(int(x) for x in units):
        e = d[d.unit == u].sort_values("cycle").reset_index(drop=True)
        out = simulate(e, s)
        name = f"b_fit엔진_{s}_unit{u}.png"
        if not guard(out, name, s, f"train_prep.csv fit unit {u}"):
            continue
        nrm = B[s]["nrm"]
        h = e.assign(op_cond=cm.add_op_cond(e).op_cond)
        iqr = cm.iqr_flag(h, nrm) & (h.cycle > cm.EARLY)
        base_rul = cm.first_alarm_rul(h, iqr, 3).iloc[0]          # 기준 IQR 3x3 (M10)
        ae_rul = cm.first_alarm_rul(h, out.over_thr.values, B[s]["N"]).iloc[0]
        al = first_cycle(out, "alarm")
        life = int(e.cycle.max())
        assert (al is None and np.isnan(ae_rul)) or life - al == ae_rul  # run_engine 경보 = M9 첫 경보
        bc = None if np.isnan(base_rul) else int(life - base_rul)
        FIGV[("b", f"{s} unit {u}", "AE·기준 경보 cycle·실제 RUL")] = (al, bc, e, iqr.values)
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(13, 7), sharex=True, gridspec_kw={"height_ratios": [3, 2]})
        ax1.plot(e.cycle, e.rul, color=GREY, lw=1, ls=":", label="실제 RUL (상한 없음)")
        ax1.plot(out.cycle, out.rul_pred, color=BLUE, lw=2, label="RUL 예측 (모델)", zorder=2)
        ax1.plot(e.cycle, np.minimum(e.rul, cm.CAP), color="black", lw=1.2, ls="--", label="실제 RUL (125 상한)", zorder=3)
        ax1.set_ylabel("남은 수명 RUL (cycle)")
        ax1.set_title(f"{s} unit {u} (fit 엔진 = 학습에 쓴 엔진, 성능 근거 아님) — 수명 {life} cycle", fontsize=10)
        ax1.text(0.99, 0.97, BIAS, transform=ax1.transAxes, ha="right", va="top", fontsize=FS, bbox=BOX, zorder=10)
        ax2.plot(out.cycle, out.recon_error, color=GREEN, lw=1.2, label="재구성 오차 (AE)")
        ax2.axhline(out.threshold.iloc[0], color=ORANGE, ls="-.", lw=1.2, label=f"임계값 {out.threshold.iloc[0]:.3f}")
        ax2.axvspan(0, cm.EARLY, color=GREY, alpha=0.15, label="cycle ≤ 30: 경보 판정 안 함")
        lines = [(al, VERM, ":", "AE 경보"), (bc, PURPLE, "--", "기준 IQR 3×3 경보")]
        if al is not None and al == bc:  # 같은 cycle이면 선이 겹쳐 AE가 가려짐 -> 한 줄로 (김고와 4)
            lines = [(al, VERM, "-", "AE·기준 IQR 경보(같은 cycle)")]
            # 김고와 재확인 3: 수명 끝 오차 급등 곡선을 가리지 않게 세로선 왼쪽 아래
            ax2.text(al - 2, 0.05, f"AE·기준 IQR 같은 cycle {al}", transform=ax2.get_xaxis_transform(), ha="right", va="bottom",
                     fontsize=FS, color=VERM, bbox=BOX, zorder=10)
        for c, col, ls, lab in lines:
            if c is None:
                ax2.plot([], [], " ", label=f"{lab} 없음")
                continue
            for ax in (ax1, ax2):
                ax.axvline(c, color=col, ls=ls, lw=1.5)
            ax2.plot([], [], color=col, ls=ls, label=f"{lab} cycle {c} (실제 RUL {life - c}{', 상한 없음' if life - c > cm.CAP else ''})")
        ax1.legend(loc="lower left", fontsize=FS)
        ax2.set_yscale("log")  # 김고와 5: 임계값 근처가 바닥에 눌리지 않게, b 8장 같은 방식
        ax2.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}"))  # 10^-1 수학 글꼴 빼기 기호가 깨져서
        ax2.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
        ax2.set_xlabel("운전 사이클 cycle")
        ax2.set_ylabel("재구성 오차 (z점수 평균제곱, 로그 축)")
        ax2.legend(loc="center left", bbox_to_anchor=(1.01, 0.5), fontsize=FS)  # 로그 축은 데이터가 전 높이에 퍼져 범례를 축 밖으로
        fig.text(0.01, 0.005, FOOT + "\n학습에 쓴 fit 엔진이라 성능 근거가 아님(값 확인용).", fontsize=FS)
        fig.tight_layout(rect=(0, 0.045, 1, 1))
        fig.savefig(os.path.join(FIGS, name), dpi=130)
        plt.close(fig)
        conditions.append({"figure": name, "subset": s, "input": f"prep/train_prep.csv fit unit {u} cycle 1~{life}",
                           "condition": f"np.random.default_rng(42).choice(fit units, 2) 서브셋 순서 FD001→004로 이어 뽑음",
                           "status": "그림", "note": f"AE 경보 cycle {al} / 기준 IQR cycle {bc}"})
        print(f"  {s} unit {u}: 수명 {life}, AE 경보 cycle {al}, 기준 경보 cycle {bc}, "
              f"마지막 예측 {out.rul_pred.iloc[-1]:.1f}")

# ---- 학습 범위 밖 입력 차단 시연 (그리지 않음이 맞게 동작하는지)
print("\n=== 학습 범위 밖 입력 차단 시연 ===")
h1 = slider[slider.subset == "FD001"].sort_values("cycle")
guard(simulate(h1.assign(cycle=h1.cycle + 1000), "FD001"), "x_차단시연_cycle+1000", "FD001", "전형 엔진 cycle +1000")
h2 = h1.copy()
h2.loc[h2.index[-1], "sensor_11"] = B["FD001"]["nrm"]["max"].loc[0, "sensor_11"] + 1
guard(simulate(h2, "FD001"), "x_차단시연_s11초과", "FD001", "전형 엔진 마지막 행 sensor_11 = 학습 최대+1 psia")
assert not os.path.exists(os.path.join(FIGS, "x_차단시연_cycle+1000.png"))

# =====================================================================
# (c) test 결과 요약 (eval/test_predictions.csv만 읽음)
# =====================================================================
print("\n=== (c) test 결과 요약 ===")
p = pd.read_csv(os.path.join(EVAL, "test_predictions.csv"))
assert len(p) == 707
er = pd.read_csv(os.path.join(EVAL, "eval_rul.csv")).set_index("subset")
ra = pd.read_csv(os.path.join(EVAL, "review_alarm.csv"))
drop = p.short_obs | p.out_of_range
show = p[~drop]
fig, axes = plt.subplots(2, 4, figsize=(20, 9), sharey=True)
for j, s in enumerate(cm.SUBSETS):
    d, n_all = show[show.subset == s], int((p.subset == s).sum())
    a, b = d[d.rul_true <= cm.CAP], d[d.rul_true > cm.CAP]
    for i, (x, tag, rm) in enumerate([("rul_true_capped", "상한 적용", er.loc[s, "rmse"]),
                                      ("rul_true", "상한 미적용", er.loc[s, "rmse_uncapped"])]):
        ax = axes[i, j]
        xmax = 130 if i == 0 else max(p.rul_true.max(), 130) + 5
        ax.plot([0, cm.CAP], [0, cm.CAP], color="black", lw=1, label="예측 = 실제")
        ax.fill_between([0, cm.CAP], [-20, cm.CAP - 20], [20, cm.CAP + 20], color=GREY, alpha=0.2, label="±20 cycle")
        if i == 1:
            ax.plot([cm.CAP, xmax], [cm.CAP, cm.CAP], color="black", lw=1, ls=":", label="예측 상한 125")
            ax.axvline(cm.CAP, color=VERM, lw=0.8, ls="--", label="정답 125 경계")
        ax.scatter(d[x], d.rul_pred_ridge, s=8, color=GREY, alpha=0.5, label="Ridge(기준 모델)")  # eval_review.py 01 그림과 같은 방식
        ax.scatter(a[x], a.rul_pred, s=12, color=BLUE, alpha=0.7, label="HGB, 정답 ≤ 125")
        ax.scatter(b[x], b.rul_pred, s=18, color=VERM, marker="^", alpha=0.8, label="HGB, 정답 > 125")
        ax.set_xlim(-5, xmax)
        if i == 0:  # 김고와 6: 상한 적용이면 정답 >125가 x=125 한 줄에 겹침
            ax.text(cm.CAP - 2, -20, f"x=125에 {len(b)}대\n(정답 > 125)", ha="right", va="bottom", fontsize=FS, color=VERM,
                    bbox=BOX, zorder=10)
        FIGV[("c1", s, "그림·뺀·x=125")] = (len(d), n_all - len(d), len(b))
        ax.set_title(f"{s} {tag}: RMSE {rm:.2f} ({n_all}대 전체 기준)\n그림 {len(d)}대 (짧은 관측·범위 밖 {n_all - len(d)}대 뺌)",
                     fontsize=9)
        ax.set_xlabel(f"실제 남은 수명 ({tag}, cycle)")
axes[0, 0].set_ylabel("예측 남은 수명 (cycle, 0~125)")
axes[1, 0].set_ylabel("예측 남은 수명 (cycle, 0~125)")
h, lb = axes[1, 0].get_legend_handles_labels()  # 아래 패널에 모든 항목이 있음
fig.legend(h, lb, loc="center right", fontsize=FS, title="4패널 공통")  # 범례가 점을 가려 그림 밖으로
fig.suptitle("test 엔진별 마지막 시점: 실제 vs 예측 (eval/test_predictions.csv). 위: 정답 125 상한 / 아래: 상한 없음. "
             "±20 안 608/707(125 상한 기준), 상한 없이 509/707 [추정, 결과 본 뒤 추가]")
fig.text(0.01, 0.005, FOOT + " " + BIAS.replace("\n", ": "), fontsize=FS)
fig.tight_layout(rect=(0, 0.025, 0.89, 0.96))
fig.savefig(os.path.join(FIGS, "c1_test_실제vs예측.png"), dpi=130)
plt.close(fig)
conditions.append({"figure": "c1_test_실제vs예측.png", "subset": "FD001~004",
                   "input": "eval/test_predictions.csv (test 열람 1회 저장 결과)",
                   "condition": "short_obs 또는 out_of_range 엔진은 점에서 뺌, RMSE는 eval_rul.csv(707대 전체) 값",
                   "status": "그림", "note": f"그림 {len(show)}대 / 뺀 {int(drop.sum())}대"})
print(f"  c1: 그림 {len(show)}대, 뺀 {int(drop.sum())}대 (짧은 관측 {int(p.short_obs.sum())}, 범위 밖 {int(p.out_of_range.sum())})")

# ---- c2 경보: 정답 RUL ≤ 10 미경보 + 울린 엔진 중 이른 경보
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(17, 5.5))
x = np.arange(4)
r = {rule: ra[(ra.rule == rule) & (ra.subset != "전체")].set_index("subset").loc[cm.SUBSETS] for rule in ["AE N=3", "기준 IQR3x3"]}
ax1.bar(x - 0.27, r["AE N=3"]["rul<=10_engines"], 0.27, color=GREY, label="정답 RUL ≤ 10 엔진")
ax1.bar(x, r["AE N=3"]["rul<=10_no_alarm"], 0.27, color=VERM, hatch="//", label="AE 미경보")
ax1.bar(x + 0.27, r["기준 IQR3x3"]["rul<=10_no_alarm"], 0.27, color=PURPLE, hatch="..", label="기준 IQR 3×3 미경보")
for k, s in enumerate(cm.SUBSETS):
    ae_n, n10 = r["AE N=3"].loc[s, "rul<=10_no_alarm"], r["AE N=3"].loc[s, "rul<=10_engines"]
    ax1.text(k, n10 + 0.4, f"AE {ae_n}/{n10} · IQR {r['기준 IQR3x3'].loc[s, 'rul<=10_no_alarm']}/{n10}", ha="center", fontsize=FS)
    for dx, rule in [(-0.2, "AE N=3"), (0.2, "기준 IQR3x3")]:
        n_early = int(r[rule].loc[s, "early"])
        ax2.text(k + dx, r[rule].loc[s, "alarmed"] + 1, f"{n_early}/{r[rule].loc[s, 'alarmed']}"
                 + ("\n해석 보류" if n_early < 10 else ""), ha="center", fontsize=FS)  # 이른 경보 10건 미만 = 공통 정의 표본 부족
ax1.set_title("고장 임박(정답 RUL ≤ 10)인데 잘린 시점까지 경보 없음\n전체: AE 15/49 [추정, 결과 본 뒤 추가], 기준 IQR 0/49", fontsize=10)
ax2.bar(x - 0.2, r["AE N=3"]["alarmed"], 0.4, color=SKY, label="AE 울린 엔진")
ax2.bar(x - 0.2, r["AE N=3"]["early"], 0.4, color=VERM, hatch="//", label="AE 이른 경보(실제 RUL > 125)")
ax2.bar(x + 0.2, r["기준 IQR3x3"]["alarmed"], 0.4, color=ORANGE, label="기준 IQR 울린 엔진")
ax2.bar(x + 0.2, r["기준 IQR3x3"]["early"], 0.4, color=PURPLE, hatch="..", label="기준 IQR 이른 경보")
ax2.set_title("울린 엔진 중 이른 경보(이른 경보 = 경보 시점 실제 RUL > 125), 막대 위 = 이른/울림\n"
              "전체: AE 14/156, 기준 IQR 38/230 (AE가 적은 데는 덜 울린 것도 일부 작용)", fontsize=10)
for ax in (ax1, ax2):
    ax.set_xticks(x, cm.SUBSETS)
    ax.set_xlabel("서브셋")
    ax.set_ylabel("엔진 수 (대)")
    ax.legend(fontsize=FS, loc="upper left")
ax1.set_ylim(0, 26)
ax2.set_ylim(0, 118)
fig.text(0.01, 0.005, FOOT + " " + BIAS.replace("\n", ": ") + "\n출처 eval/review_alarm.csv(test 707대 전체). 짧은 관측 19대는 포함되나 구조상 경보 불가(정답 RUL ≤ 10 엔진 중 0대), "
         "학습 범위 밖 80대도 포함(RUL ≤ 10 중 9대).\n잘린 시점까지 기준, 놓침 전체·리드타임은 측정 불가. "
         "서브셋별 RUL ≤ 10 엔진 30대 미만 → 서브셋별 해석 보류. 오른쪽 \"해석 보류\" = 이른 경보 10건 미만.", fontsize=FS)
fig.tight_layout(rect=(0, 0.1, 1, 1))
fig.savefig(os.path.join(FIGS, "c2_test_경보.png"), dpi=130)
plt.close(fig)
conditions.append({"figure": "c2_test_경보.png", "subset": "FD001~004", "input": "eval/review_alarm.csv",
                   "condition": "AE N=3(run_engine alarm) vs 기준 IQR 3×3, test 잘린 시점까지", "status": "그림", "note": ""})

# =====================================================================
# 대조 1: sim_samples.csv 92행을 시뮬레이터로 다시 돌림
# =====================================================================
print("\n=== 대조 1: sim_samples.csv ===")
sm = pd.read_csv(os.path.join(MODEL, "sim_samples.csv"))
OUTS = ["rul_pred", "recon_error", "threshold", "alarm", "out_of_range"]
rows = []
for _, q in sm.iterrows():
    s, hist = q.subset, slider[slider.subset == q.subset].sort_values("cycle")
    if q.kind == "열화 진행도":
        o = simulate(hist[hist.cycle <= q.cycle], s).iloc[-1]
    elif q.kind == "cycle만":
        c50 = progress_cycle(50, int(hist.cycle.max()))
        base = hist[hist.cycle <= c50]
        o = simulate(base.assign(cycle=base.cycle + (q.cycle - c50)), s).iloc[-1]  # 앞쪽 cycle이 0 이하가 될 수 있음(김꼼꼼 지적 10)
    else:
        u = int(q.setting.split()[1])
        e = fit[(fit.subset == s) & (fit.unit == u)].sort_values("cycle")
        o = simulate(e[e.cycle <= q.cycle], s).iloc[-1]
    row = {"subset": s, "kind": q.kind, "setting": q.setting, "cycle": int(q.cycle)}
    ok = True
    for c in OUTS:
        row[f"{c}_saved"], row[f"{c}_sim"] = q[c], o[c]
        same = bool(q[c] == o[c]) if c in ("alarm", "out_of_range") else bool(np.isclose(q[c], o[c], rtol=0, atol=1e-9))
        ok &= same
    row["match"] = ok
    rows.append(row)
cs = pd.DataFrame(rows)
cs.to_csv(os.path.join(HERE, "check_samples.csv"), index=False)
print(f"  일치 {int(cs.match.sum())} / {len(cs)}, 불일치 {int((~cs.match).sum())}")
print("  kind별 일치:", cs.groupby("kind").match.agg(["sum", "count"]).to_dict("index"))
print("  최대 |rul_pred 차|:", float((cs.rul_pred_saved - cs.rul_pred_sim).abs().max()),
      "/ 최대 |recon_error 차|:", float((cs.recon_error_saved - cs.recon_error_sim).abs().max()))

# =====================================================================
# 대조 2: 그래프에 쓴 숫자 vs README·eval 출력
# =====================================================================
print("\n=== 대조 2: 그래프 숫자 vs README·eval ===")
ae, bs = [ra[(ra.rule == r) & (ra.subset == "전체")].iloc[0] for r in ["AE N=3", "기준 IQR3x3"]]
bci = pd.read_csv(os.path.join(EVAL, "review_bands_ci.csv")).set_index(["subset", "band"])
hit = pd.read_csv(os.path.join(EVAL, "review_hit.csv"))
p["err"] = p.rul_pred - p.rul_true_capped
le10 = p[p.rul_true <= 10]
nums = []


def add(item, fig_name, readme, from_file, recomputed=None, nd=2, note=""):
    vals = [v for v in (from_file, recomputed) if v is not None]
    ok = all(round(float(v), nd) == round(float(readme), nd) for v in vals)
    nums.append({"item": item, "figure": fig_name, "readme": readme, "eval_file": from_file,
                 "recomputed_test_predictions": recomputed, "match": ok, "note": note})


README_RMSE = {"FD001": (11.67, 13.09), "FD002": (13.45, 25.88), "FD003": (12.42, 14.11), "FD004": (14.18, 26.26)}
for s, (rc, ru) in README_RMSE.items():
    d = p[p.subset == s]
    add(f"{s} RMSE 125 상한", "c1", rc, er.loc[s, "rmse"], cm.rmse(d.rul_true_capped, d.rul_pred))
    add(f"{s} RMSE 상한 미적용", "c1", ru, er.loc[s, "rmse_uncapped"], cm.rmse(d.rul_true, d.rul_pred))
add("±20 안 (125 상한) 엔진", "c1", 608, int(hit[hit.subset == "전체"].test_hit_capped_n.iloc[0]), int((p.err.abs() <= 20).sum()), 0)
add("±20 안 (상한 없음) 엔진", "c1", 509, int(hit[hit.subset == "전체"].test_hit_uncapped_n.iloc[0]),
    int(((p.rul_pred - p.rul_true).abs() <= 20).sum()), 0)
add("짧은 관측 엔진 (그림에서 뺌)", "c1", 19, None, int(p.short_obs.sum()), 0)
add("학습 범위 밖 엔진 (그림에서 뺌)", "c1", 80, None, int(p.out_of_range.sum()), 0)
add("AE 울린 엔진", "c2", 156, int(ae.alarmed), int(p.ae_alarm.sum()), 0)
add("기준 IQR 울린 엔진", "c2", 230, int(bs.alarmed), int(p.base_alarm.sum()), 0)
add("AE 이른 경보", "c2", 14, int(ae.early), int((p.ae_early_alarm == 1).sum()), 0)
add("기준 IQR 이른 경보", "c2", 38, int(bs.early), int((p.base_early_alarm == 1).sum()), 0)
add("정답 RUL ≤ 10 엔진", "c2", 49, int(ae["rul<=10_engines"]), len(le10), 0)
add("RUL ≤ 10 AE 미경보", "c2", 15, int(ae["rul<=10_no_alarm"]), int((~le10.ae_alarm).sum()), 0)
add("RUL ≤ 10 기준 미경보", "c2", 0, int(bs["rul<=10_no_alarm"]), int((~le10.base_alarm).sum()), 0)
add("FD002 RUL ≤ 10 AE 미경보", "c2", 10, None, int((~le10[le10.subset == "FD002"].ae_alarm).sum()), 0)
add("FD004 RUL ≤ 10 AE 미경보", "c2", 5, None, int((~le10[le10.subset == "FD004"].ae_alarm).sum()), 0)
add("부호 오차 정답 0~30 (주석)", "a,b,c1,c2", 1.79, bci.loc[("전체", "0~30"), "mean_signed_err"],
    p[p.rul_true <= 30].err.mean())
add("부호 오차 정답 31~60 (주석)", "a,b,c1", 4.23, bci.loc[("전체", "31~60"), "mean_signed_err"],
    p[(p.rul_true > 30) & (p.rul_true <= 60)].err.mean())
for s, life in {"FD001": 199, "FD002": 199, "FD003": 221, "FD004": 230}.items():
    add(f"{s} 수명 중앙값", "a", life, int(slider[slider.subset == s].cycle.max()), None, 0)
for s, hi in {"FD001": 362, "FD002": 378, "FD003": 525, "FD004": 543}.items():
    add(f"{s} cycle 학습 최대", "범위 경고", hi, B[s]["train_range_cycle"][1], None, 0)
# ---- 그림에 그린 서브셋·엔진별 숫자 (김꼼꼼 권장 4)
N_A = "readme=김파고 저장 출력 model/sim_slider_degradation.csv, eval_file=그림 값"
for (fg, s, it), v in FIGV.items():
    if fg == "a" and it == "임계값":
        add(f"{s} 임계값", "a", float(slider[slider.subset == s].threshold.iloc[0]), v[0], None, 6, N_A)
    elif fg == "a":
        add(f"{s} {it}", "a", float(slider[(slider.subset == s) & (slider.cycle == v[1])].rul_pred.iloc[0]), v[0], None, 6, N_A)
for (fg, key, it), v in FIGV.items():
    if fg != "b":
        continue
    al, bc, e, iqr = v
    run = pd.Series(iqr.astype(int)).rolling(3, min_periods=3).sum().values == 3  # predict_test.first_run_cycle과 같은 규칙으로 따로 계산
    bc2 = int(e.cycle.values[np.argmax(run)]) if run.any() else None
    note = "readme=따로 계산(IQR 3연속 직접, e.rul), eval_file=그림 값"
    add(f"{key} 기준 IQR 경보 cycle", "b", bc2, bc, None, 0, note)
    add(f"{key} AE 경보 cycle", "b", al, al, int(e.cycle.max() - cm.first_alarm_rul(e, run_engine(model_input(e, key[:5]), key[:5], B[key[:5]]).over_thr.values, B[key[:5]]["N"]).iloc[0]), 0,
        "recomputed=common.first_alarm_rul")
    for lab, c in [("AE", al), ("기준 IQR", bc)]:
        add(f"{key} {lab} 경보 시점 실제 RUL(상한 없음)", "b", int(e.rul[e.cycle == c].iloc[0]), int(e.cycle.max()) - c, None, 0, note)
KK = {"FD001": (91, 9, 11), "FD002": (213, 46, 44), "FD003": (97, 3, 15), "FD004": (207, 41, 52)}  # 김꼼꼼 대조 값
for s, (n_show, n_drop, n125) in KK.items():
    g = p[p.subset == s]
    keep = ~(g.short_obs | g.out_of_range)
    v = FIGV[("c1", s, "그림·뺀·x=125")]
    add(f"{s} 그림 엔진 수", "c1", n_show, v[0], int(keep.sum()), 0, "readme=김꼼꼼 값, recomputed=test_predictions.csv")
    add(f"{s} 뺀 엔진 수", "c1", n_drop, v[1], int((~keep).sum()), 0, "readme=김꼼꼼 값")
    add(f"{s} x=125 엔진 수(정답>125, 그림 기준)", "c1", n125, v[2], int((keep & (g.rul_true > cm.CAP)).sum()), 0, "readme=김꼼꼼 값")
add("짧은 관측·범위 밖 겹침", "c1", 0, None, int((p.short_obs & p.out_of_range).sum()), 0, "19+80=99")
for s in cm.SUBSETS:
    g, l10 = p[p.subset == s], le10[le10.subset == s]
    for rule, al_c, ea_c in [("AE N=3", "ae_alarm", "ae_early_alarm"), ("기준 IQR3x3", "base_alarm", "base_early_alarm")]:
        row = r[rule].loc[s]
        nt = "readme=eval/review_alarm.csv(그림 값), recomputed=test_predictions.csv"
        add(f"{s} {rule} 울린 엔진", "c2", int(row.alarmed), None, int(g[al_c].sum()), 0, nt)
        add(f"{s} {rule} 이른 경보", "c2", int(row.early), None, int((g[ea_c] == 1).sum()), 0, nt)
        add(f"{s} {rule} RUL<=10 미경보", "c2", int(row["rul<=10_no_alarm"]), None, int((~l10[al_c]).sum()), 0, nt)
    add(f"{s} 정답 RUL<=10 엔진", "c2", int(r["AE N=3"].loc[s, "rul<=10_engines"]), None, len(l10), 0, nt)
cn = pd.DataFrame(nums)
cn.to_csv(os.path.join(HERE, "check_numbers.csv"), index=False)
print(cn.to_string(index=False))
print(f"  일치 {int(cn.match.sum())} / {len(cn)}")

# =====================================================================
# 웹용 표: 서브셋별 열화 진행도 0~100% (1% 단위) -> predict 출력
# =====================================================================
print("\n=== 웹용 표 (sim/web/degradation_table.json) ===")
web = {"meta": {"source": "predict.run_engine(sim_slider_degradation.csv 1~cycle 행) 마지막 행",
                "progress_to_cycle": "cycle = round(31 + p/100 * (수명 중앙값 - 31))",
                "label": "설명용 예시(전형 엔진, 모델 예측)", "cap": cm.CAP, "note": FOOT, "bias_note": BIAS},
       "subsets": {}}
py_rows = []
for s in cm.SUBSETS:
    hist = slider[slider.subset == s].sort_values("cycle")
    life = int(hist.cycle.max())
    lo, hi = B[s]["train_range_cycle"]
    pts = []
    for pct in range(101):
        c = progress_cycle(pct, life)
        o = simulate(hist[hist.cycle <= c], s).iloc[-1]
        pt = {"progress_pct": pct, "cycle": c, "rul_typical": int(life - c), "rul_pred": float(o.rul_pred),
              "recon_error": float(o.recon_error), "threshold": float(o.threshold), "alarm": bool(o.alarm),
              "out_of_range": bool(o.out_of_range)}
        pts.append(pt)
        py_rows.append({"subset": s, **pt})
    web["subsets"][s] = {"life_median": life, "op_cond": int(hist.op_cond.iloc[0]), "train_cycle_range": [int(lo), int(hi)],
                         "points": pts}
jp = os.path.join(WEB, "degradation_table.json")
with open(jp, "w", encoding="utf-8") as f:
    json.dump(web, f, ensure_ascii=False, indent=1)
# 다시 읽어서 파이썬 결과와 대조 (+ 저장된 슬라이더 csv 출력과도 대조)
with open(jp, encoding="utf-8") as f:
    back = json.load(f)
cj = []
for r in py_rows:
    j = back["subsets"][r["subset"]]["points"][r["progress_pct"]]
    sv = slider[(slider.subset == r["subset"]) & (slider.cycle == r["cycle"])].iloc[0]
    row = {"subset": r["subset"], "progress_pct": r["progress_pct"], "cycle": r["cycle"]}
    ok = j["cycle"] == r["cycle"]
    for c in OUTS:
        row[f"{c}_python"], row[f"{c}_json"], row[f"{c}_slider_csv"] = r[c], j[c], sv[c]
        if c in ("alarm", "out_of_range"):
            ok &= (r[c] == j[c] == bool(sv[c]))
        else:
            ok &= (r[c] == j[c]) and bool(np.isclose(r[c], sv[c], rtol=0, atol=1e-9))
    row["match"] = bool(ok)
    cj.append(row)
cj = pd.DataFrame(cj)
cj.to_csv(os.path.join(WEB, "check_json.csv"), index=False)
print(f"  점 {len(cj)}개 (4 서브셋 × 101), 일치 {int(cj.match.sum())}, 불일치 {int((~cj.match).sum())}")
print("  범위 밖 점:", int(cj.out_of_range_json.sum()), "/ 경보 켜진 점(서브셋별):",
      cj.groupby("subset").alarm_json.sum().to_dict(), "/ JSON 크기", os.path.getsize(jp), "bytes")

cd = pd.DataFrame(conditions)
cd.to_csv(os.path.join(HERE, "conditions.csv"), index=False)
print("\n=== 조건 기록 (conditions.csv) ===")
print(cd.to_string(index=False))
assert cs.match.all() and cn.match.all() and cj.match.all(), "대조 불일치 있음"
print("\n시뮬레이터 실행 완료: 대조 3종 모두 일치")
