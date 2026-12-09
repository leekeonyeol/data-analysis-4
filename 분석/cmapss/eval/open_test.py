# =====================================================================
#  평가 2단계: test 정답 열람 (딱 한 번) -> test_predictions.csv + test_conditions.json
# =====================================================================
# 결정 근거: ../README.md "결정 기록 (평가)" T1 (15:06, 실행 전). 이 파일만 cmapss_test_rul.csv를 읽는다.
# 이후 모든 계산은 test_predictions.csv만 읽는다. 다시 실행하면 = 열람 2회째 -> README에 횟수·이유를 적는다.
# 실행: python -W ignore -X utf8 open_test.py > open_test_output.txt
import datetime
import hashlib
import json
import os
import platform
import subprocess
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT_CSV = os.path.join(HERE, "test_predictions.csv")
assert not os.path.exists(OUT_CSV), "test_predictions.csv가 이미 있음 = 이미 열람함. 다시 열지 말 것"
sys.path.insert(0, os.path.join(ROOT, "model"))
import common as cm  # noqa: E402


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def git(*a):  # 읽기 전용 명령만
    return subprocess.run(["git", "--no-optional-locks", *a], cwd=ROOT, capture_output=True, text=True,
                          encoding="utf-8").stdout.strip()


# 정답을 읽기 전에 실패할 수 있는 일(라이브러리·모델·git)을 먼저 끝낸다 -> 열람 뒤 중단 위험 최소화
import sklearn, joblib, matplotlib, scipy  # noqa: E402,E401
bundles = {s: joblib.load(os.path.join(ROOT, "model", "models", f"{s}.joblib")) for s in cm.SUBSETS}
GIT_HEAD, GIT_STATUS = git("rev-parse", "HEAD"), git("status", "--short", "--", ".")
assert len(GIT_HEAD) == 40
p = pd.read_csv(os.path.join(HERE, "test_predictions_nolabel.csv"))
opened_at = datetime.datetime.now().isoformat(timespec="seconds")
truth = pd.read_csv(os.path.join(ROOT, "cmapss_test_rul.csv"))  # <- test 정답 열람 (1회)
assert len(truth) == 707 and not truth.duplicated(["subset", "unit"]).any()
p = p.merge(truth, on=["subset", "unit"], how="left", validate="one_to_one")
assert p.rul_true.notna().all() and len(p) == 707
p["rul_true_capped"] = np.minimum(p.rul_true, cm.CAP)
for m in ["ae", "base"]:  # T5: 첫 경보 시점 실제 RUL, 이른 경보(>125), 짧은 관측은 분모 제외(NaN)
    p[f"{m}_rul_at_alarm"] = p.rul_true + p.obs_len - p[f"{m}_first_alarm_cycle"]
    p[f"{m}_early_alarm"] = np.where(p.short_obs, np.nan, (p[f"{m}_rul_at_alarm"] > cm.CAP).astype(float))
p.to_csv(OUT_CSV, index=False)

files = ["cmapss_test_rul.csv", "prep/test_prep.csv", "prep/train_prep.csv", "prep/split_engines.csv",
         "eval/test_predictions_nolabel.csv", "eval/test_predictions.csv"] + [f"model/models/{s}.joblib" for s in cm.SUBSETS]
cond = {
    "test_open": {"count": 1, "opened_at": opened_at, "script": "eval/open_test.py"},
    "models": {s: {"file": f"model/models/{s}.joblib", "rul_model": b["rul_model_name"], "seed": b["seed"],
                   "features": b["feature_cols"], "ae_threshold": b["thr"], "N": b["N"], "cap": b["cap"],
                   "train_range_cycle": b["train_range_cycle"], "trained_on": b["trained_on"]}
               for s, b in bundles.items()},
    "baselines": "Dummy(평균)·Ridge(alpha 1.0), fit 567대·joblib nrm·같은 피처로 재학습 (predict_test.py)",
    "pred_clip": [0, cm.CAP], "short_obs": "obs_len <= 32 (K8-수정)",
    "out_of_range_engine": "관측 이력 중 out_of_range 행(센서 또는 cycle) 1개 이상 (E7·K4)",
    "early_alarm": "rul_true + obs_len - first_alarm_cycle > 125, 짧은 관측은 NaN(분모 제외)",
    "repro": {"python": platform.python_version(), "pandas": pd.__version__, "numpy": np.__version__,
              "scikit-learn": sklearn.__version__, "joblib": joblib.__version__,
              "matplotlib": matplotlib.__version__, "scipy": scipy.__version__,
              "sha256": {f: sha(os.path.join(ROOT, f)) for f in files},
              "git_head": GIT_HEAD, "git_status_cmapss": GIT_STATUS},
}
json.dump(cond, open(os.path.join(HERE, "test_conditions.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("test 정답 열람 1회:", opened_at, "/ 엔진", len(p), "/ 저장: test_predictions.csv, test_conditions.json")
