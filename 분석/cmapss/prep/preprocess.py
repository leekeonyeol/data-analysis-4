# =====================================================================
#  C-MAPSS 전처리: 점검 -> 운전 조건 번호 -> 상수 센서 제거 -> RUL 라벨(train)
# =====================================================================
# 입력: ../cmapss_train.csv, ../cmapss_test.csv  (전처리 전 기준 데이터, 읽기만 함)
#       ../cmapss_test_rul.csv(test 정답)는 이 단계에서 열지 않는다.
# 출력: train_prep.csv, test_prep.csv (정답 없음)
# 기준(상수·조건 번호)은 train에서만 정하고 test에는 같은 처리만 적용한다.
# 결정 근거는 ../README.md "결정 기록" D1~D10 (D3·D8은 김따짐 비판 반영 사후 수정).
# v1(표준편차 기준 D3) 실행 출력은 prep_log_v1.txt 에 기록용 보존.
# 출력 추가: split_engines.csv (D7 엔진 분할, 모델링에서 그대로 씀)
# 실행: python -X utf8 preprocess.py > prep_log.txt
import os

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
SUBSETS = ["FD001", "FD002", "FD003", "FD004"]
OPS = ["op_setting_1", "op_setting_2", "op_setting_3"]
SENSORS = [f"sensor_{i}" for i in range(1, 22)]
OP_ROUND = {"op_setting_1": 0, "op_setting_2": 2, "op_setting_3": 0}  # D2
NEAR_FAIL = 30  # D5: 튀는 값 쏠림 비교용 임시 구분(모델 라벨 아님)
IQR_K = 1.5
SEED = 42  # D7
KEY = ["subset", "op_cond"]
pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 40)
pd.set_option("display.max_rows", 200)

# 논문 Table 2 (Saxena et al. 2008) 순서 = sensor_1~21 이라고 가정. 데이터 파일엔 이름·단위가 없다.
SENSOR_INFO = ["T2 °R", "T24 °R", "T30 °R", "T50 °R", "P2 psia", "P15 psia", "P30 psia",
               "Nf rpm", "Nc rpm", "epr -", "Ps30 psia", "phi pps/psi", "NRf rpm", "NRc rpm",
               "BPR -", "farB -", "htBleed -", "Nf_dmd rpm", "PCNfR_dmd rpm", "W31 lbm/s", "W32 lbm/s"]


def title(s):
    print("\n" + "=" * 70 + "\n" + s + "\n" + "=" * 70)


def decimals(col):
    # 원본 표기의 최대 소수 자릿수 -> 기록 최소 단위
    return int(col.str.extract(r"\.(\d+)$")[0].str.len().fillna(0).max())


raw_tr = pd.read_csv(os.path.join(SRC, "cmapss_train.csv"), dtype=str)
raw_te = pd.read_csv(os.path.join(SRC, "cmapss_test.csv"), dtype=str)

# #####################################################################
title("1. 처리 전 점검 (train / test)")
# #####################################################################
step = {c: 10.0 ** -decimals(raw_tr[c]) for c in SENSORS}
frames = {}
for name, raw in [("train", raw_tr), ("test", raw_te)]:
    print(f"\n[{name}] 행 {len(raw)} / 컬럼 {raw.shape[1]}")
    print("  subset 표기:", sorted(raw.subset.unique()))
    df = raw.copy()
    bad = {}
    for c in df.columns.drop("subset"):
        num = pd.to_numeric(df[c], errors="coerce")
        bad[c] = int((num.isna() & df[c].notna()).sum())  # "1,200"·"-" 같은 문자 숫자
        df[c] = num
    print("  숫자로 안 읽히는 칸:", sum(bad.values()))
    df[["unit", "cycle"]] = df[["unit", "cycle"]].astype(int)
    print("  결측 칸:", int(df.isna().sum().sum()), "/ 완전 중복 행:", int(df.duplicated().sum()),
          "/ (subset,unit,cycle) 키 중복:", int(df.duplicated(["subset", "unit", "cycle"]).sum()))
    g = df.groupby(["subset", "unit"]).cycle
    gap = int(((g.max() - g.min() + 1) != g.count()).sum() + (g.min() != 1).sum())
    print("  cycle이 1부터 끊김 없이 이어지지 않는 엔진:", gap)
    frames[name] = df
tr, te = frames["train"], frames["test"]

print("\n센서 이름·단위(논문 Table 2 순서 가정)와 원본 표기 최소 단위:")
print(pd.DataFrame({"이름 단위": SENSOR_INFO, "최소 단위": [step[c] for c in SENSORS]}, index=SENSORS))

# #####################################################################
title("2. 운전 조건 번호 op_cond (D2: 반올림 조합, train 조합만 번호)")
# #####################################################################
def op_key(df):
    r = df[OPS].round(OP_ROUND) + 0.0  # +0.0: -0.0 을 0.0 으로
    return list(zip(r.op_setting_1, r.op_setting_2, r.op_setting_3))


combos = sorted(set(op_key(tr)))
cond_id = {k: i for i, k in enumerate(combos)}
for i, k in enumerate(combos):
    print(f"  op_cond {i}: (op1, op2, op3) = {k}")
tr["op_cond"] = [cond_id[k] for k in op_key(tr)]
te_keys = op_key(te)
unseen = set(te_keys) - set(combos)
print("test에서 train에 없는 조합:", unseen if unseen else "없음")
assert not unseen
te["op_cond"] = [cond_id[k] for k in te_keys]
# 반올림 경계 근처 값이 없는지(조건 사이가 멀리 떨어졌는지): 조합 중심에서 최대 거리
for name, df in [("train", tr), ("test", te)]:
    cen = df.groupby("op_cond")[OPS].transform("median")
    print(f"  [{name}] 조건 중심(중앙값)에서 최대 거리:", (df[OPS] - cen).abs().max().round(4).to_dict())
print("\n서브셋 x op_cond 행 수 (train):")
print(pd.crosstab(tr.subset, tr.op_cond))
print("\n서브셋 x op_cond 행 수 (test):")
print(pd.crosstab(te.subset, te.op_cond))

# #####################################################################
title("3. 서브셋별 분포 (train)")
# #####################################################################
life = tr.groupby(["subset", "unit"]).cycle.max()
print("엔진 수명(마지막 cycle) 서브셋별:")
print(life.groupby("subset").describe()[["count", "min", "25%", "50%", "75%", "max"]])
print("\ntest 엔진 관측 길이(잘린 시점 cycle) 서브셋별:")
print(te.groupby(["subset", "unit"]).cycle.max().groupby("subset").describe()[["count", "min", "50%", "max"]])
print("\n센서 평균 서브셋별 (train):")
print(tr.groupby("subset")[SENSORS].mean().T.round(3))

# #####################################################################
title("4. 상수 센서 판정 (D3 사후 수정: 모든 (subset, op_cond) 묶음에서 고유값 1개면 제거)")
# #####################################################################
# v1 기준(묶음내 std < 최소 단위)은 한 칸씩 움직이는 센서(10·16)를 구조적으로 지워서 바꿨다(README D3).
def const_cols(df):
    nu = df.groupby(KEY)[SENSORS].nunique()
    return [c for c in SENSORS if (nu[c] == 1).all()]


grp_std = tr.groupby(KEY)[SENSORS].std(ddof=0)
grp_nuniq = tr.groupby(KEY)[SENSORS].nunique()
tab = pd.DataFrame({
    "최소 단위": [step[c] for c in SENSORS],
    "묶음내 고유값 최대": grp_nuniq.max().values,
    "고유값 2개+ 묶음 수": (grp_nuniq > 1).sum().values,
    "묶음내 std 최대": grp_std.max().values,
    "v1 기준 해당": [bool((grp_std[c] < step[c]).all()) for c in SENSORS],
}, index=SENSORS)
DROP = const_cols(tr)
tab["제거"] = tab.index.isin(DROP)
print(f"묶음 수: {len(grp_std)}")
print(tab.to_string(float_format=lambda v: f"{v:.6g}"))
KEEP = [c for c in SENSORS if c not in DROP]
print("\n제거 센서:", DROP)
print("남는 센서:", KEEP)
print("v1 기준(std < 최소 단위)이었으면 추가로 지워졌을 센서:", [c for c in KEEP if tab.loc[c, "v1 기준 해당"]])

# D7 엔진 분할(모델링에서 split_engines.csv 그대로 씀) -> 학습용(fit) 엔진만으로 D3 재판정
eng = tr[["subset", "unit"]].drop_duplicates().reset_index(drop=True)
fit_e, val_e = train_test_split(eng, test_size=0.2, stratify=eng.subset, random_state=SEED)
split = pd.concat([fit_e.assign(part="fit"), val_e.assign(part="val")]).sort_values(["subset", "unit"])
assert not split.duplicated(["subset", "unit"]).any() and len(split) == len(eng)
print("\nD7 분할(엔진 수):")
print(split.groupby(["subset", "part"]).size().unstack())
fit = tr.merge(fit_e, on=["subset", "unit"])
fit_drop = const_cols(fit)
print("D3 재판정(학습용 엔진만):", fit_drop, "-> 같음" if fit_drop == DROP else "-> 다름")
print("D10 서브셋별 모델에서 뺄 센서(학습용 엔진, 그 서브셋 묶음 전부에서 고유값 1개):")
for s_ in SUBSETS:
    print(f"  {s_}: {const_cols(fit[fit.subset == s_])}")

# #####################################################################
title("5. RUL 라벨 (D6: 마지막 cycle - 현재 cycle, train만, 상한 없음)")
# #####################################################################
tr["rul"] = tr.groupby(["subset", "unit"]).cycle.transform("max") - tr.cycle
print(tr.rul.describe().round(1).to_dict())
print("rul == 0 행 수(= 고장 시점):", int((tr.rul == 0).sum()), "/ 엔진 수:", len(life))

# #####################################################################
title("6. 이상값 (D5: 지우지 않고 세기만)")
# #####################################################################
for name, df in [("train", tr), ("test", te)]:
    print(f"[{name}] 물리적 불가능: 센서 <= 0 칸 {int((df[SENSORS] <= 0).sum().sum())}, "
          f"cycle < 1 행 {int((df.cycle < 1).sum())}")
q1 = tr.groupby(["subset", "op_cond"])[KEEP].transform(lambda x: x.quantile(0.25))
q3 = tr.groupby(["subset", "op_cond"])[KEEP].transform(lambda x: x.quantile(0.75))
iqr = q3 - q1
out = (tr[KEEP] < q1 - IQR_K * iqr) | (tr[KEEP] > q3 + IQR_K * iqr)
near = tr.rul <= NEAR_FAIL
base = near.mean()
print(f"\n통계상 튀는 값(train, (subset,op_cond)별 IQR {IQR_K}배 밖), 기준선 RUL<={NEAR_FAIL} 비율 {base:.3f}")
print("주의: IQR을 엔진 일생 전체로 잡아서, 추세 센서의 말기 값이 꼬리에 오는 것과 같은 현상(추정). 고장 신호 근거 아님.")
o = pd.DataFrame({"튀는 행 수": out.sum(), "비율": out.mean().round(4),
                  f"그중 RUL<={NEAR_FAIL} 비율": [near[out[c]].mean() if out[c].any() else np.nan for c in KEEP]})
o["기준선 대비 배수"] = o[f"그중 RUL<={NEAR_FAIL} 비율"] / base
print(o.round(3).to_string())
any_out = out.any(axis=1)
print(f"한 센서라도 튄 행: {int(any_out.sum())} ({any_out.mean():.3f}), 그중 RUL<={NEAR_FAIL} 비율 "
      f"{near[any_out].mean():.3f} (기준선 {base:.3f}, 표본 {int(any_out.sum())}행)")
print("-> D5대로 지우지 않음. 지운 행 0.")
print("\ntest 값이 train 범위 밖인 행 — (subset, op_cond)별 train min~max 기준 (v1은 전체 합친 범위라 교체):")
idx = pd.MultiIndex.from_frame(te[KEY])
blo = tr.groupby(KEY)[KEEP].min().reindex(idx).set_index(te.index)
bhi = tr.groupby(KEY)[KEEP].max().reindex(idx).set_index(te.index)
outm = (te[KEEP] < blo) | (te[KEEP] > bhi)
eng_te = te.subset + "_" + te.unit.astype(str)
per = pd.DataFrame({"행": outm.sum(), "엔진": [eng_te[outm[c]].nunique() for c in KEEP]})
print(per[per["행"] > 0].to_string())
anyo = outm.any(axis=1)
print(f"한 센서라도 범위 밖: {int(anyo.sum())}행 ({anyo.mean():.4f}), 엔진 {eng_te[anyo].nunique()}대 / test {eng_te.nunique()}대")
print(pd.DataFrame({"행": te.groupby(KEY).size(), "범위밖행": anyo.groupby([te.subset, te.op_cond]).sum(),
                    "범위밖엔진": eng_te[anyo].groupby([te.subset[anyo], te.op_cond[anyo]]).nunique()})
      .fillna(0).astype(int).to_string())

# #####################################################################
title("7. 저장 + 처리 후 assert")
# #####################################################################
ID = ["subset", "unit", "cycle"]
tr_out = tr[ID + OPS + ["op_cond"] + KEEP + ["rul"]]
te_out = te[ID + OPS + ["op_cond"] + KEEP]

# 중복 0·값 범위: 전체 / 빈 값 0: D9로 지우기로 정한 컬럼 = 전 컬럼
for name, df in [("train", tr_out), ("test", te_out)]:
    assert df.duplicated().sum() == 0 and df.duplicated(ID).sum() == 0, name
    assert df.isna().sum().sum() == 0, name
    assert (df[KEEP] > 0).all().all(), name
    assert (df.cycle >= 1).all() and df.op_cond.isin(range(len(combos))).all(), name
    assert not set(DROP) & set(df.columns), name
assert (tr_out.rul >= 0).all() and (tr_out.rul == 0).sum() == len(life)
assert (tr_out.groupby(["subset", "unit"]).rul.min() == 0).all()
assert "rul" not in te_out.columns and "rul_true" not in te_out.columns
assert len(tr_out) == len(raw_tr) and len(te_out) == len(raw_te)
assert list(tr_out.columns[:-1]) == list(te_out.columns)
print("assert 전부 통과: 중복 0(전체·키), 결측 0(전 컬럼), 센서 > 0, cycle >= 1, op_cond 범위, "
      "제거 컬럼 없음, rul >= 0·엔진마다 rul 0 한 번, test에 정답 컬럼 없음, 행 수 보존, 컬럼 순서 일치")

tr_out.to_csv(os.path.join(HERE, "train_prep.csv"), index=False)
split.to_csv(os.path.join(HERE, "split_engines.csv"), index=False)
te_out.to_csv(os.path.join(HERE, "test_prep.csv"), index=False)

print(f"\n처리 전 train {raw_tr.shape} -> 후 {tr_out.shape}")
print(f"처리 전 test  {raw_te.shape} -> 후 {te_out.shape}")
print(f"고장 임박(RUL<={NEAR_FAIL}) 비율 train: 처리 전 {base:.4f} -> 후 {(tr_out.rul <= NEAR_FAIL).mean():.4f} (지운 행 0)")
print(f"제거 컬럼 {len(DROP)}개: {DROP}  / 추가 컬럼: op_cond(train·test), rul(train)")
print("최종 컬럼:", list(tr_out.columns))
