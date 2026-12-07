# =====================================================================
#  20단원 (교재형 · 입문) - 분류 평가: 정확도 · 혼동행렬 · 정밀도/재현율 · 임계값
# =====================================================================
# ★ 10단원과 같은 방식이에요. 위에서 아래로 읽으면서 순서대로 푸세요.
#   - 장마다 [설명] → [예제](그대로 실행됨) → [문제]
#   - 문제 하나에 내가 쓰는 코드는 1줄. 나머지 줄은 미리 써 뒀어요.
#   - 17~19단원(머신러닝)을 아직 안 배웠어도 풀 수 있어요. 모델은 미리 학습해 두었고, 우리는 '채점' 만 합니다.
#
# ★ 문제 푸는 법
#   1) 문제 아래 코드 줄들(빈 `#` 줄 사이)만 선택 → Ctrl + / 로 # 를 한 번에 풀기. [정답 보기] 줄은 선택하지 마세요.
#   2) `____` 자리 한 곳만 채웁니다.
#   3) 실행해서 [나와야 할 것] 과 같으면 다음 문제로!   4) 막히면 [힌트] → [정답 보기]
#
# ★ 이 단원은 그림을 그리지 않아요. 숫자만 찍습니다.
# ★ scikit-learn 이 없으면 `pip install scikit-learn`. ([나와야 할 것] 은 1.9.1 로 확인)
import os

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score,
                             precision_score, recall_score)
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


df = pd.read_csv(dp("28_cmapss_fd001_sample.csv"))  # 엔진 센서 표 1000줄 8열

# 표 생김새
#    sensor_2 ~ sensor_15  센서 6개 (단위는 파일에 없음)
#    RUL                   남은 수명(사이클). 0 ~ 149
#    failure_soon          정답. RUL 이 30 이하면 1(고장임박), 아니면 0(정상)
#
# 미리 해 둔 것 (17~19단원에서 자세히 배워요. 지금은 '이런 게 있구나' 만)
#    X = 센서 6개(문제지),  y = failure_soon(정답지)
#    1000줄 중 70%(700줄)로 모델(랜덤 포레스트)을 공부시키고, 남은 30%(300줄)로 시험을 봐요.
#    y_test = 시험 300줄의 정답,  y_pred = 모델이 낸 답안(0 또는 1)   ← 이 단원은 이 둘을 채점합니다
feature_cols = ["sensor_2", "sensor_3", "sensor_4", "sensor_7", "sensor_11", "sensor_15"]
X = df[feature_cols]
y = df["failure_soon"]
Xtr, X_test, ytr, y_test = train_test_split(X, y, test_size=0.3, random_state=42)
model = RandomForestClassifier(random_state=42).fit(Xtr, ytr)
y_pred = model.predict(X_test)
print("시험", len(y_test), "줄 중 정답 1(고장임박):", int(y_test.sum()), "줄")  # 300 줄 중 60 줄


# #####################################################################
# 1장. 정확도 - 몇 개 맞혔나
# #####################################################################
# [설명]
#   분류 = 정해진 갈래(0 또는 1) 중 하나를 맞히는 일.
#   정확도(accuracy) = 맞힌 개수 ÷ 전체 개수.  accuracy_score(정답, 예측) 이 계산해 줘요.
#   ★ 순서는 항상 (정답, 예측). 이 단원의 모든 채점 함수가 같아요.

# [예제] 설비 6대. 정답과 예측이 같은 건 1·2·4·5·6번 → 5/6
ex_true = [0, 0, 1, 1, 0, 1]
ex_pred = [0, 0, 0, 1, 0, 1]
print("예시: 정확도", round(accuracy_score(ex_true, ex_pred), 3))  # 0.833

# ---------------------------------------------------------------------
# 문제 1. 정답 y_test 와 예측 y_pred 로 정확도를 소수 셋째 자리까지 찍으세요.  (초급, 쓰는 줄: 1줄)
#   [힌트] 예제에서 ex_true → y_test,  ex_pred → y_pred
#   [나와야 할 것] 0.87   (300줄 중 261줄 맞힘! ...정말 좋은 걸까요? 2장에서 확인)
#
# print(____)                 # ← 여기만 쓰세요
#
#   [정답 보기] print(round(accuracy_score(y_test, y_pred), 3))


# #####################################################################
# 2장. 정확도의 함정 - '전부 정상' 이라고만 해도 높다
# #####################################################################
# [설명]
#   고장임박은 시험 300줄 중 60줄(20%)뿐이에요. 한쪽이 훨씬 많은 걸 '불균형' 이라고 해요.
#   이럴 땐 아무 생각 없이 "전부 0(정상)!" 이라고만 해도 정확도가 높게 나와요.
#   이렇게 '아무것도 안 하는 예측' 의 점수를 베이스라인(기준선)이라 하고, 내 모델은 적어도 이걸 넘어야 해요.
#   np.zeros(개수, dtype=int) 는 0 만 개수만큼 든 배열이에요.

# [예제] 10대 중 고장 1대. 전부 0 이라고 하면 9/10 = 0.9 인데, 고장은 하나도 못 잡았어요.
ex_true10 = [0, 0, 0, 0, 0, 0, 0, 0, 0, 1]
print("예시: 전부 정상 정확도", accuracy_score(ex_true10, np.zeros(10, dtype=int)))  # 0.9

# ---------------------------------------------------------------------
# 문제 2. '전부 정상' 예측 all_zero 의 정확도를 소수 셋째 자리까지 찍으세요.  (초급, 쓰는 줄: 1줄)
#   [힌트] 문제 1 의 y_pred 자리에 all_zero
#   [나와야 할 것] 0.8   ← 문제 1 의 0.87 과 겨우 0.07 차이! 정확도 하나로는 잘했는지 알 수 없어요.
#
# all_zero = np.zeros(len(y_test), dtype=int)
# print(____)                 # ← 여기만 쓰세요
#
#   [정답 보기] print(round(accuracy_score(y_test, all_zero), 3))


# #####################################################################
# 3장. 혼동행렬 - 맞고 틀린 걸 네 칸으로
# #####################################################################
# [설명]
#   confusion_matrix(정답, 예측) 은 2x2 표를 줘요.  세로(줄) = 실제,  가로(칸) = 예측
#                      예측 0(정상)     예측 1(고장임박)
#       실제 0(정상)    TN (맞게 정상)    FP (헛경보)        ← 괜히 멈춰서 비용
#       실제 1(고장)    FN (놓침!)        TP (잡았다)        ← FN 이 가장 위험한 실수
#   .ravel() 을 붙이면 tn, fp, fn, tp 순서로 네 숫자를 한 줄로 꺼내 줘요.

# [예제] 1장의 설비 6대 → [[3 0] [1 2]] : 정상 3대 맞힘, 헛경보 0, 놓침 1대(3번), 잡음 2대
print("예시: 혼동행렬")
print(confusion_matrix(ex_true, ex_pred))

# ---------------------------------------------------------------------
# 문제 3. y_test 와 y_pred 의 혼동행렬을 cm 으로 만드세요.  (초급, 쓰는 줄: 1줄)
#   [힌트] 예제의 confusion_matrix(...) 에서 이름만 바꾸기
#   [나와야 할 것]
#       [[225  15]
#        [ 24  36]]
#       tn, fp, fn, tp = [225, 15, 24, 36]
#   읽기: 고장임박 60대(24+36) 중 36대만 잡고 24대를 놓쳤어요. 정확도 87% 뒤에 숨어 있던 사실!
#
# cm = ____                   # ← 여기만 쓰세요
# print(cm)
# print("tn, fp, fn, tp =", cm.ravel().tolist())
#
#   [정답 보기] cm = confusion_matrix(y_test, y_pred)


# #####################################################################
# 4장. 정밀도와 재현율 (그리고 F1)
# #####################################################################
# [설명]
#   정밀도(precision) = TP ÷ (TP + FP)  "고장이라고 경보 낸 것 중 진짜 고장" 비율 → 경보를 믿어도 되나?
#   재현율(recall)    = TP ÷ (TP + FN)  "진짜 고장 중 잡아낸 것" 비율           → 고장을 몇 % 잡나?
#   F1                = 두 숫자를 하나로 묶은 점수(조화평균). 둘 중 낮은 쪽에 끌려가요.
#   함수: precision_score(정답, 예측) · recall_score(정답, 예측) · f1_score(정답, 예측)
#   설비 정비에선 '놓침(FN)' 이 사고로 이어져서 보통 재현율을 먼저 봐요.

# [예제 1] 설비 6대: TP 2, FP 0, FN 1 → 정밀도 2/2 = 1.0, 재현율 2/3 = 0.667
print("예시: 정밀도", precision_score(ex_true, ex_pred), "/ 재현율", round(recall_score(ex_true, ex_pred), 3))

# [예제 2] 같은 채점 도구는 '소리로 이상 찾기(이상탐지)' 에도 그대로 써요.
#   설비 소리 800줄(28_mimii_features_sample.csv). label 이 정답(1 = 이상).
#   IsolationForest 는 '튀는 줄' 을 -1 로 표시하는 모델이에요(18단원). -1 을 1(이상)로 바꿔서 채점합니다.
sound = pd.read_csv(dp("28_mimii_features_sample.csv"))
iso_pred = (IsolationForest(contamination=0.1, random_state=42)
            .fit_predict(sound[["rms", "spectral_centroid", "zero_crossing_rate"]]) == -1).astype(int)
print("예시(소리): 이상", int(sound["label"].sum()), "개 중 경보", int(iso_pred.sum()), "개 | 재현율",
      round(recall_score(sound["label"], iso_pred), 3), "· 정밀도", round(precision_score(sound["label"], iso_pred), 3))
# 173 개 중 경보 80 개 | 재현율 0.254 · 정밀도 0.55  → 경보를 80개만 내라고 했으니(10%) 이상 대부분을 놓쳐요

# 엔진 모델의 정밀도와 F1 은 미리 찍어 둘게요.
print("정밀도:", round(precision_score(y_test, y_pred), 3), "/ F1:", round(f1_score(y_test, y_pred), 3))  # 0.706 / 0.649

# ---------------------------------------------------------------------
# 문제 4. y_test 와 y_pred 의 재현율을 소수 셋째 자리까지 찍으세요.  (초급, 쓰는 줄: 1줄)
#   [힌트] 예제 1 의 recall_score(...) 에서 이름만 바꾸기.  손으로 하면 36 ÷ (36 + 24)
#   [나와야 할 것] 0.6   ← 고장임박 10대 중 6대만 잡아요. 경보는 70% 믿을 만한데(정밀도), 놓치는 게 많아요.
#
# print(____)                 # ← 여기만 쓰세요
#
#   [정답 보기] print(round(recall_score(y_test, y_pred), 3))


# #####################################################################
# 5장. 임계값 - 기준선을 옮기면 숫자가 바뀐다
# #####################################################################
# [설명]
#   모델은 0/1 만 내는 게 아니라 '고장일 확률'(0 ~ 1)도 낼 수 있어요.  model.predict_proba(X_test)[:, 1]
#   임계값(threshold) = '이 확률 이상이면 고장이라고 하자' 는 기준선.  (proba >= 기준선).astype(int) 로 0/1 을 만들어요.
#   기준선을 내리면 → 경보를 더 많이 냄 → 재현율↑(덜 놓침)  정밀도↓(헛경보 늘어남)
#   기준선을 올리면 → 반대.  둘을 동시에 올리긴 어려워서 '무엇이 더 비싼 실수인가' 로 골라요.
#   (.astype(int) 는 True/False 를 1/0 으로 바꿔 줘요)

proba = model.predict_proba(X_test)[:, 1]  # 시험 300줄마다 '고장일 확률'
print("확률 앞 5개:", proba[:5])  # [0.02 0.   0.03 0.76 0.31]

# [예제] 기준선을 0.7 로 올리면: 경보가 줄어 재현율은 떨어지고 정밀도는 올라가요.
ex_pred_up = (proba >= 0.7).astype(int)
print("예시: 0.7 → 경보", int(ex_pred_up.sum()), "건 | 재현율", round(recall_score(y_test, ex_pred_up), 3),
      "· 정밀도", round(precision_score(y_test, ex_pred_up), 3))  # 27건 | 0.383 · 0.852

# ---------------------------------------------------------------------
# 문제 5. 기준선을 0.3 으로 내린 예측 pred_03 을 만드세요.  (초급, 쓰는 줄: 1줄)
#   [힌트] 예제의 ex_pred_up 만드는 줄에서 0.7 → 0.3
#   [나와야 할 것] 0.3 → 경보 86 건 | 재현율 0.817 · 정밀도 0.57
#   읽기: 모델 기본 답(y_pred: 재현율 0.6 · 정밀도 0.706)보다 고장을 훨씬 많이 잡지만, 헛경보도 늘었어요.
#         어느 기준선이 '정답' 인 게 아니라, 놓침과 헛경보 중 무엇이 더 비싼지로 정하는 '정책' 이에요.
#
# pred_03 = ____              # ← 여기만 쓰세요
# print("0.3 → 경보", int(pred_03.sum()), "건 | 재현율", round(recall_score(y_test, pred_03), 3),
#       "· 정밀도", round(precision_score(y_test, pred_03), 3))
#
#   [정답 보기] pred_03 = (proba >= 0.3).astype(int)
