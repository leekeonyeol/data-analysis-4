# =====================================================================
#  평가: 저장 모델(fit만 학습) 그대로 test 1회 열람 -> 예측·판정·조건 저장
# =====================================================================
# 결정 근거: ../README.md 평가 결정 기록 E1~E5 (R14·R16·Q8·Q10 그대로).
# 실행:
#   python -W ignore -X utf8 evaluate.py dryrun   -> test 정답 안 읽음. val 구간을 같은 코드로 다시 계산해
#                                                    final_val.csv·val_ae_flags.csv 와 assert 대조(코드 경로 확인)
#   python -W ignore -X utf8 evaluate.py test     -> test 정답 열람(1번). 출력 파일이 하나라도 있으면 멈춘다
# 출력(test): test_output.txt(전체 출력·조건·재현 기록), test_summary.csv, test_predictions.csv, test_ae_flags.csv
import hashlib
import os
import platform
import subprocess
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.join(os.path.dirname(HERE), "model")
sys.path.insert(0, MODEL)

from common import (FIT_END, LOT_COLS, POINTS, PREP, PURGE, REP, ROOT, SEED, VAL_END, act, features, label, load,
                    mae, n_out, persistence, recon_error, run_flag)
from cv import ridge
from cv_followup import zs
from final import block_boot
from predict import load_bundles
from sklearn.dummy import DummyRegressor

MISS_MAX = 0.001   # P5
TAG = "_run2"   # test 2회차(김팀장 승인 2026-12-14). 1회차 test_output.txt 는 기록용 보존
OUTS = [f"test_output{TAG}.txt", f"test_summary{TAG}.csv", f"test_predictions{TAG}.csv", f"test_ae_flags{TAG}.csv"]
mode = sys.argv[1] if len(sys.argv) > 1 else "dryrun"
assert mode in ("dryrun", "test"), mode

if mode == "test":
    there = [f for f in OUTS if os.path.exists(os.path.join(HERE, f))]
    if there:
        sys.exit(f"멈춤: {there} 가 이미 있다. test 재열람은 README에 횟수·이유를 적고 김팀장 승인 뒤에만.")
    _log = open(os.path.join(HERE, OUTS[0]), "w", encoding="utf-8")
else:
    _log = None


def out(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    if _log:
        _log.write(s + "\n")
        _log.flush()


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


# ---- 데이터: fit+val(전처리 결과) + test 입력 (+ test 정답은 test 모드에서만)
fv, main_in, _ = load()
pts, aeb = load_bundles()
assert all(b["inputs"] == main_in for b in pts.values()) and aeb["inputs"] == main_in
te = pd.read_csv(os.path.join(PREP, "test_inputs.csv"))
te["lot"] = (pd.read_csv(os.path.join(ROOT, "liveline.csv"), usecols=LOT_COLS)
             .iloc[VAL_END:].astype(str).agg("|".join, axis=1).values)          # 입력값만
assert te.t.iloc[0] == VAL_END and len(te) == 2818
ACT = [act(k) for k in POINTS]
if mode == "test":
    lab = pd.read_csv(os.path.join(PREP, "test_labels_locked.csv"))           # <- test 정답 열람(1번)
    assert (lab.t.values == te.t.values).all()
    raw = lab[ACT].apply(pd.to_numeric, errors="raise")
    out("[test] test 정답 열람 2회차(1회차는 코드 오류로 성능 미계산). P5 누락 처리 칸(지점별 0 / −0.1 ≤ v < 0 / v < −0.1 / 0 < v ≤ 0.001 / 빈칸):")
    for k, c in zip(POINTS, ACT):
        v = raw[c]
        out(f"  지점 {k}: {int((v == 0).sum())} / {int(((v < 0) & (v >= -0.1)).sum())} / {int((v < -0.1).sum())}"
            f" / {int(((v > 0) & (v <= MISS_MAX)).sum())} / {int(v.isna().sum())}")
    te[ACT] = raw.mask(raw <= MISS_MAX).values                                 # P5
else:
    te[ACT] = np.nan
    out("[dryrun] test 정답 안 읽음. val 구간 재계산 -> final_val.csv·val_ae_flags.csv 대조")

keep = ["t", "sp_zero", "lot"] + main_in + ACT
df = pd.concat([fv[keep], te[keep]], ignore_index=True)
assert (df.t.values == np.arange(len(df))).all()
if mode == "test":
    data = df
    ev = (data.t >= VAL_END + PURGE).to_numpy()                                # E2: purge 360
else:
    data = df.iloc[:VAL_END]                                                   # final.py val 과 같은 끝
    ev = (fv.val_eval == 1).to_numpy()
tr_df = df.iloc[:FIT_END]

X = features(data, main_in)
Xtr = features(tr_df, main_in)
lo, hi = aeb["train_lo"], aeb["train_hi"]
nout = n_out(data[ev], main_in, lo, hi)
lot_seen = data.loc[ev, "lot"].isin(pts[REP]["lots_seen"])
out(f"평가 행(라벨 유효 전) {int(ev.sum())} (t {int(data.t[ev].min())}~{int(data.t[ev].max())})"
    f" / 범위 밖 입력 ≥ 1 행 {int((nout >= 1).sum())} / 로트 본 적 없음 행 {int((~lot_seen).sum())}")

rows, preds = [], []
for k in POINTS:
    b = pts[k]
    assert list(X.columns) == b["features"]
    ytr = label(tr_df, k)
    ok_tr = ytr.notna()
    yev = label(data, k)[ev]
    ok = yev.notna().to_numpy()
    if not ok.any():   # test 1회차: 지점 1 평가 행 0(누락) -> 평가 불가로 남기고 다음 지점
        out(f"지점 {k}: 평가 행 0 -> 평가 불가(해석 보류)")
        rows.append({"point": k, "n_rows": 0})
        continue
    Xev = X[ev][ok]
    P = {"persist": persistence(data, k, ytr[ok_tr].mean())[ev][ok].to_numpy(),
         "dummy": DummyRegressor().fit(Xtr[ok_tr], ytr[ok_tr]).predict(Xev),
         "ridge": ridge().fit(Xtr[ok_tr], ytr[ok_tr]).predict(Xev),
         "hgb": b["model"].predict(Xev)}                                       # E1: 저장 모델 그대로
    assert abs(ytr[ok_tr].mean() - b["label_mean"]) < 1e-9
    y = yev[ok].to_numpy()
    t = data.t[ev][ok].to_numpy()
    r = {"point": k, "n_rows": int(ok.sum()), **{f"mae_{n}": mae(y, p) for n, p in P.items()}}
    r["skill_hgb"] = 1 - r["mae_hgb"] / r["mae_persist"]
    ci, nb = block_boot(np.abs(y - P["hgb"]), np.abs(y - P["persist"]), t)
    r["diff_hgb_persist"] = r["mae_hgb"] - r["mae_persist"]
    r["diff_ci_lo"], r["diff_ci_hi"], r["n_blocks"] = ci[0], ci[1], nb
    g_out, g_new = (nout[ok] >= 1).to_numpy(), (~lot_seen[ok]).to_numpy()
    for gname, gm in [("in", ~g_out), ("out", g_out), ("lot_seen", ~g_new), ("lot_new", g_new)]:
        r[f"n_{gname}"] = int(gm.sum())
        r[f"mae_hgb_{gname}"] = mae(y[gm], P["hgb"][gm]) if gm.sum() else np.nan
        r[f"mae_persist_{gname}"] = mae(y[gm], P["persist"][gm]) if gm.sum() else np.nan
    rows.append(r)
    preds.append(pd.DataFrame({"t": t, "point": k, "y": y, **P, "n_out": nout[ok].to_numpy(),
                               "lot_seen": lot_seen[ok].to_numpy()}))
res = pd.DataFrame(rows)

# ---- AE·단순 규칙 표시(저장 임계값, 10초 연속, fit 시작부터 이어서 셈)
err = recon_error(aeb["ae"], zs(data[main_in], aeb["mu"], aeb["sd"]))
nall = n_out(data, main_in, lo, hi).to_numpy()
ae_flag, rule_flag = run_flag(err > aeb["threshold"], aeb["run"]), run_flag(nall >= 1)
flags = pd.DataFrame({"t": data.t[ev], "recon_error": err[ev], "ae_flag": ae_flag[ev], "n_out": nall[ev],
                      "rule_flag": rule_flag[ev]})

if mode == "dryrun":
    v = pd.read_csv(os.path.join(MODEL, "final_val.csv"))
    cols = ["n_rows", "mae_persist", "mae_dummy", "mae_ridge", "mae_hgb", "diff_ci_lo", "diff_ci_hi", "n_blocks",
            "n_in", "n_out", "n_lot_seen", "n_lot_new"]
    assert (v.point.values == res.point.values).all()
    for c in cols:
        assert np.allclose(v[c].values, res[c].values, atol=1e-9), c
    vf = pd.read_csv(os.path.join(MODEL, "val_ae_flags.csv"))
    assert (vf.t.values == flags.t.values).all() and np.allclose(vf.recon_error, flags.recon_error, atol=1e-9)
    assert (vf.ae_flag.values == flags.ae_flag.values).all() and (vf.rule_flag.values == flags.rule_flag.values).all()
    out("dryrun 통과: val 구간 MAE·구간·Q8 행 수·AE 표시가 final_val.csv·val_ae_flags.csv 와 같다(오차 < 1e-9)")
    sys.exit(0)

# ---- test 결과
pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 60)
out("\n지점별 MAE (mm) — 60초 뒤, test")
out(res[["point", "n_rows", "mae_persist", "mae_dummy", "mae_ridge", "mae_hgb", "skill_hgb", "diff_hgb_persist",
         "diff_ci_lo", "diff_ci_hi", "n_blocks"]].round(4).to_string(index=False))
out("\n나눠 보기 (Q8)")
out(res[["point", "n_in", "mae_hgb_in", "mae_persist_in", "n_out", "mae_hgb_out", "mae_persist_out", "n_lot_seen",
         "mae_hgb_lot_seen", "mae_persist_lot_seen", "n_lot_new", "mae_hgb_lot_new", "mae_persist_lot_new"]]
    .round(4).to_string(index=False))
rep = res.set_index("point").loc[REP]
pa = rep.mae_hgb <= 0.9 * rep.mae_persist and rep.mae_hgb < rep.mae_ridge
out(f"\nR14(가) 대표 지점 0: HGB {rep.mae_hgb:.4f} / 유지×0.9 {0.9 * rep.mae_persist:.4f} / Ridge {rep.mae_ridge:.4f}"
    f" -> {'통과' if pa else '미달'}")
for nm, sub in [("9개", res), ("지점 1 제외 8개", res[res.point != 1])]:
    sk = sub.skill_hgb
    if sk.isna().any():
        out(f"R14(나) 라인 {nm}: 평가 행 0 지점 {sub.point[sk.isna()].tolist()} 포함 -> 계산 불가(해석 보류)")
        continue
    okk = sk.mean() >= 0.10 and (sk > 0).sum() > len(sk) / 2
    out(f"R14(나) 라인 {nm}: 기술점수 평균 {sk.mean():.3f}, > 0 지점 {(sk > 0).sum()}/{len(sk)} -> {'통과' if okk else '미달'}")

v = pd.read_csv(os.path.join(MODEL, "final_val.csv")).set_index("point")
cmp_ = pd.DataFrame({"val_skill": v.skill_hgb, "test_skill": res.set_index("point").skill_hgb,
                     "val_diff": v.diff_hgb_persist, "test_diff": res.set_index("point").diff_hgb_persist})
cmp_["same_dir"] = (np.sign(cmp_.val_diff) == np.sign(cmp_.test_diff)).where(cmp_.test_diff.notna())
out("\nval vs test (기술점수, HGB − 유지 MAE)")
out(cmp_.round(4).to_string())

out(f"\nAE 표시(저장 임계값 {aeb['threshold']:.4f}, 10초 연속) — test 평가 행 {flags.ae_flag.mean():.4f}")
out(f"단순 규칙(학습 min~max 밖 입력 ≥ 1, 10초 연속) — test 평가 행 {flags.rule_flag.mean():.4f}")
out(f"AE 임계값 초과(1초) test 평가 행 {np.mean(err[ev] > aeb['threshold']):.4f}"
    f" / 범위 밖 입력 수 중앙값 {np.median(nall[ev]):.0f}개(36개 중), 최소 {nall[ev].min()} 최대 {nall[ev].max()}")
fa, fr = flags.ae_flag.to_numpy(), flags.rule_flag.to_numpy()
out(f"둘 다 {np.mean(fa & fr):.4f}, AE만 {np.mean(fa & ~fr):.4f}, 규칙만 {np.mean(~fa & fr):.4f}, 둘 다 아님 {np.mean(~fa & ~fr):.4f}")

# ---- 조건·재현 기록(공통 정의: test 예측과 같은 파일에)
out("\n조건")
out(f"  모델: HGB(저장 번들, fit 8,452행 학습, 재학습 없음 E1), Ridge(alpha 1, 표준화)·Dummy(평균)는 fit에서 다시 맞춤, SEED {SEED}")
out(f"  지점별 설정: " + ", ".join(f"{k}: lr{pts[k]['lr']}·leaf{pts[k]['leaf']}" for k in POINTS))
out(f"  기준: R14(가) HGB ≤ 0.9×유지 & < Ridge, (나) 기술점수 평균 ≥ 0.10 & 지점 과반 > 0. 부트스트랩 300초 블록·1,000회·SEED 42")
out(f"  라벨: P5(≤ {MISS_MAX}mm 누락) → sp_zero → 누락 앞뒤 5초 → t+60. 평가 행 t ≥ {VAL_END + PURGE}")
out(f"  입력 컬럼 {len(main_in)}개(× 현재·60초·300초 평균 = {len(main_in) * 3}피처): " + " | ".join(main_in))
out("\n재현 기록")
import joblib, scipy, sklearn
out(f"  파이썬 {platform.python_version()}, scikit-learn {sklearn.__version__}, numpy {np.__version__},"
    f" pandas {pd.__version__}, scipy {scipy.__version__}, joblib {joblib.__version__}")
for p in [os.path.join(ROOT, "liveline.csv"), os.path.join(PREP, "fitval_prep.csv"), os.path.join(PREP, "events_r1.csv"),
          os.path.join(PREP, "test_inputs.csv"), os.path.join(PREP, "test_labels_locked.csv")] + \
         [os.path.join(MODEL, "models", f"point{k}.joblib") for k in POINTS] + [os.path.join(MODEL, "models", "ae.joblib")]:
    out(f"  SHA-256 {os.path.relpath(p, ROOT)}: {sha(p)}")
g = lambda *a: subprocess.run(["git", "--no-optional-locks", *a], cwd=ROOT, capture_output=True, text=True,
                              encoding="utf-8").stdout.strip()
out(f"  git {g('rev-parse', 'HEAD')}, 커밋 안 된 변경: {'있음' if g('status', '--short') else '없음'}")

res.to_csv(os.path.join(HERE, OUTS[1]), index=False)
pd.concat(preds).to_csv(os.path.join(HERE, OUTS[2]), index=False)
flags.to_csv(os.path.join(HERE, OUTS[3]), index=False)
out("저장: " + ", ".join(OUTS))
_log.close()
