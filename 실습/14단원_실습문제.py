# =====================================================================
#  14단원 (교재형) - 들쭉날쭉한 시간을 격자에 올리고 빈 칸 채우기
# =====================================================================
# ★ 10단원과 같은 방식이에요. 위에서 아래로 읽으면서 순서대로 푸세요.
#   - 장마다 [설명] → [예제](그대로 실행됨) → [문제]
#   - 문제 하나에 내가 쓰는 코드는 1~2줄(고급은 3줄까지). 나머지 줄은 미리 써 뒀어요.
#   - 문제는 5개: 초급 2 · 중급 2 · 고급 1. 제목 끝에 난이도가 붙어 있어요.
#
# ★ 문제 푸는 법
#   1) 문제 아래 코드 줄들(빈 `#` 줄 사이)만 선택 → Ctrl + / 로 # 를 한 번에 풀기. [정답 보기] 줄은 선택하지 마세요.
#   2) `____` 자리만 채웁니다.
#   3) 실행해서 [나와야 할 것] 과 같으면 다음 문제로!   4) 막히면 [힌트] → [정답 보기]
#
# ★ 그림은 이 파일 옆 outputs_14단원 폴더에 png 로 저장됩니다. 열어서 눈으로 확인하세요.
#
# ★ 데이터: data/22_열처리.csv (강의 14 파일과 같은 파일). 열처리 설비 한 대의 33분 기록, 188줄 4열.
#     timestamp(기록 시각) · 설비(전부 1) · 제어출력(0.35 ~ 0.8) · 소입로온도(857 ~ 862)
#   거의 10초마다 들어왔지만 시각이 조금씩 어긋나 있고, 중간중간 기록이 빠져 있어요.
#   단위와 정상 범위는 파일에 없어요. 값은 '기록된 숫자' 로만 봅니다.
import os

import matplotlib

matplotlib.use("Agg")  # 창을 띄우지 않고 파일로만 그리는 모드 (pyplot 보다 먼저)
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager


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


OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs_14단원")
os.makedirs(OUT, exist_ok=True)  # 그림 저장 폴더 만들기 (이미 있으면 그냥 넘어감)

# 한글 글꼴 설정 (안 하면 한글이 □□ 로 깨져요)
for font_name in ("Malgun Gothic", "AppleGothic", "NanumGothic"):
    if font_name in {f.name for f in font_manager.fontManager.ttflist}:
        plt.rcParams["font.family"] = font_name
        break
plt.rcParams["axes.unicode_minus"] = False

# ---------------------------------------------------------------------
# 준비 코드 (읽기만 하세요) - 표 열고 시간 인덱스 만들기 (12단원에서 배운 세 단계)
# ---------------------------------------------------------------------
raw = pd.read_csv(dp("22_열처리.csv"), encoding="utf-8-sig")  # 188줄 4열
raw["timestamp"] = pd.to_datetime(raw["timestamp"])  # STEP 1 글자 -> 시간
SENSORS = ["제어출력", "소입로온도"]  # 이 단원에서 볼 센서 두 개
df = raw.set_index("timestamp").sort_index()[
    SENSORS
]  # STEP 2 인덱스로 · STEP 3 시간순 정렬 (파일이 시간순이 아니에요)
print("준비: 기록", len(df), "줄 /", df.index[0], "~", df.index[-1])  # 188 줄


# #####################################################################
# 1장. 간격 재기 - 기록과 기록 사이가 몇 초인가
# #####################################################################
# [설명]
#   시각 인덱스.to_series().diff() 는 '바로 앞 기록과의 시간 차이' 를 줄마다 구해 줘요.
#   결과는 시간 자료(Timedelta)라서 .dt.total_seconds() 를 붙이면 숫자(초)가 됩니다.
#   .value_counts().sort_index() 로 "몇 초 간격이 몇 번" 인지 세면 측정 주기가 한눈에 보여요.
#   대부분이 10초면 측정 주기는 10초. 20초·80초처럼 크게 벌어진 건 '그 사이에 기록이 빠졌다' 는 뜻이에요.

# [예제]
_t = pd.to_datetime(
    ["2024-01-01 00:00:00", "2024-01-01 00:00:10", "2024-01-01 00:00:30"]
)
print(
    "예시: 간격(초)", _t.to_series().diff().dt.total_seconds().tolist()
)  # [nan, 10.0, 20.0] / dt 접근자를 위해 to_series()

# ---------------------------------------------------------------------
# 문제 1. (초급) df 의 기록 간격을 초 단위로 구해 gaps 로 만드세요.  (쓰는 줄: 1줄)
#   [힌트] 예제의 _t 자리에 df.index
#   [나와야 할 것] {3.0: 1, 5.0: 2, 7.0: 3, 9.0: 1, 10.0: 169, 12.0: 1, 13.0: 1, 14.0: 1, 17.0: 1, 20.0: 5, 21.0: 1, 80.0: 1}
#                  간격 187개 중 10초가 169번 → 측정 주기는 10초. 3·5·7·13초 같은 건 시각이 어긋난 기록,
#                  20초 5번은 기록을 하나 건너뛴 자리, 80초 한 번은 통째로 빈 공백이에요.
#
gaps = df.index.to_series().diff().dt.total_seconds()  # ← 여기만 쓰세요
print(
    gaps.value_counts().sort_index().to_dict()
)  # 기록 간격을 초 단위로 구해 빠진 시간대를 추정한다.


#   [정답 보기] gaps = df.index.to_series().diff().dt.total_seconds()


# #####################################################################
# 2장. 10초 격자에 올리기 - asfreq
# #####################################################################
# [설명]
#   표.asfreq("10s") 는 처음~끝 시각 사이에 10초 눈금을 빈틈없이 깔고, 눈금에 '딱 맞는' 기록만 올려요.
#   눈금에 기록이 없으면 NaN(빈 칸). 그래서 빠진 시점이 NaN 으로 드러납니다.
#   ★ 어긋난 기록(09:05:11 같은)은 눈금(09:05:10)에 딱 맞지 않아서 버려지고, 그 눈금도 NaN 이 돼요.

# [예제]
_s = pd.Series(
    [1.0, 2.0, 4.0], index=_t
)  # index(지표)에 [1.0, 2.0, 4.0]라는 이름표 부여
print(
    "예시: asfreq", _s.asfreq("10s").tolist()
)  # [1.0, 2.0, nan, 4.0]  ← 00:00:20 이 빈 칸 / _s를 10초 간격으로 해당 눈금에 해당하는 값을 뱉는다.

# ---------------------------------------------------------------------
# 문제 2. (초급) df 를 10초 격자에 올려 norm 으로 만드세요.  (쓰는 줄: 1줄)
#   [나와야 할 것] 200 22
#                  09:00:00 ~ 09:33:10 에 10초 눈금이 200개라 200줄. 그중 22칸이 빈 칸(값이 올라간 칸은 178)
#                  원본 188줄 중 10줄은 시각이 눈금에서 어긋나 버려졌어요.
#
norm = df.asfreq(
    "10s"
)  # df는 to_datetime()으로 설정된 숫자를 set_index()하고 sort_index()해서 두 열을 꺼낸 값
print(norm.to_string())
print(len(norm))
# print(len(norm), int(norm["제어출력"].isna().sum()))
#
#   [정답 보기] norm = df.asfreq("10s")


# #####################################################################
# 3장. resample 은 다르게 센다 - 그리고 크게 묶기(다운샘플링)
# #####################################################################
# [설명]
#   표.resample("10s").mean() 도 10초 눈금을 깔지만, '그 10초 칸 안에 들어온 기록' 을 모아서 평균 내요.
#   그래서 09:05:11 기록은 09:05:10~09:05:20 칸에 들어가 살아남습니다. → 빈 칸이 asfreq 보다 적어요.
#     asfreq   = 눈금에 딱 맞는 값만 (어긋나면 버림)
#     resample = 칸 안에 들어온 값을 묶어서 (어긋나도 살림)
#   resample("1min").mean() 처럼 칸을 크게 잡으면 줄 수가 확 줄어요(다운샘플링). 1분 = 10초 6개.

# [예제]
print("예시: resample", _s.resample("10s").mean().tolist())  # [1.0, 2.0, nan, 4.0]
print(
    "예시: 1분 평균",
    round(df["제어출력"].resample("1min").mean().iloc[0], 2),
    "/ 1분 칸 수",
    len(df.resample("1min").mean()),
)

# ---------------------------------------------------------------------
# 문제 3. (중급) df 를 10초 칸으로 resample 해서 평균을 내 r 로 만드세요.  (쓰는 줄: 1줄)
#   [힌트] 예제의 _s 자리에 df
#   [나와야 할 것] 200 16
#                  같은 200칸인데 빈 칸은 16개. asfreq(22개)보다 6칸 적어요 = 어긋난 기록이 칸 안에 들어가 살았어요.
#
r = df.resample("10s").mean()  #
print(r.to_string())
print(len(r), int(r["제어출력"].isna().sum()))
#
#   [정답 보기] r = df.resample("10s").mean()


# #####################################################################
# 4장. 빈 칸 채우기 - ffill 과 시간 보간
# #####################################################################
# [설명]
#   .ffill()                       빈 칸을 바로 앞 값으로 복사 (계단처럼 평평)
#   .interpolate(method="time")    앞뒤 값을 시간 비율대로 이어 줘요 (직선으로 연결)
#   센서 값이 서서히 변하면 보간이 더 그럴듯하고, 켜짐/꺼짐처럼 값이 '유지' 되는 거면 ffill 이 맞아요.

# [예제]
print("예시: ffill", _s.asfreq("10s").ffill().tolist())  # [1.0, 2.0, 2.0, 4.0]
print(
    "예시: 보간", _s.asfreq("10s").interpolate(method="time").tolist()
)  # [1.0, 2.0, 3.0, 4.0]

# ---------------------------------------------------------------------
# 문제 4. (중급) norm 의 빈 칸을 시간 보간으로 채워 restored 로 만드세요.  (쓰는 줄: 1줄)
#   [힌트] 예제 두 번째 줄에서 _s.asfreq("10s") 자리에 norm
#   [나와야 할 것] 0 0.417
#                  남은 빈 칸 0개. 80초 공백 한가운데(09:10:30)의 제어출력이 앞(0.404)과 뒤(0.43) 사이 값으로 채워졌어요.
#   [그림 확인] 44_보간복원.png 회색 선 위에 빨간 점(채운 자리) 22개가 찍혀 있으면 성공
#
restored = norm.interpolate(method="time")  # ← 여기만 쓰세요
print(
    int(restored.isna().sum().sum()),
    round(restored.loc["2024-03-01 09:10:30", "제어출력"], 3),
)
fig, ax = plt.subplots(figsize=(9, 3))
ax.plot(restored.index, restored["제어출력"], color="gray", linewidth=1)
was_na = norm["제어출력"].isna()  # 원래 빈 칸이었던 자리
ax.scatter(restored.index[was_na], restored["제어출력"][was_na], color="red", zorder=3)
ax.set_title("제어출력 시간 보간 (빨간 점 = 채운 자리)")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "44_보간복원.png"))
plt.close("all")
#
#   [정답 보기] restored = norm.interpolate(method="time")


# #####################################################################
# 5장. 빈 칸이 몇 칸씩 이어졌나 - 연속 결측과 limit
# #####################################################################
# [설명]
#   빈 칸 22개라도 '1칸씩 흩어진 22개' 와 '22칸 한 덩어리' 는 전혀 달라요. 긴 덩어리는 채우면 지어낸 값이 됩니다.
#   연속 길이를 재는 요령 (강의 14 파일과 같은 방법)
#     isna != isna.shift()      바로 윗줄과 True/False 가 바뀐 곳만 True
#     (...).cumsum()            바뀔 때마다 번호가 1씩 올라감 → 이어진 덩어리마다 같은 번호
#     isna.groupby(번호).sum()  덩어리마다 True 개수 = 그 덩어리의 빈 칸 길이
#   .interpolate(limit=2) 는 덩어리마다 앞에서부터 2칸까지만 채우고 나머지는 NaN 으로 남겨요.

# [예제]
_m = pd.Series([False, True, True, False, True])
_g = (_m != _m.shift()).cumsum()
print(
    "예시: 묶음번호", _g.tolist(), "/ 덩어리 길이", _m.groupby(_g).sum().tolist()
)  # [1,2,2,3,4] / [0,2,0,1]

# ---------------------------------------------------------------------
# 문제 5. (고급) 제어출력 빈 칸의 덩어리 번호(groups), 덩어리 길이(runs), 2칸까지만 채운 값(limited)을 만드세요.  (쓰는 줄: 3줄)
#   [힌트] 예제의 _m 자리에 isna.  limited 는 norm["제어출력"].interpolate(limit=2)
#   [나와야 할 것] 가장 긴 덩어리: 10 칸 / 길이별 덩어리 수: {1: 5, 7: 1, 10: 1} / limit=2 뒤 남은 빈 칸: 13
#                  10칸 덩어리는 2칸만 채우고 8칸, 7칸 덩어리는 5칸이 남아요. (8 + 5 = 13)  한 칸짜리 5곳은 다 채워져요.
#                  ★ 그런데 10칸(09:05:00~09:06:30) 사이엔 어긋난 원본 기록이 9개 있었어요. 진짜 공백은 7칸(80초) 쪽이에요.
#
isna = norm["제어출력"].isna()
groups = (isna != isna.shift()).cumsum()  # ← 여기 (groups)
runs = isna.groupby(groups).sum()  # ← 여기 (runs)
limited = norm["제어출력"].interpolate(limit=2)  # ← 여기 (limited)
print(
    "가장 긴 덩어리:",
    int(runs.max()),
    "칸 / 길이별 덩어리 수:",
    runs[runs > 0].value_counts().sort_index().to_dict(),
    "/ limit=2 뒤 남은 빈 칸:",
    int(limited.isna().sum()),
)

#   [정답 보기] groups = (isna != isna.shift()).cumsum()  /  runs = isna.groupby(groups).sum()  /  limited = norm["제어출력"].interpolate(limit=2)
