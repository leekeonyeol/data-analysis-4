import pandas as pd
import os

CS2_35_1_10 = pd.read_csv("data-analysis-4/data/CS2_35_8_17_10.csv", delimiter=",", encoding="utf-8-sig")

# 데이터 파악(EDA)
# print(CS2_35_1_10.info())
# print(CS2_35_1_10.describe())
# print(CS2_35_1_10.head(3))
# print(CS2_35_1_10.isnull().sum())
# print(CS2_35_1_10.duplicated().sum())

# 이상치 처리
# 1. Z-score = 정규분포에 가까운 수치에는 강하지만, 극단값이 많으면 평균과 표준편차가 커져 이상치가 정상범주에 포함될 수 있다.
# 2. IQR = 극단값이 많은 경우 이상치로 분류하지 않기 떄문에 유리하지만, 표본이 적으면 기준이 모호해진다.

# 1. IQR
testtime = CS2_35_1_10[["Test_Time(s)","Step_Time(s)","Step_Index","Cycle_Index","Current(A)","Voltage(V)","Charge_Capacity(Ah)","Discharge_Capacity(Ah)","Charge_Energy(Wh)","Discharge_Energy(Wh)","dV/dt(V/s)","Internal_Resistance(Ohm)"]]

q1 = testtime.quantile(0.25)
q3 = testtime.quantile(0.75)

iqr = q3 - q1

lower = q1 - 1.5*iqr
higher = q3 + 1.5*iqr

print(((testtime < lower) | (testtime > higher)).sum()) # 

# 2. Z-score
zscore = (abs(testtime - testtime.mean())) / testtime.std()
print((zscore > 3).sum()) # 

# 불필요한 컬럼 제거 
# const_cols = [row for row in testtime if testtime[row].nunique() == 1] # 사용 주의
print(testtime.nunique())
# print(const_cols)

### 특징 추출 = 원래 컬럼에서 모델이 패턴을 더 잘 잡도록 새 컬럼을 짜는 일 ! 
# 예를 들어 : 그룹 별 집계, 구간 나누기, 날짜 시간에서 뽑기

# 1. 컬럼끼리 조합
# CS2_35_1_10["minus"] = CS2_35_1_10["Step_Index"] - CS2_35_1_10["Cycle_Index"]
# print(CS2_35_1_10["minus"])

# # 2. 그룹 별 집계 
# CS2_35_1_10["스텝_평균온도"] = CS2_35_1_10.groupby("Step_Index")["Current(A)"].transform("mean")

# 핵심 원칙

# 1. 예측 시점에 알 수 있는 값인가? 미래 정보나 결과 정보로 특징을 만들면 안 됩니다.
# 2. 평균, PCA, 인코딩 같은 학습 과정은 train으로만 하고, test에는 그 결과를 적용만 합니다.
# 3. 무엇을 왜 만들었는지 기록해 둡니다.


