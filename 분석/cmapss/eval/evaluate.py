# =====================================================================
#  평가 3단계: test_predictions.csv만 읽어 지표·부트스트랩·판정·오류 분석
# =====================================================================
# 결정 근거: ../README.md K3·K8-수정·결정 기록 (평가) T1~T7 (test 열람 전)
# 읽는 파일: test_predictions.csv(열람 1회 결과), ../model/final_rul_val.csv·k5_rul_band.csv(val 저장 결과, 새 열람 아님)
# 실행: python -W ignore -X utf8 evaluate.py > eval_output.txt   (인자로 다른 예측 파일 경로를 주면 그 파일로 점검)
import os
import sys

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "model"))
import common as cm  # noqa: E402

pd.set_option("display.width", 240)
pd.set_option("display.max_columns", 40)
PRED = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "test_predictions.csv")
OUT = os.path.dirname(os.path.abspath(PRED))
B, SEED, TOL, BIG = 1000, cm.SEED, 20, 30
p = pd.read_csv(PRED)
assert len(p) == 707 and p.groupby("subset").size().to_dict() == {"FD001": 100, "FD002": 259, "FD003": 100, "FD004": 248}
y, yu = p.rul_true_capped, p.rul_true
p["err"] = p.rul_pred - y


def metr(d, col="rul_pred"):
    return {"rmse": cm.rmse(d.rul_true_capped, d[col]), "rmse_uncapped": cm.rmse(d.rul_true, d[col]),
            "nasa": cm.nasa_score(d.rul_true_capped, d[col])}


def boot(d, fn, seed=SEED):
    """엔진 단위 재표본(엔진당 1행) -> fn 값 분포의 2.5·97.5 퍼센타일."""
    rng = np.random.default_rng(seed)
    v = np.array([fn(d.iloc[rng.integers(0, len(d), len(d))]) for _ in range(B)])
    return np.percentile(v, 2.5), np.percentile(v, 97.5)


def small(n, events=None):
    return n < 30 or (events is not None and events < 10)


# ---------------- (A) RUL 주 지표 + 기준 모델 + 판정(T3) ----------------
rows = []
for s, d in list(p.groupby("subset")) + [("전체", p)]:
    m, md, mr = metr(d), metr(d, "rul_pred_dummy"), metr(d, "rul_pred_ridge")
    ci = boot(d, lambda x: cm.rmse(x.rul_true_capped, x.rul_pred))
    ciu = boot(d, lambda x: cm.rmse(x.rul_true, x.rul_pred))
    cin = boot(d, lambda x: cm.nasa_score(x.rul_true_capped, x.rul_pred))
    cid = boot(d, lambda x: cm.rmse(x.rul_true_capped, x.rul_pred) - cm.rmse(x.rul_true_capped, x.rul_pred_ridge))
    line = 0.7 * md["rmse"]
    r = {"subset": s, "engines": len(d), "rmse": m["rmse"], "rmse_ci_lo": ci[0], "rmse_ci_hi": ci[1],
         "rmse_uncapped": m["rmse_uncapped"], "unc_ci_lo": ciu[0], "unc_ci_hi": ciu[1],
         "nasa": m["nasa"], "nasa_ci_lo": cin[0], "nasa_ci_hi": cin[1],
         "dummy_rmse": md["rmse"], "line_0.7dummy": line, "ridge_rmse": mr["rmse"], "ridge_nasa": mr["nasa"],
         "diff_vs_ridge": m["rmse"] - mr["rmse"], "diff_ci_lo": cid[0], "diff_ci_hi": cid[1],
         "within_20": float((d.err.abs() <= TOL).mean())}
    if s != "전체":
        ok = m["rmse"] <= line and m["rmse"] < mr["rmse"]
        cross = ci[1] > line or cid[1] >= 0
        r["verdict"] = ("통과(구간이 합격선에 걸침)" if cross else "통과") if ok else "미달"
    rows.append(r)
rul = pd.DataFrame(rows)
overall = rul.set_index("subset").loc["전체", "rmse"]
rul["group_worse_than_overall"] = (rul.rmse_ci_lo > overall) & (rul.subset != "전체")  # 낮을수록 좋음 -> 하한 > 전체
print("=== (A) RUL test (엔진별 마지막 시점, 정답 상한 125 = rmse, 예측 0~125 클립, 부트스트랩 엔진 단위 1,000회 SEED 42) ===")
print(rul.round(3).T.to_string())
rul.to_csv(os.path.join(OUT, "eval_rul.csv"), index=False)

# ---------------- 별도 줄 (T4): 짧은 관측 19대, 학습 범위 밖 엔진 ----------------
sep = []
for name, mask in [("짧은 관측(obs_len<=32)", p.short_obs), ("학습 범위 밖(out_of_range)", p.out_of_range),
                   ("둘 다 아님", ~p.short_obs & ~p.out_of_range)]:
    for s, d in list(p[mask].groupby("subset")) + [("전체", p[mask])]:
        if len(d):
            sep.append({"group": name, "subset": s, "engines": len(d), **metr(d), "mean_signed_err": d.err.mean(),
                        "해석보류": small(len(d))})
sep = pd.DataFrame(sep)
print("\n=== 별도 줄 (주 지표에는 포함) ===")
print(sep.round(2).to_string(index=False))
sep.to_csv(os.path.join(OUT, "eval_separate.csv"), index=False)

# ---------------- (B) 경보: 이른 경보율만 (T5) ----------------
al = []
for s, d in list(p.groupby("subset")) + [("전체", p)]:
    e = d[~d.short_obs]
    for m in ["ae", "base"]:
        k = int(e[f"{m}_early_alarm"].sum())
        r = {"subset": s, "rule": "AE N=3" if m == "ae" else "기준 IQR3x3", "engines": len(d),
             "excluded_short": int(d.short_obs.sum()), "denominator": len(e), "alarmed": int(e[f"{m}_alarm"].sum()),
             "early_alarms": k, "early_rate": k / len(e), "miss": "측정 불가", "lead_time": "측정 불가"}
        if small(len(e), k):
            r["ci"] = "해석 보류(이른 경보 10건 미만)" if k < 10 else "해석 보류"
        else:
            lo, hi = boot(e, lambda x: x[f"{m}_early_alarm"].mean())
            r["ci"] = f"{lo:.3f}~{hi:.3f}"
        al.append(r)
al = pd.DataFrame(al)
print("\n=== (B) 경보 test: 이른 경보율(경보 시점 실제 RUL > 125)만, 짧은 관측 엔진은 분모 제외 ===")
print(al.round(3).to_string(index=False))
al.to_csv(os.path.join(OUT, "eval_alarm.csv"), index=False)

# ---------------- 오류 분석 (T6) ----------------
p["rul_band"] = pd.cut(p.rul_true, [-1, 30, 60, 125, np.inf], labels=["0~30", "31~60", "61~125", ">125"])
p["len_band"] = pd.cut(p.obs_len, [0, 32, 100, 200, np.inf], labels=["<=32", "33~100", "101~200", ">200"])
bands = []
for kind in ["rul_band", "len_band"]:
    for (s, b), d in p.groupby(["subset", kind], observed=False):
        bands.append({"kind": kind, "subset": s, "band": b, "engines": len(d),
                      "rmse": cm.rmse(d.rul_true_capped, d.rul_pred) if len(d) else np.nan,
                      "mean_signed_err": d.err.mean() if len(d) else np.nan, "해석보류": small(len(d))})
    for b, d in p.groupby(kind, observed=False):
        bands.append({"kind": kind, "subset": "전체", "band": b, "engines": len(d),
                      "rmse": cm.rmse(d.rul_true_capped, d.rul_pred) if len(d) else np.nan,
                      "mean_signed_err": d.err.mean() if len(d) else np.nan, "해석보류": small(len(d))})
bands = pd.DataFrame(bands)
print("\n=== 구간별 오차 (RMSE는 상한 정답, 부호 오차 + = 늦은 예측) ===")
print(bands.round(2).to_string(index=False))
bands.to_csv(os.path.join(OUT, "eval_bands.csv"), index=False)

big = p[p.err.abs() > BIG].assign(direction=lambda x: np.where(x.err > 0, "늦은(과대)", "이른(과소)"))
print(f"\n=== 크게 틀린 엔진 |예측 - 상한 정답| > {BIG}: {len(big)}대 / 707 ===")
print(big.groupby(["subset", "direction"]).size().unstack(fill_value=0).to_string())
cmp = pd.DataFrame({"크게 틀림": [big.rul_true.median(), big.obs_len.median(), big.out_of_range.mean(),
                                big.short_obs.mean(), (big.rul_true > cm.CAP).mean(), big.last_recon_error.median()],
                    "나머지": [p.drop(big.index).rul_true.median(), p.drop(big.index).obs_len.median(),
                            p.drop(big.index).out_of_range.mean(), p.drop(big.index).short_obs.mean(),
                            (p.drop(big.index).rul_true > cm.CAP).mean(), p.drop(big.index).last_recon_error.median()]},
                   index=["정답 RUL 중앙값", "관측 길이 중앙값", "학습 범위 밖 비율", "짧은 관측 비율", "정답 >125 비율",
                          "마지막 재구성 오차 중앙값"])
print(cmp.round(3).to_string())
print("\n크게 틀린 엔진의 정답 RUL 구간:", big.rul_band.value_counts().sort_index().to_dict())
big.to_csv(os.path.join(OUT, "eval_big_errors.csv"), index=False)

# ---------------- val 대비 (저장 결과) ----------------
fv = pd.read_csv(os.path.join(os.path.dirname(HERE), "model", "final_rul_val.csv"))
v42 = fv[fv.model.str.endswith("@42")].set_index("subset")
kb = pd.read_csv(os.path.join(os.path.dirname(HERE), "model", "k5_rul_band.csv"))
vb = kb.pivot(index="subset", columns="band", values="share")
tb = p.groupby("subset").rul_band.value_counts(normalize=True).unstack()
print("\n=== val(시드 42, 엔진 x 5컷) vs test(엔진별 마지막 시점) ===")
print(pd.DataFrame({"val_rmse": v42.rmse, "test_rmse": rul.set_index("subset").rmse.drop("전체"),
                    "val_unc": v42.rmse_uncapped, "test_unc": rul.set_index("subset").rmse_uncapped.drop("전체"),
                    "val_>125_share": vb["125+"], "test_>125_share": tb[">125"],
                    "val_61~125_share": vb["61~125"], "test_61~125_share": tb["61~125"]}).round(3).to_string())

# ---------------- 현장 말 (T7) ----------------
print(f"\n=== 현장 말: 엔진 100대 중 남은 수명(상한 125)을 ±{TOL} cycle 안으로 예측한 대수 ===")
for s, d in list(p.groupby("subset")) + [("전체", p)]:
    print(f"  {s}: {100 * (d.err.abs() <= TOL).mean():.0f}대 (n={len(d)})")
print("\n외부 사례(github_refs.md, README 주장·재현 아님, 정답 상한 적용 RMSE): FD001·003 약 12~16, FD002·004 약 13~16")

# ---------------- 그림 ----------------
os.makedirs(os.path.join(OUT, "figs"), exist_ok=True)
plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False
fig, axes = plt.subplots(1, 4, figsize=(16, 4.2), sharex=True, sharey=True)
for ax, (s, d) in zip(axes, p.groupby("subset")):
    n = d[~d.out_of_range]
    o = d[d.out_of_range]
    ax.scatter(n.rul_true_capped, n.rul_pred, s=12, color="#0072B2", alpha=0.6, label="범위 안")
    ax.scatter(o.rul_true_capped, o.rul_pred, s=20, color="#D55E00", marker="x", label="학습 범위 밖")
    ax.plot([0, 125], [0, 125], color="black", lw=1)
    ax.fill_between([0, 125], [-TOL, 125 - TOL], [TOL, 125 + TOL], color="grey", alpha=0.15, label=f"±{TOL}")
    r = rul.set_index("subset").loc[s]
    ax.set_title(f"{s} (n={len(d)}) RMSE {r.rmse:.1f}")
    ax.set_xlabel("실제 남은 수명 (상한 125, cycle)")
axes[0].set_ylabel("예측 남은 수명 (cycle)")
axes[0].legend(loc="upper left", fontsize=8)
fig.suptitle("test 엔진별 마지막 시점: 실제 vs 예측 (모델 HGB 시드 42)")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "figs", "01_test_실제_vs_예측.png"), dpi=130)
print("\n그림:", os.path.join(OUT, "figs", "01_test_실제_vs_예측.png"))
