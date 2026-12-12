# =====================================================================
#  Liveline 원본 csv -> 전처리 전 기준 csv (그대로 복사, 바이트 동일)
# =====================================================================
# 입력: raw/continuous_factory_process.csv (형님이 Kaggle에서 받음, 재배포 허용 명시 없음 -> git 제외)
# 출력: liveline.csv  (전처리 전 기준 데이터. 이후 고치지 않는다)
# 원본이 이미 csv라 변환할 게 없다. notes의 "setpoint는 첫 행에" 설명과 달리 setpoint는
#   행마다 들어 있는 컬럼(~.U.Setpoint)이라 행·값을 옮길 필요가 없다(README 참고).
# 실행: python make_csv.py
import hashlib
import os
import shutil

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "raw", "continuous_factory_process.csv")
DST = os.path.join(HERE, "liveline.csv")


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


assert not os.path.exists(DST), "liveline.csv가 이미 있다. 덮어쓰지 않는다."
shutil.copyfile(SRC, DST)
assert sha(SRC) == sha(DST)
df = pd.read_csv(DST, dtype=str)
print("liveline.csv", df.shape, "SHA-256", sha(DST))
print("기간", df.time_stamp.iloc[0], "~", df.time_stamp.iloc[-1])
