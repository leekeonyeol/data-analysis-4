# =====================================================================
#  19단원 (교재형 · 입문) - 고장 임박 예측: RUL 로 정답 만들기 + 랜덤 포레스트
# =====================================================================
# ★ 17·18단원과 같은 방식이에요. 위에서 아래로 읽으면서 순서대로 푸세요.
#   - 장마다 [설명] → [예제](그대로 실행됨) → [문제]
#   - 문제 하나에 내가 쓰는 코드는 1줄. 나머지 줄은 미리 써 뒀어요.
#   - 아직 수업 전이라도 괜찮아요. [예제]를 거의 그대로 따라 쓰면 풀립니다.
#
# ★ 문제 푸는 법
#   1) 문제 아래 코드 줄들(빈 `#` 줄 사이)만 선택 → Ctrl + / 로 # 를 한 번에 풀기. [정답 보기] 줄은 선택하지 마세요.
#   2) `____` 자리 한 곳만 채웁니다.
#   3) 실행해서 [나와야 할 것] 과 같으면 다음 문제로!   4) 막히면 [힌트] → [정답 보기]
#   ★ 문제는 앞 문제의 결과를 이어서 써요. 꼭 1번부터 순서대로!
#
# ★ scikit-learn 이 없으면 `pip install scikit-learn`.
#   [나와야 할 것] 숫자는 scikit-learn 1.9.1 기준이에요. 다른 판에서는 조금 다를 수 있어요.
import os

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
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


df = pd.read_csv(dp("27_cmapss_fd001_sample.csv"))  # NASA 터보팬 엔진 20대의 사이클 기록, 3614줄 9열

# 표 생김새 (원본 19단원과 같은 표)
#    unit_id      엔진 번호 1~20
#    cycle        운전 회차(사이클). 1 부터 시작해서, 엔진마다 '마지막 줄 = 고장 난 때'
#    sensor_2 ~ sensor_15   센서 6개 (2·3·4·7·11·15번)
#    RUL          남은 수명. 이미 들어 있어요 (1장에서 맞는지 검산합니다)
#    ★ 단위와 센서 이름은 파일에 없어요. 값은 '기록된 숫자' 로만 봅니다.
features = ["sensor_2", "sensor_3", "sensor_4", "sensor_7", "sensor_11", "sensor_15"]
SEED = 42  # 무작위 고정값. 이걸 정해야 매번 같은 결과가 나와요


# #####################################################################
# 1장. RUL(남은 수명) 검산하기
# #####################################################################
# [설명]
#   RUL = Remaining Useful Life = "고장까지 몇 사이클 남았나"
#   엔진마다 마지막 사이클에 고장 나니까,   RUL = (그 엔진의 마지막 사이클) - (지금 사이클)
#   표에 RUL 열이 이미 있지만, 정말 이 식대로인지 직접 계산해서 맞춰 봐요. (원본 강의 [3] 과 같아요)
#   df.groupby("unit_id")["cycle"].transform("max") 는
#     "엔진별 최댓값" 을 구해서, 줄 수를 원래 표와 똑같이(3614줄) 맞춰 돌려줘요.
#     (.max() 만 쓰면 엔진 20개짜리 결과가 나와서 줄끼리 뺄셈을 못 해요)

# [예제]  엔진 1 은 3사이클, 엔진 2 는 2사이클 돌고 고장
_toy = pd.DataFrame({"unit": [1, 1, 1, 2, 2], "cycle": [1, 2, 3, 1, 2]})
_rul = _toy.groupby("unit")["cycle"].transform("max") - _toy["cycle"]
print("예시: RUL", _rul.tolist())  # [2, 1, 0, 1, 0]  ← 마지막 줄은 0 (지금 고장)

# ---------------------------------------------------------------------
# 문제 1-1. RUL 을 직접 계산해 df["RUL_calc"] 열을 만드세요.  (쓰는 줄: 1줄)  (초급)
#   [힌트] 예제의 _toy → df,  "unit" → "unit_id"  ("cycle" 은 이름이 같아요)
#   [나와야 할 것] 146 0 True   ← 엔진 1 의 첫 줄은 146사이클 남음, 가장 작은 값은 0(고장 시점),
#                               3614줄 전부 표의 RUL 과 같아요
#
# df["RUL_calc"] = ____       # ← 여기만 쓰세요
# print(df["RUL_calc"].iloc[0], df["RUL_calc"].min(), (df["RUL_calc"] == df["RUL"]).all())
#
#   [정답 보기] df["RUL_calc"] = df.groupby("unit_id")["cycle"].transform("max") - df["cycle"]


# #####################################################################
# 2장. 정답(라벨) 만들기 - RUL 30 이하면 '곧 고장'(failure_soon)
# #####################################################################
# [설명]
#   표에는 '곧 고장' 표시가 없어요. 그래서 정답을 우리가 정해요: RUL 이 30 이하면 1, 아니면 0.
#   (df["RUL"] <= 30) 은 True/False 열 → .astype(int) 를 붙이면 1/0 열이 돼요.
#   ★ 30 은 사람이 정한 숫자예요. 20 이나 50 으로 바꾸면 정답 자체가 달라져요.

# [예제]
print("예시:", (_rul <= 1).astype(int).tolist())  # [0, 1, 1, 1, 1]

# ---------------------------------------------------------------------
# 문제 2-1. RUL 이 30 이하면 1, 아니면 0 인 df["failure_soon"] 열을 만드세요.  (쓰는 줄: 1줄)  (초급)
#   [힌트] 예제의 _rul → df["RUL"],  1 → 30
#   [나와야 할 것] {0: 2994, 1: 620}   ← 1 이 겨우 17.2%. 늘 0 이라고만 해도 82.8% 맞는 '불균형' 표예요
#
# df["failure_soon"] = ____    # ← 여기만 쓰세요
# print(df["failure_soon"].value_counts().to_dict())
#
#   [정답 보기] df["failure_soon"] = (df["RUL"] <= 30).astype(int)


# #####################################################################
# 3장. 학습용 / 평가용 나누기
# #####################################################################
# [설명]
#   시험 문제를 미리 보고 공부하면 점수가 높아도 실력이 아니죠. 모델도 같아요.
#   그래서 표를 학습용(80%)과 평가용(20%)으로 나누고, 평가용은 학습 때 절대 안 보여 줘요.
#     X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=SEED, stratify=y)
#       돌려받는 순서: X학습, X평가, y학습, y평가   (순서 틀리면 큰일!)
#       stratify=y : 학습용·평가용 모두 0 과 1 의 비율을 원래 표와 비슷하게 맞춰 줘요
#   ★ RUL 은 피처(X)에 넣으면 안 돼요. RUL 로 정답을 만들었으니 넣으면 '정답지 보고 푸는' 셈(누수)이에요.

# [예제]  10줄 → 학습 8줄, 평가 2줄
_Xe = pd.DataFrame({"a": range(10)})
_ye = pd.Series([0] * 7 + [1] * 3)
_Xtr, _Xte, _ytr, _yte = train_test_split(_Xe, _ye, test_size=0.2, random_state=SEED, stratify=_ye)
print("예시:", _Xtr.shape, _Xte.shape)  # (8, 1) (2, 1)

# ---------------------------------------------------------------------
# 문제 3-1. X, y 를 학습용 80% · 평가용 20% 로 나누세요.  (쓰는 줄: 1줄)  (초급)
#   [힌트] 예제의 train_test_split 줄에서 _Xe → X,  _ye → y (stratify 자리도!),  받는 이름은 _ 를 뺀 X_train …
#   [나와야 할 것] (2891, 6) (723, 6)
#
# X = df[features]
# y = df["failure_soon"]
# X_train, X_test, y_train, y_test = ____     # ← 여기만 쓰세요
# print(X_train.shape, X_test.shape)
#
#   [정답 보기] X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=SEED, stratify=y)


# #####################################################################
# 4장. 랜덤 포레스트 학습(fit)과 채점(score)
# #####################################################################
# [설명]
#   결정 트리 = "sensor_7 이 553 보다 큰가?" 같은 질문을 이어 붙여 답하는 나무 한 그루.
#   랜덤 포레스트 = 조금씩 다르게 자란 나무 100그루가 '다수결' 로 답하기. 한 그루보다 덜 흔들려요.
#     model = RandomForestClassifier(n_estimators=100, random_state=SEED)   n_estimators = 나무 수
#     model.fit(X_train, y_train)    ← 학습은 학습용으로만!
#     model.score(X_test, y_test)    ← 채점은 평가용으로
#   ★ 17단원의 교훈: 점수를 보면 "늘 0 이라고만 하면 몇 점?" 과 꼭 나란히 놓으세요.

# [예제]
_rf = RandomForestClassifier(n_estimators=10, random_state=SEED).fit(_Xe, _ye)
print("예시: a=1 이면?", _rf.predict(pd.DataFrame({"a": [1]})).tolist(), " a=9 이면?", _rf.predict(pd.DataFrame({"a": [9]})).tolist())  # [0] [1]

# ---------------------------------------------------------------------
# 문제 4-1. 만들어 둔 model 을 학습용(X_train, y_train)으로 학습시키세요.  (쓰는 줄: 1줄)  (초급)
#   [힌트] model.fit(학습용 X, 학습용 y)
#   [나와야 할 것]
#       모델 정확도 0.936
#       늘 0 이라고 할 때 0.828
#   ★ 0.828 → 0.936. 공짜 점수보다 10.8%p 높으니 뭔가 배우긴 했어요.
#   주의: 줄 단위로 섞어 나눠서, 같은 엔진의 바로 옆 사이클이 학습용과 평가용에 같이 들어가 있어요.
#     처음 보는 엔진에서는 이 점수보다 낮게 나올 수 있어요.
#
# model = RandomForestClassifier(n_estimators=100, random_state=SEED)
# ____                        # ← 여기만 쓰세요
# print("모델 정확도", round(model.score(X_test, y_test), 3))
# print("늘 0 이라고 할 때", round((y_test == 0).mean(), 3))
#
#   [정답 보기] model.fit(X_train, y_train)


# #####################################################################
# 5장. 중요도 - 숲이 어떤 센서를 많이 봤나
# #####################################################################
# [설명]
#   model.feature_importances_ 는 센서마다 "판단에 얼마나 쓰였나" 를 숫자로 줘요. 다 더하면 1.
#   숫자만 있으면 어느 센서인지 모르니 pd.Series(숫자들, index=센서이름) 로 이름표를 붙여요.
#   ★ 중요도가 높다 = 이 모델이 많이 썼다. "이 센서가 고장 원인이다" 라는 뜻은 아니에요.

# [예제]
print("예시:", pd.Series([0.7, 0.3], index=["온도", "진동"]).to_dict())

# ---------------------------------------------------------------------
# 문제 5-1. 중요도에 features 이름표를 붙여 imp 로 만드세요.  (쓰는 줄: 1줄)  (초급)
#   [힌트] 예제의 [0.7, 0.3] → model.feature_importances_,  ["온도", "진동"] → features
#   [나와야 할 것] {'sensor_7': 0.287, 'sensor_15': 0.2, 'sensor_2': 0.167, 'sensor_11': 0.152, 'sensor_4': 0.129, 'sensor_3': 0.066}
#   ★ sensor_7 이 1등, sensor_15 가 2등. 정비 담당자에게 "sensor_7 부터 지켜보세요" 라고 말할 근거가 돼요.
#
# imp = ____                  # ← 여기만 쓰세요
# print(imp.sort_values(ascending=False).round(3).to_dict())
#
#   [정답 보기] imp = pd.Series(model.feature_importances_, index=features)
