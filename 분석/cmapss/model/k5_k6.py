# =====================================================================
#  모델링 비판 반영 K5(평가 분포 차이)·K6(센서 묶음 중요도) — 저장된 파일만 읽음
# =====================================================================
# 결정 근거: ../README.md "결정 기록 (모델링 비판 반영)" K5·K6 (14:51, 실행 전)
# 읽는 파일: val_predictions.csv(저장된 val 예측, 새 val 열람 아님), ../prep/test_prep.csv(라벨 없음),
#   final_importance.csv. test 정답(cmapss_test_rul.csv)은 열지 않는다.
# 출력: k5_k6_output.txt(콘솔), k5_rul_band.csv, k5_length.csv, k6_sensor_group.csv
# 실행: python -W ignore -X utf8 k5_k6.py > k5_k6_output.txt
import os

import numpy as np
import pandas as pd

import common as cm

pd.set_option("display.width", 220)

# ---- K5 (1) 정답 RUL 구간별 (상한 전 정답으로 구간, 오차는 상한 정답 기준, 예측은 저장값 그대로 = final.py 지표와 같은 처리)
vp = pd.read_csv(os.path.join(cm.HERE, "val_predictions.csv"))
assert len(vp) == 710 and vp.groupby(["subset", "unit"]).ngroups == 142
bins, labels = [-1, 30, 60, 125, np.inf], ["0~30", "31~60", "61~125", "125+"]
vp["band"] = pd.cut(vp.rul_true, bins, labels=labels)
vp["err"] = vp.rul_pred - vp.rul_true_capped
vp["err_clip"] = np.minimum(vp.rul_pred, cm.CAP) - vp.rul_true_capped  # K4 대조 기준(125로 자름)
rows = []
for (s, b), g in vp.groupby(["subset", "band"], observed=False):
    rows.append({"subset": s, "band": b, "rows": len(g), "share": len(g) / (vp.subset == s).sum(),
                 "rmse": np.sqrt((g.err ** 2).mean()) if len(g) else np.nan,
                 "mean_signed_err": g.err.mean() if len(g) else np.nan,
                 "rmse_pred_clip125": np.sqrt((g.err_clip ** 2).mean()) if len(g) else np.nan,
                 "small_sample": len(g) < 30})
band = pd.DataFrame(rows)
tot = vp.groupby("subset").apply(lambda g: pd.Series({"rows": len(g), "rmse": np.sqrt((g.err ** 2).mean()),
                                                      "rmse_pred_clip125": np.sqrt((g.err_clip ** 2).mean())}))
print("=== K5(1) val 컷 행, 정답 RUL 구간별 (시드 42, val_predictions.csv) ===")
print("small_sample = 행 30개 미만 -> 해석 보류(공통 정의). 평균 부호 오차 + = 늦은 예측(RUL 과대)")
print(band.round(2).to_string(index=False))
print("\n서브셋 전체(시드 42):")
print(tot.round(2).to_string())
band.to_csv(os.path.join(cm.HERE, "k5_rul_band.csv"), index=False)
# 125+ 행을 뺀 RMSE (test 마지막 시점이 RUL 60~90에 몰렸다는 H11과 비교용, 관찰)
print("\n125+ 행 제외 RMSE:")
print(vp[vp.rul_true <= cm.CAP].groupby("subset").apply(lambda g: np.sqrt((g.err ** 2).mean())).round(2).to_string())

# ---- K5 (2) test 엔진별 관측 길이(라벨 없음) vs val 컷 길이
te = pd.read_csv(os.path.join(cm.PREP, "test_prep.csv"), usecols=["subset", "unit", "cycle"])
tl = te.groupby(["subset", "unit"]).cycle.max().rename("length").reset_index().assign(src="test 관측 길이")
vl = vp[["subset", "unit", "cycle"]].rename(columns={"cycle": "length"}).assign(src="val 컷 길이")
q = (pd.concat([tl, vl]).groupby(["subset", "src"]).length
     .describe(percentiles=[0.1, 0.25, 0.5, 0.75, 0.9])[["count", "min", "10%", "25%", "50%", "75%", "90%", "max"]])
q["n_le_30"] = pd.concat([tl, vl]).groupby(["subset", "src"]).length.apply(lambda v: (v <= 30).sum())
print("\n=== K5(2) 관측 길이 분포: test 엔진 마지막 cycle(정답 없이) vs val 컷 cycle ===")
print("val 컷은 [31, 수명]에서 뽑아 최소 31. test는 31 미만도 있음(n_le_30 = 30 이하 엔진·행 수)")
print(q.round(1).to_string())
q.to_csv(os.path.join(cm.HERE, "k5_length.csv"))

# ---- K6 센서 묶음 중요도 (perm_share를 센서별 m5+m30+slope 합)
imp = pd.read_csv(os.path.join(cm.HERE, "final_importance.csv"))
imp["group"] = imp.feature.str.replace(r"_(m5|m30|slope)$", "", regex=True)
grp = imp.groupby(["subset", "group"]).perm_share.sum().rename("perm_share_sum").reset_index()
assert np.allclose(grp.groupby("subset").perm_share_sum.sum(), 1.0)
grp = grp.sort_values(["subset", "perm_share_sum"], ascending=[True, False])
grp["rank"] = grp.groupby("subset").cumcount() + 1
print("\n=== K6 센서 묶음별 permutation 몫 합 (val 컷 행, 시드 42, final_importance.csv). M14 경보선 50%는 관찰용 비교만 ===")
print(grp[grp["rank"] <= 5].round(3).to_string(index=False))
print("\n묶음 최대 몫이 50% 초과인 서브셋:", list(grp[(grp["rank"] == 1) & (grp.perm_share_sum > 0.5)].subset) or "없음")
grp.to_csv(os.path.join(cm.HERE, "k6_sensor_group.csv"), index=False)
