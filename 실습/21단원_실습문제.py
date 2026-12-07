# =====================================================================
#  21단원 (교재형 · 입문) - 소리 이상탐지 · 남은 수명(RUL) 맞히기 · 정비 등급과 판단 문장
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
#   ★ 3·4장은 이어져요. 문제 3 의 예측을 문제 4 가 쓰고, 문제 4 의 MAE 를 문제 5 가 씁니다.
#     (안 푼 상태로 실행해도 에러 없이 끝나도록 미리 만들어 둔 줄이 있어요. 그대로 두세요.)
#
# ★ 이 단원은 그림을 그리지 않아요. 숫자만 찍습니다.
# ★ scikit-learn 이 없으면 `pip install scikit-learn`. ([나와야 할 것] 은 1.9.1 로 확인)
import os

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.model_selection import train_test_split


def dp(name):
    """실행 위치가 어디든 data 폴더를 찾아 주는 도우미 (원본 강의와 같은 함수)"""
    here = os.path.dirname(os.path.abspath(__file__))
    for c in (
        os.path.join("data", name),
        os.path.join(here, "data", name),
        os.path.join(here, "..", "data", name),
    ):
        if os.path.exists(c):
            return c
    return os.path.join("data", name)


sound = pd.read_csv(dp("29_mimii_features.csv"))        # 설비 6대의 소리 특징 220줄 5열 (1장)
engines = pd.read_csv(dp("29_cmapss_fd001_sample.csv"))  # 엔진 30대의 사이클 기록 5419줄 10열 (2~4장)
snap = pd.read_csv(dp("29_cmapss_snapshot.csv"))         # 엔진 30대의 '지금' 상태 한 줄씩 30줄 (5장)

# 표 생김새
#    sound    machine_id(설비 M01~M06) · rms(소리 세기) · spectral_centroid(소리 높이) · zero_crossing_rate(소리 거칠기)
#             label = 정답 (0 정상, 1 이상)
#    engines  unit_id(엔진 번호 1~30) · cycle(운전 회차. 엔진마다 '마지막 cycle = 고장 난 때')
#             s2 · s3 · s4 · s7 · s11 · s15(센서 6개, 단위는 파일에 없음) · RUL(남은 수명) · failure_soon(RUL 30 이하면 1)
#    snap     engines 와 열이 같고, 엔진마다 '지금' 한 줄만 있어요
FEATURES = ["rms", "spectral_centroid", "zero_crossing_rate"]  # 소리 특징 3개
SENSORS = ["s2", "s3", "s4", "s7", "s11", "s15"]               # 엔진 센서 6개


# #####################################################################
# 1장. 소리로 이상 찾기 - 모델의 -1/1 을 0/1 로
# #####################################################################
# [설명]
#   IsolationForest 는 '다른 줄들과 동떨어진(튀는) 줄' 을 찾는 이상탐지 모델이에요(18단원).
#   contamination=0.18 은 "전체의 18% 쯤을 이상으로 골라라" 라는 뜻이에요. 정답(label)은 보여 주지 않아요.
#   그런데 predict 는 이상을 -1, 정상을 1 로 줘요. 정답 label(1 = 이상, 0 = 정상)과 비교하려면 바꿔야 해요.
#   np.where(조건, 참일 때 값, 거짓일 때 값)  → 줄마다 조건을 보고 둘 중 하나를 골라 줘요.

# [예제] -1 이면 1, 아니면 0
print("예시:", np.where(np.array([1, -1, 1, -1]) == -1, 1, 0))  # [0 1 0 1]

iso = IsolationForest(contamination=0.18, random_state=42)
iso.fit(sound[FEATURES])           # 학습은 해 뒀어요 (label 은 안 넣어요)
raw = iso.predict(sound[FEATURES])  # -1 = 이상, 1 = 정상

# ---------------------------------------------------------------------
# 문제 1. raw 가 -1 이면 1, 아니면 0 인 anomaly 열을 sound 에 만드세요.  (초급, 쓰는 줄: 1줄)
#   [힌트] 예제의 np.where(...) 에서 np.array([1, -1, 1, -1]) → raw
#   [나와야 할 것]
#       판정: {0: 180, 1: 40}
#       anomaly    0   1
#       label
#       0        171   9
#       1          9  31
#   읽기: pd.crosstab 은 '정답(세로) x 판정(가로)' 표예요. 이상 40개 중 31개를 잡고 9개를 놓쳤어요.
#
# sound["anomaly"] = ____     # ← 여기만 쓰세요
# print("판정:", sound["anomaly"].value_counts().to_dict())
# print(pd.crosstab(sound["label"], sound["anomaly"]))
#
#   [정답 보기] sound["anomaly"] = np.where(raw == -1, 1, 0)


# #####################################################################
# 2장. 남은 수명(RUL) 직접 만들어 보기
# #####################################################################
# [설명]
#   20단원은 '곧 고장인가(0/1)' 를 맞혔어요. 이걸 분류라고 해요(객관식).
#   그런데 같은 '곧 고장' 이어도 3 사이클 남은 엔진과 29 사이클 남은 엔진은 급한 정도가 달라요.
#   그래서 '몇 사이클 남았나' 를 숫자로 맞혀요. 이걸 회귀라고 해요(숫자 주관식).
#
#   RUL(남은 수명) = 그 엔진의 마지막 cycle - 지금 cycle      ← 뺄셈 하나!
#   파일에 RUL 열이 이미 있지만, 정말 이렇게 만든 건지 직접 만들어 확인해 봐요.
#   engines.groupby("unit_id")["cycle"].transform("max")
#     → 엔진별 최댓값을 구한 뒤, 그 값을 '원래 줄 수 그대로' 줄마다 붙여 줘요.
#       (.max() 는 엔진당 한 줄로 줄어들지만, .transform("max") 는 줄 수가 안 바뀌어서 바로 뺄 수 있어요)

# [예제] 엔진 A 는 3 사이클, B 는 2 사이클에서 고장
ex = pd.DataFrame({"엔진": ["A", "A", "A", "B", "B"], "사이클": [1, 2, 3, 1, 2]})
ex["마지막"] = ex.groupby("엔진")["사이클"].transform("max")
ex["RUL"] = ex["마지막"] - ex["사이클"]
print(ex.to_string(index=False))  # RUL: 2 1 0 1 0  (마지막 줄은 0 = 고장 시점)

# ---------------------------------------------------------------------
# 문제 2. engines 에 RUL_직접 열을 만드세요. (엔진별 마지막 cycle - 지금 cycle)  (초급, 쓰는 줄: 1줄)
#   [힌트] 예제 두 줄을 한 줄로:  engines.groupby("unit_id")["cycle"].transform("max") - engines["cycle"]
#   [나와야 할 것]
#    unit_id  cycle  RUL  RUL_직접
#          1      1  208     208
#          1      2  207     207
#          1      3  206     206
#   파일의 RUL 과 전부 같은가: True
#
# engines["RUL_직접"] = ____  # ← 여기만 쓰세요
# print(engines[["unit_id", "cycle", "RUL", "RUL_직접"]].head(3).to_string(index=False))
# print("파일의 RUL 과 전부 같은가:", bool((engines["RUL"] == engines["RUL_직접"]).all()))
#
#   [정답 보기] engines["RUL_직접"] = engines.groupby("unit_id")["cycle"].transform("max") - engines["cycle"]


# #####################################################################
# 3장. 선형회귀로 RUL 맞히기
# #####################################################################
# [설명]
#   X = 문제(센서 6개),  y = 정답(RUL)
#   train_test_split 으로 70% 는 공부용(train), 30% 는 시험용(test)으로 나눠요. random_state=42 는 '매번 같게 섞기'.
#   선형회귀(LinearRegression) = 센서값과 RUL 사이에 가장 잘 맞는 직선(식)을 찾는 모델. 가장 단순한 회귀예요.
#     reg.fit(Xr_train, yr_train)   공부용으로 식을 정하기 (학습)
#     reg.predict(Xr_test)          시험용 센서값을 식에 넣어 RUL 숫자 내기 (예측)

# [예제] 온도가 1 오르면 값이 2 오르는 아주 쉬운 자료 → 4 를 넣으면 8 이 나와요
ex_reg = LinearRegression()
ex_reg.fit(pd.DataFrame({"온도": [1, 2, 3]}), [2, 4, 6])
print("예시: 예측", ex_reg.predict(pd.DataFrame({"온도": [4]})).round(1))  # [8.]

X = engines[SENSORS]
y_rul = engines["RUL"]
Xr_train, Xr_test, yr_train, yr_test = train_test_split(X, y_rul, test_size=0.3, random_state=42)
reg = LinearRegression()
reg.fit(Xr_train, yr_train)  # 학습은 해 뒀어요
print("공부용", len(Xr_train), "줄 / 시험용", len(Xr_test), "줄")  # 3793 / 1626

# ---------------------------------------------------------------------
# 문제 3. 학습한 reg 로 시험용 Xr_test 의 RUL 을 예측해 rul_pred 로 만드세요.  (초급, 쓰는 줄: 1줄)
#   [힌트] 예제의 ex_reg.predict(...) 처럼, reg.predict(Xr_test)
#   [나와야 할 것]
#       예측 앞 5개: [ 57.7  60.3 107.4  97.1 130.2]
#       실제 앞 5개: [58, 71, 109, 127, 140]
#   읽기: 0/1 이 아니라 이어지는 숫자가 나왔어요. 거의 맞을 때도 있고(57.7 vs 58) 크게 빗나갈 때도 있어요(97.1 vs 127).
#
# rul_pred = ____             # ← 여기만 쓰세요
# print("예측 앞 5개:", rul_pred[:5].round(1))
# print("실제 앞 5개:", yr_test.to_numpy()[:5].tolist())
#
#   [정답 보기] rul_pred = reg.predict(Xr_test)

if "rul_pred" not in globals():  # 문제 3 을 아직 안 풀었을 때를 위한 준비 줄
    rul_pred = reg.predict(Xr_test)


# #####################################################################
# 4장. 얼마나 빗나갔나 - MAE 와 RMSE, 그리고 빗나간 방향
# #####################################################################
# [설명]
#   회귀는 '맞음/틀림' 대신 '얼마나 빗나갔나(거리)' 로 채점해요.
#   MAE  = |예측 - 실제| 의 평균.  "평균 몇 사이클 빗나갔나"  → 단위가 사이클 그대로라 읽기 쉬워요.
#   RMSE = 차이를 제곱해 평균 낸 뒤 제곱근.  크게 빗나간 것에 벌점을 더 줘서 보통 MAE 보다 커요.
#   함수: mean_absolute_error(정답, 예측),  np.sqrt(mean_squared_error(정답, 예측))
#
#   빗나간 '방향' 도 중요해요.  오차 = 예측 - 실제
#     + (과대예측) 실제 20 인데 35 라고 봄 → "아직 남았네" 하고 정비를 미룸 → 고장! 위험한 실수
#     - (과소예측) 실제 35 인데 20 이라고 봄 → 일찍 정비 → 돈은 들지만 사고는 없음
#   MAE 는 절대값이라 이 방향을 지워 버려요. 그래서 과대예측 줄 수는 따로 세 둡니다(문제 아래에 미리 써 뒀어요).

# [예제] 실제 [80, 50, 100], 예측 [78, 60, 95] → 차이 2, 10, 5 → MAE = 17 ÷ 3 = 5.67
ex_actual = [80, 50, 100]
ex_guess = [78, 60, 95]
print(
    "예시: MAE",
    round(mean_absolute_error(ex_actual, ex_guess), 2),
    "/ RMSE",
    round(np.sqrt(mean_squared_error(ex_actual, ex_guess)), 2),
)  # 5.67 / 6.56

# ---------------------------------------------------------------------
# 문제 4. yr_test 와 rul_pred 로 MAE 를 구해 mae 로 만드세요.  (초급, 쓰는 줄: 1줄)
#   [힌트] 예제의 mean_absolute_error(...) 에서 이름만 바꾸기 (정답이 먼저!)
#   [나와야 할 것] MAE 12.87 / RMSE 16.73
#   읽기: 평균 약 13 사이클 빗나가요. RMSE 가 더 큰 건 크게 빗나간 줄이 섞여 있다는 뜻이에요.
#
# mae = ____                  # ← 여기만 쓰세요
# print("MAE", round(mae, 2), "/ RMSE", round(np.sqrt(mean_squared_error(yr_test, rul_pred)), 2))
#
#   [정답 보기] mae = mean_absolute_error(yr_test, rul_pred)

if "mae" not in globals():  # 문제 4 를 아직 안 풀었을 때를 위한 준비 줄 (5장에서 써요)
    mae = mean_absolute_error(yr_test, rul_pred)

err = rul_pred - yr_test.to_numpy()  # + 면 과대예측(위험), - 면 과소예측
print("과대예측", int((err > 0).sum()), "줄 / 과소예측", int((err < 0).sum()), "줄")  # 781 / 845
# 읽기: 시험용 1626줄 중 781줄을 '실제보다 오래 버틴다' 고 봤어요. 이 방향이 사고로 이어지는 쪽이에요.


# #####################################################################
# 5장. 엔진 30대의 '지금' 에 정비 등급 매기기
# #####################################################################
# [설명]
#   현장에서 궁금한 건 '지금 이 엔진을 어떻게 할까' 예요. snap 에는 엔진 30대의 지금 상태가 한 줄씩 있어요.
#   3장의 reg 로 30대의 RUL 을 예측하고, 숫자를 세 등급으로 바꿔요.
#       30 이하          즉시정비   당장 점검
#       30 초과 60 이하  계획정비   다음 일정에 잡기
#       60 초과          정상운영   그대로 운영
#   pd.cut(값, bins=경계, labels=이름) 이 숫자를 구간 이름으로 바꿔 줘요. (구간은 '왼쪽 끝 빼고 오른쪽 끝 포함')
#   직선 모델은 음수 RUL 도 낼 수 있어서, np.clip(값, 0, None) 으로 0 보다 작은 건 0 으로 잘라 둡니다.
#
#   그리고 사람에게 보낼 땐 '정비 판단 문장' 으로 써요. 네 요소: 대상 · 근거(숫자!) · 판단 · 조치
#   주의: 스냅샷 30줄은 사실 engines 표에도 들어 있는 줄이에요(원본 강의 [19]). 완전히 새 엔진이 아니라서
#         실제보다 잘 맞아 보일 수 있어요. 지금은 '등급 매기는 법' 만 익혀요.

BINS = [-np.inf, 30, 60, np.inf]  # -무한대 ~ 30 ~ 60 ~ 무한대
GRADES = ["즉시정비", "계획정비", "정상운영"]


def judgement(target, evidence, status, action):
    """정비 판단 문장 한 줄 (원본 강의와 같은 함수). 네 요소를 다 넣어야 만들어져요."""
    return f"{target}: {evidence} -> {status}. {action}"


# [예제] 25 · 30 · 45 · 80 → 30 은 '이하' 라 즉시정비에 들어가요
print("예시:", list(pd.cut([25, 30, 45, 80], bins=BINS, labels=GRADES)))
print("예시:", judgement("엔진 3", "예측 RUL 25 사이클", "즉시정비", "오늘 안에 점검"))

snap = snap.astype({"unit_id": int, "cycle": int, "RUL": int, "failure_soon": int})  # 파일에 1.0 처럼 적혀 있어서 정수로
snap_pred = np.clip(reg.predict(snap[SENSORS]), 0, None)  # 30대의 예측 RUL (음수는 0 으로)
snap["예측 RUL"] = snap_pred.round(1)

# ---------------------------------------------------------------------
# 문제 5. snap_pred 를 pd.cut 으로 세 등급으로 바꿔 snap["등급"] 열로 만드세요.  (초급, 쓰는 줄: 1줄)
#   [힌트] 예제의 pd.cut(...) 에서 [25, 30, 45, 80] 자리에 snap_pred
#   [나와야 할 것]
#       등급별 엔진 수: {'즉시정비': 7, '계획정비': 13, '정상운영': 10}
#       엔진 10: 예측 RUL 5.5 사이클(평균 오차 ±13) -> 즉시정비. 다음 운전 전에 점검
#   읽기: 근거에 MAE 를 같이 적으면 '5.5 라지만 0~18 일 수도 있다' 는 걸 읽는 사람이 알 수 있어요.
#
# snap["등급"] = ____         # ← 여기만 쓰세요
# print("등급별 엔진 수:", snap["등급"].value_counts().reindex(GRADES).to_dict())
# first = snap.sort_values("예측 RUL", kind="stable").iloc[0]  # 예측 RUL 이 가장 작은(가장 급한) 엔진
# print(judgement(f"엔진 {first['unit_id']}", f"예측 RUL {first['예측 RUL']} 사이클(평균 오차 ±{mae:.0f})",
#                 first["등급"], "다음 운전 전에 점검"))
#
#   [정답 보기] snap["등급"] = pd.cut(snap_pred, bins=BINS, labels=GRADES)
