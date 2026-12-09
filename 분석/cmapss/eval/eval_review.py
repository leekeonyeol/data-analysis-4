# =====================================================================
#  평가 비판(04_eval_ttajim) 반영 — 저장 파일만 읽음. 모든 지표 = "결과를 본 뒤 추가"(등급 추정 이하)
# =====================================================================
# 읽는 파일: test_predictions.csv(test 열람 1회 결과), ../model/k_fitcv_cut_preds.csv(fit CV 겹 밖 예측, test 아님),
#   ../model/final_ae_val.csv(val 저장 결과). test 원본·val 원본은 읽지 않는다.
# 출력: eval_review_output.txt(콘솔), review_alarm.csv, review_hit.csv, review_bands_ci.csv, review_oor.csv,
#   figs/01_test_실제_vs_예측.png (옛 그림은 figs_v1/ 보존)
# 실행: python -W ignore -X utf8 eval_review.py > eval_review_output.txt
import datetime
import os
import sys

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.join(os.path.dirname(HERE), "model")
sys.path.insert(0, MODEL)
import common as cm  # noqa: E402

pd.set_option("display.width", 240)
B, SEED, TOL = 1000, cm.SEED, 20
print("실행 시각:", datetime.datetime.now().isoformat(timespec="seconds"), "(test 열람 15:10:34 뒤, 결과를 본 뒤 추가)")
p = pd.read_csv(os.path.join(HERE, "test_predictions.csv"))
assert len(p) == 707
p["err"] = p.rul_pred - p.rul_true_capped
SUBS = list(p.groupby("subset")) + [("전체", p)]


def boot_ci(d, fn):
    rng = np.random.default_rng(SEED)
    v = np.array([fn(d.iloc[rng.integers(0, len(d), len(d))]) for _ in range(B)])
    return np.percentile(v, 2.5), np.percentile(v, 97.5)


# ---------------- 1번: 경보 ----------------
rows = []
for s, d in SUBS:
    e = d[~d.short_obs]
    for m, name in [("ae", "AE N=3"), ("base", "기준 IQR3x3")]:
        al = e[f"{m}_alarm"]
        k = int(e[f"{m}_early_alarm"].sum())
        r30, r10 = d[d.rul_true <= 30], d[d.rul_true <= 10]
        rows.append({"subset": s, "rule": name, "alarmed": int(al.sum()), "early": k,
                     "early_per_alarmed": k / al.sum() if al.sum() else np.nan,
                     "rul<=30_engines": len(r30), "rul<=30_no_alarm": int((~r30[f"{m}_alarm"]).sum()),
                     "rul<=10_engines": len(r10), "rul<=10_no_alarm": int((~r10[f"{m}_alarm"]).sum())})
al = pd.DataFrame(rows)
al["rul<=30_no_alarm_rate"] = al["rul<=30_no_alarm"] / al["rul<=30_engines"]
al["rul<=10_no_alarm_rate"] = al["rul<=10_no_alarm"] / al["rul<=10_engines"]
print("\n=== 1번 경보 보강 (결과를 본 뒤 추가, 시드 42 AE 하나) ===")
print(al.round(3).to_string(index=False))
al.to_csv(os.path.join(HERE, "review_alarm.csv"), index=False)
m10 = p[(p.rul_true <= 10) & ~p.ae_alarm]
print(f"\n정답 RUL<=10인데 AE 미경보 {len(m10)}대: 그중 기준 규칙은 울림 {int(m10.base_alarm.sum())}대, "
      f"마지막 재구성 오차 > 임계값 {int((m10.last_recon_error > m10.ae_threshold).sum())}대")
print(m10[["subset", "unit", "obs_len", "rul_true", "rul_pred", "last_recon_error", "ae_threshold", "base_alarm"]]
      .round(3).to_string(index=False))
v = pd.read_csv(os.path.join(MODEL, "final_ae_val.csv"))
print("\nAE 임계값(val 저장 결과, 시드 42/43/44):",
      v[v.model.str.startswith("AE")].groupby("subset").thr.apply(lambda x: [round(t, 3) for t in x]).to_dict())

# ---------------- 2번: ±20 적중 ----------------
hit = []
cp = pd.read_csv(os.path.join(MODEL, "k_fitcv_cut_preds.csv"))  # fit CV 겹 밖 (test 아님)
cp["pred"] = np.minimum(cp.p_hgb, cm.CAP)  # predict.py와 같게 125 클립
cp["hit_c"] = (cp.pred - np.minimum(cp.rul_true, cm.CAP)).abs() <= TOL
cp["hit_u"] = (cp.pred - cp.rul_true).abs() <= TOL
first = cp.groupby(["subset", "unit"]).head(1)  # 엔진 단위: 엔진마다 첫 컷 1개(엔진 567대를 한 번씩)
for s in cm.SUBSETS + ["전체"]:
    c = cp if s == "전체" else cp[cp.subset == s]
    f = first if s == "전체" else first[first.subset == s]
    t = p if s == "전체" else p[p.subset == s]
    h_c = (t.err.abs() <= TOL)
    h_u = ((t.rul_pred - t.rul_true).abs() <= TOL)
    big = t.rul_true > cm.CAP
    hit.append({"subset": s,
                "cv_cuts": len(c), "cv_cut_hit_capped": c.hit_c.mean(), "cv_cut_hit_uncapped": c.hit_u.mean(),
                "cv_engines(first cut)": len(f), "cv_eng_hit_capped": f.hit_c.mean(), "cv_eng_hit_uncapped": f.hit_u.mean(),
                "test_engines": len(t), "test_hit_capped": h_c.mean(), "test_hit_uncapped": h_u.mean(),
                "test_hit_capped_n": int(h_c.sum()), "test_hit_uncapped_n": int(h_u.sum()),
                "test_gt125": int(big.sum()), "gt125_hit_capped": int(h_c[big].sum()), "gt125_hit_uncapped": int(h_u[big].sum()),
                "le125": int((~big).sum()), "le125_hit": int(h_c[~big].sum())})
hit = pd.DataFrame(hit)
print("\n=== 2번 ±20 적중 (CV = fit 겹 밖 HGB 예측을 125로 자름, 엔진 단위 = 엔진마다 첫 컷 1개) ===")
print(hit.round(3).T.to_string())
hit.to_csv(os.path.join(HERE, "review_hit.csv"), index=False)

# ---------------- 3번: 짧은 관측·학습 범위 밖 ----------------
sh = p[p.short_obs]
print(f"\n=== 3번 짧은 관측 {len(sh)}대: 정답 >125 {int((sh.rul_true > cm.CAP).sum())}대, "
      f"예측 {sh.rul_pred.min():.1f}~{sh.rul_pred.max():.1f}, 상한 미적용 RMSE {cm.rmse(sh.rul_true, sh.rul_pred):.2f} ===")
o = p[p.out_of_range]
print(f"\n학습 범위 밖 {len(o)}대: n_oor_rows 분포", o.n_oor_rows.value_counts().sort_index().to_dict())
print("  n_oor_rows 상위:", o.nlargest(3, "n_oor_rows")[["subset", "unit", "n_oor_rows", "obs_len"]].to_dict("records"))
p["len_band"] = pd.cut(p.obs_len, [0, 32, 100, 200, np.inf], labels=["<=32", "33~100", "101~200", ">200"])
oor = (p.groupby(["len_band", "out_of_range"], observed=False)
       .apply(lambda d: pd.Series({"engines": len(d), "rmse": cm.rmse(d.rul_true_capped, d.rul_pred) if len(d) else np.nan,
                                   "rmse_uncapped": cm.rmse(d.rul_true, d.rul_pred) if len(d) else np.nan}))
       .reset_index())
oor["해석보류"] = oor.engines < 30
print("관측 길이 구간 x 학습 범위 밖:")
print(oor.round(2).to_string(index=False))
oor.to_csv(os.path.join(HERE, "review_oor.csv"), index=False)

# ---------------- 4번: 구간별 부호 오차 구간 + 예측 <=30인데 실제가 더 짧은 엔진 ----------------
p["rul_band"] = pd.cut(p.rul_true, [-1, 30, 60, 125, np.inf], labels=["0~30", "31~60", "61~125", ">125"])
bc = []
for s, d in list(p.groupby("subset")) + [("전체", p)]:  # rul_band를 붙인 뒤 다시 나눔
    for b, g in d.groupby("rul_band", observed=False):
        lo, hi = boot_ci(g, lambda x: x.err.mean()) if len(g) else (np.nan, np.nan)
        bc.append({"subset": s, "band": b, "engines": len(g), "mean_signed_err": g.err.mean(), "ci_lo": lo, "ci_hi": hi,
                   "해석보류": len(g) < 30})
bc = pd.DataFrame(bc)
print("\n=== 4번 구간별 평균 부호 오차(예측 - 상한 정답, + = 늦은 예측) + 엔진 단위 부트스트랩 1,000회 SEED 42 ===")
print(bc.round(2).to_string(index=False))
bc.to_csv(os.path.join(HERE, "review_bands_ci.csv"), index=False)
lp = p[p.rul_pred <= 30]
late = lp[lp.rul_true < lp.rul_pred]
print(f"\n예측 <= 30 엔진 {len(lp)}대 중 실제 RUL < 예측(늦은 예측) {len(late)}대, 그중 5 cycle 넘게 늦음 "
      f"{int((late.rul_pred - late.rul_true > 5).sum())}대, 10 넘게 {int((late.rul_pred - late.rul_true > 10).sum())}대")
print("  서브셋별 (예측<=30 / 늦음):", {s: (int((d.rul_pred <= 30).sum()), int(((d.rul_pred <= 30) & (d.rul_true < d.rul_pred)).sum()))
                                  for s, d in p.groupby("subset")})

# ---------------- 5번: 그림 다시 그리기 ----------------
plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False
fig, axes = plt.subplots(1, 4, figsize=(17, 4.6), sharey=True)
for ax, (s, d) in zip(axes, p.groupby("subset")):
    xmax = max(d.rul_true.max(), 130) + 5
    ax.plot([0, cm.CAP, xmax], [0, cm.CAP, cm.CAP], color="black", lw=1, label="정답(상한 125)")
    ax.plot([0, xmax], [0, xmax], color="black", lw=1, ls=":", label="정답(상한 없음)")
    ax.scatter(d.rul_true, d.rul_pred_ridge, s=8, color="#999999", alpha=0.5, label="Ridge(기준 모델)")
    a, b = d[d.rul_true <= cm.CAP], d[d.rul_true > cm.CAP]
    ax.scatter(a.rul_true, a.rul_pred, s=12, color="#0072B2", alpha=0.7, label="HGB, 정답 ≤125")
    ax.scatter(b.rul_true, b.rul_pred, s=16, color="#D55E00", marker="^", alpha=0.8, label="HGB, 정답 >125 (실제 값 위치)")
    ax.axvline(cm.CAP, color="#D55E00", lw=0.8, ls="--")
    ax.set_title(f"{s} (n={len(d)})\nRMSE 상한 {cm.rmse(d.rul_true_capped, d.rul_pred):.1f} / 미적용 "
                 f"{cm.rmse(d.rul_true, d.rul_pred):.1f} / Ridge {cm.rmse(d.rul_true_capped, d.rul_pred_ridge):.1f}", fontsize=10)
    ax.set_xlabel("실제 남은 수명 (상한 없음, cycle)")
axes[0].set_ylabel("예측 남은 수명 (cycle, 최대 125)")
axes[0].legend(loc="upper left", fontsize=7)
fig.suptitle("test 엔진별 마지막 시점: 실제 vs 예측 (HGB 시드 42, 합성 데이터). 예측은 125를 넘지 못함")
fig.tight_layout()
out = os.path.join(HERE, "figs", "01_test_실제_vs_예측.png")
fig.savefig(out, dpi=130)
print("\n그림:", out)
