# =====================================================================
#  21단원 (교재형 · 입문) - 남은 수명(RUL) 맞히기와 정비 판단
# =====================================================================
# ★ 10·20단원과 같은 방식이에요. 위에서 아래로 읽으면서 순서대로 푸세요.
#   - 장마다 [설명] → [예제](그대로 실행됨) → [문제]
#   - 문제 하나에 내가 쓰는 코드는 1줄. 나머지 줄은 미리 써 뒀어요.
#   - 17~19단원(머신러닝)을 아직 안 배웠어도 따라 할 수 있게, 모델은 '학습(fit) → 예측(predict)' 두 단계만 씁니다.
#
# ★ 문제 푸는 법
#   1) 문제 아래 코드 줄들(빈 `#` 줄 사이)만 선택 → Ctrl + / 로 # 를 한 번에 풀기. [정답 보기] 줄은 선택하지 마세요.
#   2) `____` 자리 한 곳만 채웁니다.
#   3) 실행해서 [나와야 할 것] 과 같으면 다음 문제로!   4) 막히면 [힌트] → [정답 보기]
#   ★ 이 단원은 문제끼리 이어져요. 문제 1 의 RUL 열을 문제 2 가 쓰고, 문제 2 의 예측을 3·4·5 가 씁니다.
#     (안 푼 상태로 실행해도 에러 없이 끝나도록 미리 만들어 둔 줄이 있어요. 그대로 두세요.)
#
# ★ 이 단원은 그림을 그리지 않아요. 숫자만 찍습니다.
# ★ scikit-learn 이 없으면 `pip install scikit-learn`. ([나와야 할 것] 은 1.9.1 로 확인)
#
# ★ 원본 강의(21_정비판단과_RUL통합분석.py)와 다른 점
#   원본은 29_cmapss_fd001_sample.csv(엔진 30대) · 29_mimii_features.csv(소리) · 29_cmapss_snapshot.csv 를 쓰지만
#   그 파일들이 없어서 data/20_cmapss_fd001_sample.csv (엔진 5대, 1116줄) 하나로 바꿨어요.
#   그래서 숫자(MAE 등)는 원본과 다르고, 소리 이상탐지·스냅샷 부분은 뺐어요.
#   센서 6개(s_2 · s_3 · s_4 · s_7 · s_11 · s_15)는 원본의 s2 · s3 · s4 · s7 · s11 · s15 와 같은 센서예요.
import os

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.model_selection import train_test_split


def dp(name):
    """실행 위치가 어디든 data 폴더를 찾아 주는 도우미 (09·10단원 강의와 같은 함수)"""
    here = os.path.dirname(os.path.abspath(__file__))
    for c in (
        os.path.join("data", name),
        os.path.join(here, "data", name),
        os.path.join(here, "..", "data", name),
    ):
        if os.path.exists(c):
            return c
    return os.path.join("data", name)


df = pd.read_csv(dp("20_cmapss_fd001_sample.csv"))  # 엔진 5대의 사이클 기록 1116줄 26열

# 표 생김새
#    unit_nr      엔진 번호 1~5  (줄 수: 192 · 287 · 179 · 189 · 269)
#    time_cycles  운전 회차(사이클). 엔진마다 '마지막 사이클 = 고장 난 때'
#    s_1 ~ s_21   센서 21개 (단위는 파일에 없음)
SENSORS = ["s_2", "s_3", "s_4", "s_7", "s_11", "s_15"]  # 이 단원에서 쓸 센서 6개


# #####################################################################
# 1장. 남은 수명(RUL) 만들기
# #####################################################################
# [설명]
#   20단원은 '곧 고장인가(0/1)' 를 맞혔어요. 이걸 분류라고 해요(객관식).
#   그런데 같은 '곧 고장' 이어도 3 사이클 남은 엔진과 29 사이클 남은 엔진은 급한 정도가 달라요.
#   그래서 '몇 사이클 남았나' 를 숫자로 맞혀요. 이걸 회귀라고 해요(숫자 주관식).
#
#   RUL(남은 수명) = 그 엔진의 마지막 사이클 - 지금 사이클      ← 뺄셈 하나!
#   df.groupby("unit_nr")["time_cycles"].transform("max")
#     → 엔진별 최댓값을 구한 뒤, 그 값을 '원래 줄 수 그대로' 줄마다 붙여 줘요.
#       (.max() 는 엔진당 한 줄로 줄어들지만, .transform("max") 는 줄 수가 안 바뀌어서 바로 뺄 수 있어요)

# [예제] 엔진 A 는 3 사이클, B 는 2 사이클에서 고장
ex = pd.DataFrame({"엔진": ["A", "A", "A", "B", "B"], "사이클": [1, 2, 3, 1, 2]})
ex["마지막"] = ex.groupby("엔진")["사이클"].transform("max")
ex["RUL"] = ex["마지막"] - ex["사이클"]
print(ex.to_string(index=False))  # RUL: 2 1 0 1 0  (마지막 줄은 0 = 고장 시점)

# ---------------------------------------------------------------------
# 문제 1. df 에 RUL 열을 만드세요. (엔진별 마지막 사이클 - 지금 사이클)  (초급, 쓰는 줄: 1줄)
#   [힌트] 예제 두 줄을 한 줄로:  df.groupby("unit_nr")["time_cycles"].transform("max") - df["time_cycles"]
#   [나와야 할 것]
#    unit_nr  time_cycles  RUL
#          1            1  191
#          1            2  190
#          1            3  189
#   RUL 최댓값: 286
#
# df["RUL"] = ____            # ← 여기만 쓰세요
# print(df[["unit_nr", "time_cycles", "RUL"]].head(3).to_string(index=False))
# print("RUL 최댓값:", df["RUL"].max())
#
#   [정답 보기] df["RUL"] = df.groupby("unit_nr")["time_cycles"].transform("max") - df["time_cycles"]

if "RUL" not in df:  # 문제 1 을 아직 안 풀었을 때를 위한 준비 줄 (풀었으면 그냥 넘어가요)
    df["RUL"] = df.groupby("unit_nr")["time_cycles"].transform("max") - df["time_cycles"]


# #####################################################################
# 2장. 선형회귀로 RUL 맞히기
# #####################################################################
# [설명]
#   X = 문제(센서 6개),  y = 정답(RUL)
#   train_test_split 으로 70% 는 공부용(train), 30% 는 시험용(test)으로 나눠요. random_state=42 는 '매번 같게 섞기'.
#   선형회귀(LinearRegression) = 센서값과 RUL 사이에 가장 잘 맞는 직선(식)을 찾는 모델. 가장 단순한 회귀예요.
#     reg.fit(X_train, y_train)   공부용으로 식을 정하기 (학습)
#     reg.predict(X_test)         시험용 센서값을 식에 넣어 RUL 숫자 내기 (예측)

# [예제] 온도가 1 오르면 값이 2 오르는 아주 쉬운 자료 → 4 를 넣으면 8 이 나와요
ex_reg = LinearRegression()
ex_reg.fit(pd.DataFrame({"온도": [1, 2, 3]}), [2, 4, 6])
print("예시: 예측", ex_reg.predict(pd.DataFrame({"온도": [4]})).round(1))  # [8.]

X = df[SENSORS]
y = df["RUL"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)
reg = LinearRegression()
reg.fit(X_train, y_train)  # 학습은 해 뒀어요
print("공부용", len(X_train), "줄 / 시험용", len(X_test), "줄")  # 781 / 335

# ---------------------------------------------------------------------
# 문제 2. 학습한 reg 로 시험용 X_test 의 RUL 을 예측해 rul_pred 로 만드세요.  (초급, 쓰는 줄: 1줄)
#   [힌트] 예제의 ex_reg.predict(...) 처럼, reg.predict(X_test)
#   [나와야 할 것]
#       예측 앞 5개: [ 90.9 119.  213.5 213.3  36.1]
#       실제 앞 5개: [122, 90, 171, 253, 40]
#   읽기: 0/1 이 아니라 이어지는 숫자가 나왔어요. 맞을 때도 있고(36 vs 40) 크게 빗나갈 때도 있어요(213 vs 171).
#
# rul_pred = ____             # ← 여기만 쓰세요
# print("예측 앞 5개:", rul_pred[:5].round(1))
# print("실제 앞 5개:", y_test.to_numpy()[:5].tolist())
#
#   [정답 보기] rul_pred = reg.predict(X_test)

if "rul_pred" not in globals():  # 문제 2 를 아직 안 풀었을 때를 위한 준비 줄
    rul_pred = reg.predict(X_test)


# #####################################################################
# 3장. 얼마나 빗나갔나 - MAE 와 RMSE
# #####################################################################
# [설명]
#   회귀는 '맞음/틀림' 대신 '얼마나 빗나갔나(거리)' 로 채점해요.
#   MAE  = |예측 - 실제| 의 평균.  "평균 몇 사이클 빗나갔나"  → 단위가 사이클 그대로라 읽기 쉬워요.
#   RMSE = 차이를 제곱해 평균 낸 뒤 제곱근.  크게 빗나간 것에 벌점을 더 줘서 보통 MAE 보다 커요.
#   함수: mean_absolute_error(정답, 예측),  np.sqrt(mean_squared_error(정답, 예측))

# [예제] 실제 [80, 50, 100], 예측 [78, 60, 95] → 차이 2, 10, 5 → MAE = 17 ÷ 3 = 5.67
ex_actual = [80, 50, 100]
ex_guess = [78, 60, 95]
print("예시: MAE", round(mean_absolute_error(ex_actual, ex_guess), 2),
      "/ RMSE", round(np.sqrt(mean_squared_error(ex_actual, ex_guess)), 2))  # 5.67 / 6.56

# ---------------------------------------------------------------------
# 문제 3. y_test 와 rul_pred 로 MAE 를 구해 mae 로 만드세요.  (초급, 쓰는 줄: 1줄)
#   [힌트] 예제의 mean_absolute_error(...) 에서 이름만 바꾸기 (정답이 먼저!)
#   [나와야 할 것] MAE 24.16 / RMSE 28.37
#   읽기: 평균 약 24 사이클 빗나가요. RMSE 가 더 큰 건 크게 빗나간 줄이 섞여 있다는 뜻이에요.
#
# mae = ____                  # ← 여기만 쓰세요
# print("MAE", round(mae, 2), "/ RMSE", round(np.sqrt(mean_squared_error(y_test, rul_pred)), 2))
#
#   [정답 보기] mae = mean_absolute_error(y_test, rul_pred)

if "mae" not in globals():  # 문제 3 을 아직 안 풀었을 때를 위한 준비 줄 (5장에서 써요)
    mae = mean_absolute_error(y_test, rul_pred)


# #####################################################################
# 4장. 길게 빗나가면 위험 - 과대예측 세기
# #####################################################################
# [설명]
#   오차 = 예측 - 실제
#     + (과대예측) 실제 20 인데 35 라고 봄 → "아직 남았네" 하고 정비를 미룸 → 고장! 위험한 실수
#     - (과소예측) 실제 35 인데 20 이라고 봄 → 일찍 정비 → 돈은 들지만 사고는 없음
#   MAE 는 절대값이라 이 방향을 지워 버려요. 그래서 과대예측이 몇 건인지 따로 셉니다.
#   (조건).sum() 은 조건이 True 인 개수를 세요. (True 를 1, False 를 0 으로 더함)

# [예제] 오차 [+15, -5, +3, 0] → 0 보다 큰 것 2개
ex_err = np.array([15, -5, 3, 0])
print("예시: 과대예측", int((ex_err > 0).sum()), "건")  # 2

err = rul_pred - y_test.to_numpy()  # 오차는 미리 만들어 뒀어요

# ---------------------------------------------------------------------
# 문제 4. err 가 0 보다 큰(과대예측) 줄 수를 over 로 만드세요.  (초급, 쓰는 줄: 1줄)
#   [힌트] 예제의 int((ex_err > 0).sum()) 에서 ex_err → err
#   [나와야 할 것] 과대예측 177 줄 / 과소예측 158 줄
#   읽기: 시험용 335줄 중 절반 넘게 '실제보다 오래 버틴다' 고 봤어요. 이 방향이 사고로 이어지는 쪽이에요.
#
# over = ____                 # ← 여기만 쓰세요
# print("과대예측", over, "줄 / 과소예측", int((err < 0).sum()), "줄")
#
#   [정답 보기] over = int((err > 0).sum())


# #####################################################################
# 5장. 예측 RUL 을 정비 등급과 판단 문장으로
# #####################################################################
# [설명]
#   숫자만 주면 현장에서 뭘 할지 몰라요. 그래서 예측 RUL 을 세 등급으로 바꿔요.
#       30 이하          즉시정비   당장 점검
#       30 초과 60 이하  계획정비   다음 일정에 잡기
#       60 초과          정상운영   그대로 운영
#   pd.cut(값, bins=경계, labels=이름) 이 숫자를 구간 이름으로 바꿔 줘요. (구간은 '왼쪽 끝 빼고 오른쪽 끝 포함')
#   직선 모델은 음수 RUL 도 낼 수 있어서, np.clip(값, 0, None) 으로 0 보다 작은 건 0 으로 잘라 둡니다.
#
#   그리고 사람에게 보낼 땐 '정비 판단 문장' 으로 써요. 네 요소: 대상 · 근거(숫자!) · 판단 · 조치

BINS = [-np.inf, 30, 60, np.inf]  # -무한대 ~ 30 ~ 60 ~ 무한대
GRADES = ["즉시정비", "계획정비", "정상운영"]


def judgement(target, evidence, status, action):
    """정비 판단 문장 한 줄 (원본 강의와 같은 함수). 네 요소를 다 넣어야 만들어져요."""
    return f"{target}: {evidence} -> {status}. {action}"


# [예제] 25 · 30 · 45 · 80 → 30 은 '이하' 라 즉시정비에 들어가요
print("예시:", list(pd.cut([25, 30, 45, 80], bins=BINS, labels=GRADES)))
print("예시:", judgement("엔진 3", "예측 RUL 25 사이클", "즉시정비", "오늘 안에 점검"))

rul_clip = np.clip(rul_pred, 0, None)  # 음수 예측은 0 으로

# ---------------------------------------------------------------------
# 문제 5. rul_clip 을 pd.cut 으로 세 등급으로 바꿔 grade 로 만드세요.  (초급, 쓰는 줄: 1줄)
#   [힌트] 예제의 pd.cut(...) 에서 [25, 30, 45, 80] 자리에 rul_clip
#   [나와야 할 것]
#       등급별 대수: {'즉시정비': 32, '계획정비': 44, '정상운영': 259}
#       엔진 5: 예측 RUL 36 사이클(평균 오차 ±24) -> 계획정비. 다음 정비 일정에 넣기
#   읽기: 근거에 MAE 를 같이 적으면 '36 이라지만 12~60 일 수도 있다' 는 걸 읽는 사람이 알 수 있어요.
#
# grade = ____                # ← 여기만 쓰세요
# print("등급별 대수:", pd.Series(grade).value_counts().reindex(GRADES).to_dict())
# i = 4  # 시험용 다섯 번째 줄 하나로 판단 문장 만들기
# print(judgement(f"엔진 {df.loc[X_test.index[i], 'unit_nr']}", f"예측 RUL {rul_clip[i]:.0f} 사이클(평균 오차 ±{mae:.0f})",
#                 grade[i], "다음 정비 일정에 넣기"))
#
#   [정답 보기] grade = pd.cut(rul_clip, bins=BINS, labels=GRADES)
