# =====================================================================
#  val 재측정 (README "val 재측정 조건" V1~V6, 13:57 고정) — val 열람 1회용
# =====================================================================
# 김팀장 결정 G1: EDA 가설을 val 142대로 딱 한 번 다시 잰다. 같은 방향이면 확인됨, 아니면 해석 보류.
# 기준값(z 평균·표준편차, 초기 IQR, 3분위 경계)은 모두 fit에서만 구한다.
# 실행:
#   python -W ignore -X utf8 val_check.py dryrun   -> 코드 점검용. val 대신 fit을 넣는다(val 안 읽음, 열람 아님)
#   python -W ignore -X utf8 val_check.py val > val_check_output.txt   -> val 열람 1회. 다시 돌리면 README에 횟수·이유 기록
# test 정답(cmapss_test_rul.csv)은 열지 않는다.
import sys

import numpy as np
import pandas as pd

import eda_common as ec

pd.set_option("display.width", 220)
pd.set_option("display.max_columns", 40)
MODE = sys.argv[1] if len(sys.argv) > 1 else "dryrun"
assert MODE in ("dryrun", "val")

tr, SENSORS = ec.load()
fit = tr[tr.part == "fit"].copy()
other = tr[tr.part == "val"].copy() if MODE == "val" else fit.copy()
print(f"MODE={MODE} / fit 엔진 {fit.groupby(['subset', 'unit']).ngroups} / 비교 대상 엔진 "
      f"{other.groupby(['subset', 'unit']).ngroups} (dryrun이면 fit 자신)")
print("비교 대상 엔진 수:", other.groupby("subset").unit.nunique().to_dict())
st = ec.fit_stats(fit, SENSORS)
fz, oz = ec.with_z(fit, st), ec.with_z(other, st)
res = []


def title(s):
    print("\n" + "=" * 70 + "\n" + s + "\n" + "=" * 70)


title("V1 (H1) 행 AUC: s2·s3·s4·s11·s17, 같은 방향 = AUC > 0.5")
a_f, a_o = ec.auc_table(fz), ec.auc_table(oz)
print(pd.concat({"fit": a_f, MODE: a_o}, axis=1).round(3).to_string())
res.append(("H1", bool((a_o > 0.5).all().all()), f"{MODE} AUC 최소 {a_o.min().min():.3f}, 최대 {a_o.max().max():.3f}"))

title("V2 (H2) s11·s4 (상,상) 비율/기준선 > 2 (fit 3분위 경계)")
edges = ec.tertile_edges(fz)
t_f, t_o = ec.top_top(fz, edges), ec.top_top(oz, edges)
print("fit:\n", t_f.round(3).to_string())
print(f"{MODE}:\n", t_o.round(3).to_string())
res.append(("H2", bool((t_o["상상/기준선"] > 2).all()), f"{MODE} 상상/기준선 {t_o['상상/기준선'].round(2).tolist()}"))

title("V3 (H3+H4) 마지막 10 cycle 평균 z 음수 비율 -> 분류 일치")
w_f, w_o = ec.two_way_table(fz), ec.two_way_table(oz)
m = w_f.merge(w_o, on=["subset", "sensor"], suffixes=(" fit", f" {MODE}"))
m["일치"] = m["분류 fit"] == m[f"분류 {MODE}"]
print(m.round(3).to_string(index=False))
res.append(("H3", bool(m["일치"].all()), f"불일치 {m.loc[~m['일치'], ['subset', 'sensor']].values.tolist()}"))

title("V4 (H5 대체) 엔진 단위 열화 시작 RUL (k=1, 창 10): 부호 비교")
o_f, o_o = ec.onset_rul(fz), ec.onset_rul(oz)
med_f, med_o = o_f.groupby("subset").onset_rul.median(), o_o.groupby("subset").onset_rul.median()
print(pd.DataFrame({"fit 중앙값": med_f, f"{MODE} 중앙값": med_o,
                    f"{MODE} 엔진": o_o.groupby("subset").size(), f"{MODE} 못찾음": o_o.onset_rul.isna().groupby(o_o.subset).sum()}).to_string())
d_f = med_f[["FD003", "FD004"]].mean() - med_f[["FD001", "FD002"]].mean()
d_o = med_o[["FD003", "FD004"]].mean() - med_o[["FD001", "FD002"]].mean()
print(f"(FD003·004) - (FD001·002): fit {d_f:.1f}, {MODE} {d_o:.1f}")
res.append(("H5(V4)", bool(np.sign(d_f) == np.sign(d_o)), f"fit {d_f:.1f} / {MODE} {d_o:.1f}"))

title("V5 (H6) FD002·FD004 s11: 조건 합친 Spearman 원값 vs z")
p_f, p_o = ec.pooled_rho(fit, fz), ec.pooled_rho(other, oz)
print(pd.concat({"fit": p_f, MODE: p_o}, axis=1).round(3).to_string())
res.append(("H6(V5)", bool((p_o["rho z"].abs() > p_o["rho 원값"].abs()).all()),
            f"{MODE} |rho z| {p_o['rho z'].abs().round(3).tolist()} vs |rho 원값| {p_o['rho 원값'].abs().round(3).tolist()}"))

title("V6 (H9) 첫 경보 RUL 중앙값 (초기 IQR은 fit, 3개+ 3 cycle 연속): <=100 쪽 일치")
lo, hi = ec.early_iqr(fz, SENSORS)
al_f = ec.first_alarm(fz, ec.out_count(fz, lo, hi, st["use"]).sum(axis=1))
al_o = ec.first_alarm(oz, ec.out_count(oz, lo, hi, st["use"]).sum(axis=1))
mf, mo = al_f.groupby("subset").alarm_rul.median(), al_o.groupby("subset").alarm_rul.median()
print(pd.DataFrame({"fit 중앙값": mf, f"{MODE} 중앙값": mo, f"{MODE} 엔진": al_o.groupby("subset").size(),
                    f"{MODE} 못찾음": al_o.alarm_rul.isna().groupby(al_o.subset).sum()}).to_string())
res.append(("H9(V6)", bool(((mf <= 100) == (mo <= 100)).all()), f"{MODE} 중앙값 {mo.tolist()}"))

title("판정 요약")
for h, ok, note in res:
    print(f"  {h}: {'같은 방향 -> 확인됨' if ok else '다름 -> 해석 보류'} ({note})")
if MODE == "dryrun":
    print("\n(dryrun: fit 자신과 비교했으므로 전부 같은 방향이 정상. 판정으로 쓰지 않는다)")
