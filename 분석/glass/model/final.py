# =====================================================================
#  최종 학습(fit 전체) + val 1회 확인 + 모델 저장
# =====================================================================
# 결정 근거: ../README.md B0, Q1~Q12. 설정은 cv.py 결과(cv_choice.json)를 그대로 쓴다(여기서 다시 고르지 않음).
# 실행:
#   python -W ignore -X utf8 final.py dryrun   -> 코드 점검. 블록 1~4 학습, 블록 5를 가짜 검증(val 안 읽음, 모델 저장 안 함)
#   python -W ignore -X utf8 final.py val > final_output.txt   -> val 열람(모델링 1회). 다시 돌리면 README에 횟수·이유
# test(test_inputs.csv·test_labels_locked.csv)는 읽지 않는다.
import json
import os
import sys

import joblib
import numpy as np
import pandas as pd
from sklearn.dummy import DummyRegressor

from common import (HERE, POINTS, REP, SEED, FIT_END, ar_features, features, folds, label, load, mae, make_ae,
                    n_out, persistence, recon_error, run_flag)
from cv import hgb, ridge
from cv_followup import ae_scale, zs   # Q10′: 표준편차 하한 1e-6, z ±10 자르기

BLOCK, N_BOOT = 300, 1000   # R16


def block_boot(err_a, err_b, t, seed=SEED):
    """300초 블록 단위 재표본으로 mean(|e_a|) - mean(|e_b|) 의 95% 구간."""
    blk = (np.asarray(t) // BLOCK)
    ub = np.unique(blk)
    idx = {b: np.where(blk == b)[0] for b in ub}
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(N_BOOT):
        pick = np.concatenate([idx[b] for b in rng.choice(ub, len(ub), replace=True)])
        out.append(err_a[pick].mean() - err_b[pick].mean())
    return np.percentile(out, [2.5, 97.5]), len(ub)


def main(mode):
    fv, main_in, all_in = load()
    ch = json.load(open(os.path.join(HERE, "cv_choice.json"), encoding="utf-8"))
    if mode == "dryrun":
        _, a, b, c = folds()[-1]
        tr_df = fv.iloc[:FIT_END]
        tr_mask = tr_df.t < a
        ev_mask = (fv.t >= b) & (fv.t < c)
        print("[dryrun] 블록 1~4 학습, 블록 5 가짜 검증. val 안 읽음")
    else:
        tr_df = fv.iloc[:FIT_END]
        tr_mask = tr_df.t >= 0
        ev_mask = fv.val_eval == 1
        fv = fv.copy()              # val 열람
        print("[val] fit 전체 학습, val(purge 360 뒤) 1회 확인")
    data = fv if mode == "val" else fv.iloc[:FIT_END]
    ev_mask = ev_mask[:len(data)]
    Xtr_main, Xtr_all = features(tr_df, main_in)[tr_mask], features(tr_df, all_in)[tr_mask]
    Xev_main, Xev_all = features(data, main_in)[ev_mask], features(data, all_in)[ev_mask]
    cur_tr = tr_df.loc[tr_mask, main_in]
    lo, hi = cur_tr.min(), cur_tr.max()
    lots_seen = set(tr_df.loc[tr_mask, "lot"])
    nout = n_out(data[ev_mask], main_in, lo, hi)
    lot_seen = data.loc[ev_mask, "lot"].isin(lots_seen)
    print(f"평가 행 {int(ev_mask.sum())} / 범위 밖 입력 ≥ 1 행 {int((nout >= 1).sum())} / 로트 본 적 없음 행 {int((~lot_seen).sum())}")

    rows, preds, bundles = [], [], {}
    for k in POINTS:
        ytr = label(tr_df, k)[tr_mask]
        yev = label(data, k)[ev_mask]
        ok_tr, ok = ytr.notna(), yev.notna()
        lr, leaf = ch["hgb"][str(k)]["lr"], ch["hgb"][str(k)]["leaf"]
        m = hgb(lr, leaf).fit(Xtr_main[ok_tr], ytr[ok_tr])
        P = {"persist": persistence(data, k, ytr[ok_tr].mean())[ev_mask][ok].to_numpy(),
             "dummy": DummyRegressor().fit(Xtr_main[ok_tr], ytr[ok_tr]).predict(Xev_main[ok]),
             "ridge": ridge().fit(Xtr_main[ok_tr], ytr[ok_tr]).predict(Xev_main[ok]),
             "hgb": m.predict(Xev_main[ok]),
             "hgb+env": hgb(lr, leaf).fit(Xtr_all[ok_tr], ytr[ok_tr]).predict(Xev_all[ok])}
        Xar_tr = pd.concat([Xtr_main, ar_features(tr_df, k)[tr_mask]], axis=1)
        Xar_ev = pd.concat([Xev_main, ar_features(data, k)[ev_mask]], axis=1)
        P["hgb+ar"] = hgb(lr, leaf).fit(Xar_tr[ok_tr], ytr[ok_tr]).predict(Xar_ev[ok])
        y = yev[ok].to_numpy()
        t = data.loc[ev_mask, "t"][ok].to_numpy()
        r = {"point": k, "n_rows": int(ok.sum()), **{f"mae_{n}": mae(y, p) for n, p in P.items()}}
        r["skill_hgb"] = 1 - r["mae_hgb"] / r["mae_persist"]
        ci, nb = block_boot(np.abs(y - P["hgb"]), np.abs(y - P["persist"]), t)
        r["diff_hgb_persist"] = r["mae_hgb"] - r["mae_persist"]
        r["diff_ci_lo"], r["diff_ci_hi"], r["n_blocks"] = ci[0], ci[1], nb
        # Q8 나눠 보기
        g_out = (nout[ok] >= 1).to_numpy()
        g_new = (~lot_seen[ok]).to_numpy()
        for gname, gm in [("in", ~g_out), ("out", g_out), ("lot_seen", ~g_new), ("lot_new", g_new)]:
            r[f"n_{gname}"] = int(gm.sum())
            r[f"mae_hgb_{gname}"] = mae(y[gm], P["hgb"][gm]) if gm.sum() else np.nan
            r[f"mae_persist_{gname}"] = mae(y[gm], P["persist"][gm]) if gm.sum() else np.nan
        rows.append(r)
        preds.append(pd.DataFrame({"t": t, "point": k, "y": y, **{n: p for n, p in P.items()},
                                   "n_out": nout[ok].to_numpy(), "lot_seen": lot_seen[ok].to_numpy()}))
        bundles[k] = {"model": m, "features": list(Xtr_main.columns), "inputs": main_in, "lr": lr, "leaf": leaf,
                      "train_lo": lo, "train_hi": hi, "lots_seen": lots_seen, "label_mean": float(ytr[ok_tr].mean()),
                      "y_range": (float(ytr[ok_tr].min()), float(ytr[ok_tr].max()))}
    res = pd.DataFrame(rows)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 60)
    print("\n지점별 MAE (mm) — 60초 뒤")
    print(res[["point", "n_rows", "mae_persist", "mae_dummy", "mae_ridge", "mae_hgb", "mae_hgb+env", "mae_hgb+ar",
               "skill_hgb", "diff_hgb_persist", "diff_ci_lo", "diff_ci_hi", "n_blocks"]].round(4).to_string(index=False))
    print("\n나눠 보기 (Q8)")
    print(res[["point", "n_in", "mae_hgb_in", "mae_persist_in", "n_out", "mae_hgb_out", "mae_persist_out",
               "n_lot_seen", "mae_hgb_lot_seen", "mae_persist_lot_seen", "n_lot_new", "mae_hgb_lot_new",
               "mae_persist_lot_new"]].round(4).to_string(index=False))
    rep = res.set_index("point").loc[REP]
    pa = rep.mae_hgb <= 0.9 * rep.mae_persist and rep.mae_hgb < rep.mae_ridge
    print(f"\nR14(가) 대표 지점 0: HGB {rep.mae_hgb:.4f} / 유지×0.9 {0.9 * rep.mae_persist:.4f} / Ridge {rep.mae_ridge:.4f}"
          f" -> {'통과' if pa else '미달'}")
    for nm, sub in [("9개", res), ("지점 1 제외 8개", res[res.point != 1])]:
        sk = sub.skill_hgb
        ok = sk.mean() >= 0.10 and (sk > 0).sum() > len(sk) / 2
        print(f"R14(나) 라인 {nm}: 기술점수 평균 {sk.mean():.3f}, > 0 지점 {(sk > 0).sum()}/{len(sk)} -> {'통과' if ok else '미달'}")

    # ---- 오토인코더·단순 규칙 표시 (Q10)
    cur = tr_df[main_in]
    mu, sd = ae_scale(cur[tr_mask])
    norm_rows = (tr_mask & (tr_df.a4_normal == 1)).to_numpy()
    Ztr = zs(cur, mu, sd)
    ae = make_ae().fit(Ztr[norm_rows], Ztr[norm_rows])
    err = recon_error(ae, zs(data[main_in], mu, sd))
    # Q10′: 임계값 = 학습 행 a4_normal 재구성 오차 99퍼센타일(표본 안). cv_choice.json 의 ae_threshold(옛 6e27)는 쓰지 않는다.
    thr = float(np.percentile(err[:len(tr_df)][norm_rows], 99))
    assert np.isfinite(thr) and 0 < thr < 100, thr
    nall = n_out(data, main_in, lo, hi).to_numpy()
    ae_flag, rule_flag = run_flag(err > thr), run_flag(nall >= 1)
    em = ev_mask.to_numpy()
    trm = np.r_[tr_mask.to_numpy(), np.zeros(len(data) - len(tr_df), bool)]
    print(f"\nAE 표시(임계값 {thr:.4f}, 10초 연속) — 학습 행(표본 안) {ae_flag[trm].mean():.4f} / 평가 행 {ae_flag[em].mean():.4f}")
    print(f"단순 규칙(학습 min~max 밖 입력 ≥ 1, 10초 연속) — 학습 행 {rule_flag[trm].mean():.4f} / 평가 행 {rule_flag[em].mean():.4f}")
    print(f"AE 임계값 초과(1초) — 학습 a4_normal 행 {np.mean(err[:len(tr_df)][norm_rows] > thr):.4f}"
          f" / 평가 행 범위 밖 입력 수 중앙값 {np.median(nall[em]):.0f}개(36개 중)")
    print(f"평가 행 AE·규칙 둘 다 {np.mean(ae_flag[em] & rule_flag[em]):.4f}, AE만 {np.mean(ae_flag[em] & ~rule_flag[em]):.4f},"
          f" 규칙만 {np.mean(~ae_flag[em] & rule_flag[em]):.4f}")
    flags = pd.DataFrame({"t": data.t[em], "recon_error": err[em], "ae_flag": ae_flag[em], "n_out": nall[em], "rule_flag": rule_flag[em]})

    if mode == "val":
        res.to_csv(os.path.join(HERE, "final_val.csv"), index=False)
        pd.concat(preds).to_csv(os.path.join(HERE, "val_predictions.csv"), index=False)
        flags.to_csv(os.path.join(HERE, "val_ae_flags.csv"), index=False)
        os.makedirs(os.path.join(HERE, "models"), exist_ok=True)
        for k, bnd in bundles.items():
            joblib.dump(bnd, os.path.join(HERE, "models", f"point{k}.joblib"))
        joblib.dump({"ae": ae, "mu": mu, "sd": sd, "threshold": thr, "inputs": main_in, "run": 10,
                     "train_lo": lo, "train_hi": hi}, os.path.join(HERE, "models", "ae.joblib"))
        print("저장: final_val.csv, val_predictions.csv, val_ae_flags.csv, models/point*.joblib, models/ae.joblib")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "dryrun")
