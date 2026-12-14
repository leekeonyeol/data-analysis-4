# =====================================================================
#  models/*.joblib + predict.run_history 동작 확인 (샘플 1건) — val 정답은 저장 파일(val_predictions.csv)만 읽음
# =====================================================================
# 실행: python -W ignore -X utf8 predict_check.py > predict_check_output.txt
import numpy as np
import pandas as pd

from common import POINTS, load
from predict import run_history

fv, main_in, _ = load()                      # 입력 컬럼만 넘긴다(Actual 안 넘김)
vp = pd.read_csv("val_predictions.csv")
fl = pd.read_csv("val_ae_flags.csv")
t0 = int(vp.loc[vp.point == 0, "t"].iloc[len(vp[vp.point == 0]) // 2])   # val 중간 1행
out = run_history(fv.loc[fv.t <= t0, main_in])
row = out.iloc[-1]
print(f"샘플 t = {t0} (val), 입력 이력 {t0 + 1}행")
for k in POINTS:
    ref = vp[(vp.point == k) & (vp.t == t0)]
    r = float(ref.hgb.iloc[0]) if len(ref) else np.nan
    print(f"지점 {k}: predict.py {row[f'pred_point{k}']:.6f} / final.py {r:.6f}" + ("" if len(ref) else " (그 t 정답 없음)"))
    if len(ref):
        assert abs(row[f"pred_point{k}"] - r) < 1e-9
f = fl[fl.t == t0].iloc[0]
print(f"n_out {int(row.n_out)} / {int(f.n_out)}, recon_error {row.recon_error:.6f} / {f.recon_error:.6f}, ae_flag {bool(row.ae_flag)} / {bool(f.ae_flag)}")
assert int(row.n_out) == int(f.n_out) and abs(row.recon_error - f.recon_error) < 1e-9 and bool(row.ae_flag) == bool(f.ae_flag)
print("통과: predict.py 출력 = final.py val 출력")
