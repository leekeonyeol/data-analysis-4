# =====================================================================
#  15단원 (교재형) - 상태 변화 추적과 다중 센서: 한 센서의 흐름 → 여러 센서의 관계
# =====================================================================
# ★ 10·14단원과 같은 방식이에요. 위에서 아래로 읽으면서 순서대로 푸세요.
#   - 장마다 [설명] → [예제](그대로 실행됨) → [문제]
#   - 문제 하나에 내가 쓰는 코드는 1~2줄(고급은 3줄까지). 나머지 줄은 미리 써 뒀어요.
#   - 문제는 5개: 초급 2 · 중급 2 · 고급 1. 제목 끝에 난이도가 붙어 있어요.
#
# ★ 문제 푸는 법
#   1) 문제 아래 코드 줄들(빈 `#` 줄 사이)만 선택 → Ctrl + / 로 # 를 한 번에 풀기. [정답 보기] 줄은 선택하지 마세요.
#   2) `____` 자리만 채웁니다.
#   3) 실행해서 [나와야 할 것] 과 같으면 다음 문제로!   4) 막히면 [힌트] → [정답 보기]
#
# ★ 그림은 이 파일 옆 outputs_15단원 폴더에 png 로 저장됩니다. 열어서 눈으로 확인하세요.
#
# ★ 데이터: 강의 15 파일과 같은 두 파일을 씁니다.
#   data/23_cmapss_fd001_sample.csv     NASA 엔진 자료(C-MAPSS) 5대 분량. 1036줄 8열.
#     unit_number(엔진 번호 1~5) · time_cycles(작동 회차) · sensor_2 · sensor_3 · sensor_4 · sensor_7 · sensor_11 · sensor_15
#   data/23_cmapss_unit1_timestamp.csv  위 표의 엔진 1 에 시각을 입힌 것 (1 사이클 = 1시간). 192줄 9열.
#   센서 단위·이름표는 파일에 없어요. 값은 '기록된 숫자' 로만 봅니다.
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


OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs_15단원")
os.makedirs(OUT, exist_ok=True)  # 그림 저장 폴더 만들기 (이미 있으면 그냥 넘어감)

# 한글 글꼴 설정 (안 하면 한글이 □□ 로 깨져요)
for font_name in ("Malgun Gothic", "AppleGothic", "NanumGothic"):
    if font_name in {f.name for f in font_manager.fontManager.ttflist}:
        plt.rcParams["font.family"] = font_name
        break
plt.rcParams["axes.unicode_minus"] = False

# ---------------------------------------------------------------------
# 준비 코드 (읽기만 하세요)
# ---------------------------------------------------------------------
df = pd.read_csv(dp("23_cmapss_fd001_sample.csv"), encoding="utf-8-sig")  # 엔진 5대 1036줄 8열
u2 = df[df["unit_number"] == 2].sort_values("time_cycles").reset_index(drop=True)  # 엔진 2 만 287줄 (1~3장·5장)
SENSORS = ["sensor_2", "sensor_3", "sensor_4", "sensor_7", "sensor_11", "sensor_15"]  # 5장에서 함께 볼 센서 여섯

ts = pd.read_csv(dp("23_cmapss_unit1_timestamp.csv"), encoding="utf-8-sig")  # 엔진 1 에 시각을 입힌 표 (4장)
ts["timestamp"] = pd.to_datetime(ts["timestamp"])  # 글자 -> 시간
ts = ts.set_index("timestamp")  # 시각을 인덱스로
print("준비: 엔진 2", len(u2), "줄 / 엔진 1 시각표", len(ts), "줄", ts.index[0], "~", ts.index[-1])


# #####################################################################
# 1장. 이동평균 - 흔들림을 걷어 내고 방향 보기
# #####################################################################
# [설명]
#   열.rolling(10).mean() = 나 포함 '최근 10개' 의 평균. 한 칸씩 밀면서 계속 계산해요.
#   잔물결은 지워지고 큰 방향(추세)만 남아요. 창(10)이 클수록 더 매끈하지만 변화에 늦게 반응합니다.
#   ★ 처음 9줄은 10개가 안 모여서 NaN 이에요. 줄 수는 원래와 같아요 (resample 과 다른 점).

# [예제]
print("예시: 창 3 이동평균", pd.Series([1, 2, 3, 4, 5]).rolling(3).mean().tolist())  # [nan, nan, 2.0, 3.0, 4.0]

# ---------------------------------------------------------------------
# 문제 1. (초급) u2 의 sensor_3 에 창 10 이동평균을 걸어 u2["ma10"] 열로 넣으세요.  (쓰는 줄: 1줄)
#   [나와야 할 것] 9 1591.52 1633.94
#                  NaN 9개. 10번째 줄(처음 10개 평균)보다 마지막 값이 42 넘게 올라 있어요 → 오르는 추세
#
# u2["ma10"] = u2["sensor_3"].rolling(10).mean()                        # ← 여기만 쓰세요
# print(int(u2["ma10"].isna().sum()), round(u2["ma10"].iloc[9], 2), round(u2["ma10"].iloc[-1], 2))

#   [정답 보기] u2["ma10"] = u2["sensor_3"].rolling(10).mean()


# #####################################################################
# 2장. 이동표준편차 - 흔들림이 커지는가
# #####################################################################
# [설명]
#   .rolling(10).std() = 최근 10개가 얼마나 들쭉날쭉한지. 이동평균이 '방향' 이면 이건 '흔들림' 이에요.
#   앞쪽(처음 상태)과 뒤쪽(끝 무렵)의 평균 흔들림을 비교하면, 상태가 불안정해졌는지 숫자 하나로 말할 수 있어요.
#     앞쪽 = .iloc[10:50]  (NaN 9줄을 건너뛰고 40줄)      뒤쪽 = .iloc[150:]  (151번째 줄부터 끝까지, 강의와 같은 기준)

# [예제]
print("예시: 창 3 이동표준편차", pd.Series([1, 1, 1, 5, 1]).rolling(3).std().round(2).tolist())  # [nan, nan, 0.0, 2.31, 2.31]

# ---------------------------------------------------------------------
# 문제 2. (초급) sensor_3 의 창 10 이동표준편차를 u2["std10"] 열로 넣으세요.  (쓰는 줄: 1줄)
#   [힌트] 문제 1 에서 .mean() 만 .std() 로
#   [나와야 할 것] 앞쪽 5.537 / 뒤쪽 9.53 / 1.72 배
#                  뒤쪽이 더 흔들려요. '약 2배' 로 읽기 쉽지만 나눠 보면 1.72배. 리포트엔 잰 값을 적어요.
#
# u2["std"] = u2["sensor_3"].rolling(10).std()                   # ← 여기만 쓰세요
# early = u2["std10"].iloc[10:50].mean()
# late = u2["std10"].iloc[150:].mean()
# print("앞쪽", round(early, 3), "/ 뒤쪽", round(late, 3), "/", round(late / early, 2), "배")
#
#   [정답 보기] u2["std10"] = u2["sensor_3"].rolling(10).std()


# #####################################################################
# 3장. 잔차로 변화점 찾기
# #####################################################################
# [설명]
#   잔차 = 원본 - 이동평균.  '평소 흐름' 에서 얼마나 벗어났나예요.
#   잔차의 절댓값이 '잔차 표준편차의 2배' 를 넘는 줄을 변화점(튀는 점)으로 봅니다.
#     resid.abs() > thr   → 줄마다 True/False.  .sum() 하면 True 개수(변화점 수)
#   ★ 기준(2배)을 바꾸면 개수도 바뀌어요. 숫자를 말할 때 기준을 같이 말하세요.

# [예제]
_x = pd.Series([0.1, -0.2, 0.1, 3.0, -0.1, 0.2])
print("예시: 기준 넘은 줄", (_x.abs() > 2 * _x.std()).tolist())  # 3.0 하나만 True

# ---------------------------------------------------------------------
# 문제 3. (중급) 잔차가 기준(thr)을 넘는 줄을 u2["is_change"] 열(True/False)로 넣으세요.  (쓰는 줄: 1줄)
#   [힌트] 예제의 _x 자리에 resid, 2 * _x.std() 자리에 thr
#   [나와야 할 것] 기준 16.292 / 변화점 13 개 / 후반에 있는 것 13 개
#                  변화점 13개가 전부 후반(가운데 사이클 144 이후)에 있어요. 가장 이른 게 177 사이클이에요.
#   [그림 확인] 33_변화점.png 회색 원본 위에 파란 이동평균, 빨간 점 13개가 전부 오른쪽 절반에 있으면 성공
#
resid = u2["sensor_3"] - u2["ma10"]
thr = 2 * resid.std()
u2["is_change"] = (resid.abs() > thr)                        # ← 여기만 쓰세요
half = u2["time_cycles"].median()  # 가운데 사이클 (강의와 같은 기준)
print("기준", round(thr, 3), "/ 변화점", int(u2["is_change"].sum()), "개 / 후반에 있는 것", int((u2["is_change"] & (u2["time_cycles"] > half)).sum()), "개")
fig, ax = plt.subplots(figsize=(9, 3))
ax.plot(u2["time_cycles"], u2["sensor_3"], color="lightgray")
ax.plot(u2["time_cycles"], u2["ma10"], color="blue")
ax.scatter(u2["time_cycles"][u2["is_change"]], u2["sensor_3"][u2["is_change"]], color="red", zorder=3)
ax.set_title("엔진 2 sensor_3 - 이동평균과 변화점")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "33_변화점.png"))
plt.close("all")
#
#   [정답 보기] u2["is_change"] = resid.abs() > thr


# #####################################################################
# 4장. 시각 인덱스와 resample - 하루 단위로 묶기
# #####################################################################
# [설명]
#   준비 코드의 ts 는 23_cmapss_unit1_timestamp.csv, 엔진 1 에 시각을 입힌 표예요 (1 사이클 = 1시간, 192시간 = 8일).
#   시각이 인덱스라서 resample 을 쓸 수 있어요. ("D" = 하루, "6h" = 6시간)
#     ts["sensor_3"].resample("D").mean()   하루씩 묶어 평균 → 8줄
#   rolling 은 줄 수가 그대로, resample 은 묶어서 확 줄어요. 사이클 표(u2)에는 시각이 없어서 resample 이 안 돼요(TypeError).

# [예제]
print("예시: 6시간 평균 칸 수", len(ts["sensor_3"].resample("6h").mean()))  # 32

# ---------------------------------------------------------------------
# 문제 4. (중급) ts 의 sensor_3 을 하루 단위 '최댓값' 으로 묶어 daily_max 로 만드세요.  (쓰는 줄: 1줄)
#   [힌트] resample("D") 뒤에 .mean() 대신 .max()
#   [나와야 할 것] 8 [1613.5, 1604.9, 1606.8, 1612.2, 1612.2, 1621.5, 1636.5, 1671.1]
#                  마지막 날 최댓값이 1671.1. 하루 평균(1628.5)만 보면 이 튀는 값이 안 보여요. 설비에선 최댓값이 중요할 때가 많아요.
#
daily_max =ts["sensor_3"].resample("D").max()            # ← 여기만 쓰세요
print(len(daily_max), daily_max.round(1).tolist())
#
#   [정답 보기] daily_max = ts["sensor_3"].resample("D").max()


# #####################################################################
# 5장. 여러 센서 함께 보기 - 정규화와 상관
# #####################################################################
# [설명]
#   센서마다 값의 크기가 달라요(sensor_15 는 8 근처, sensor_3 은 1590 근처). 그대로 겹치면 작은 센서는 납작해져요.
#   0~1 정규화 = (값 - 최소) / (최대 - 최소).  모든 센서가 0~1 로 맞춰져서 한 그림에 겹쳐 볼 수 있어요.
#   표.corr() 는 모든 센서 쌍의 상관을 표로. 대각선(자기 자신)은 늘 1 이라 '가장 강한 쌍' 을 찾을 땐 빼야 해요.
#     np.eye(6, dtype=bool)      대각선만 True 인 6x6 표
#     corr.where(~np.eye(...))   대각선을 NaN 으로 가림 (~ 는 True/False 뒤집기)
#     .abs().stack().idxmax()    절댓값이 가장 큰 칸의 (행 이름, 열 이름)
#   ★ 상관이 크다고 한쪽이 원인이라는 뜻은 아니에요. 둘 다 '사이클이 갈수록 같이 변해서' 클 수도 있어요.

# [예제] 00_예시_정규화.png  여섯 센서를 0~1 로 맞추고 창 10 이동평균을 걸어 겹친 그림
n6 = (u2[SENSORS] - u2[SENSORS].min()) / (u2[SENSORS].max() - u2[SENSORS].min())
print("예시: 정규화 최소", n6.min().tolist(), "/ 최대", n6.max().tolist())
_fig, _ax = plt.subplots(figsize=(9, 4))
for _c in SENSORS:
    _ax.plot(u2["time_cycles"], n6[_c].rolling(10).mean(), label=_c)
_ax.legend()
_ax.set_title("엔진 2 센서 여섯 (0~1 정규화, 이동평균 10)")
_fig.tight_layout()
_fig.savefig(os.path.join(OUT, "00_예시_정규화.png"))
plt.close("all")

# ---------------------------------------------------------------------
# 문제 5. (고급) 여섯 센서의 상관표(corr), 대각선을 가린 표(off), 가장 강한 쌍(pair)을 만드세요.  (쓰는 줄: 3줄)
#   [힌트] corr = u2[SENSORS].corr()   그다음 [설명] 의 where · stack · idxmax 를 차례로
#   [나와야 할 것] 가장 강한 쌍: ('sensor_2', 'sensor_7') -0.96
#                  음수라도 절댓값이 가장 커요. sensor_2 가 오를 때 sensor_7 은 내려가는 '반대로 같이 움직이는' 쌍이에요.
#   [그림 확인] 55_상관히트맵.png 빨간 칸(+)과 파란 칸(-)이 섞여 있고 대각선이 진한 빨강이면 성공
#
corr = u2[SENSORS].corr()                        # ← 여기 (corr)
off = corr                        # ← 여기 (off)
                        # ← 여기 (pair)
print("가장 강한 쌍:", pair, round(corr.loc[pair[0], pair[1]], 2))
fig, ax = plt.subplots(figsize=(6, 5))
im = ax.imshow(corr.values, cmap="coolwarm", vmin=-1, vmax=1)
ax.set_xticks(range(6), SENSORS, rotation=45)
ax.set_yticks(range(6), SENSORS)
fig.colorbar(im)
ax.set_title("엔진 2 센서 상관")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "55_상관히트맵.png"))
plt.close("all")
#
#   [정답 보기] corr = u2[SENSORS].corr()  /  off = corr.where(~np.eye(6, dtype=bool))  /  pair = off.abs().stack().idxmax()
