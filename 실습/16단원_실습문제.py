# =====================================================================
#  16단원 (교재형) - 시계열 종합: 준비 → 빈 칸 → 표준화 → 급변까지 한 줄로 잇기
# =====================================================================
# ★ 10·14·15단원과 같은 방식이에요. 위에서 아래로 읽으면서 순서대로 푸세요.
#   - 장마다 [설명] → [예제](그대로 실행됨) → [문제]
#   - 문제 하나에 내가 쓰는 코드는 1~2줄(고급은 3줄까지). 나머지 줄은 미리 써 뒀어요.
#   - 문제는 5개: 초급 2 · 중급 2 · 고급 1. 제목 끝에 난이도가 붙어 있어요.
#   - 새 도구는 거의 없어요. 12~15단원 도구를 엔진 자료 하나에 차례로 씁니다.
#
# ★ 문제 푸는 법
#   1) 문제 아래 코드 줄들(빈 `#` 줄 사이)만 선택 → Ctrl + / 로 # 를 한 번에 풀기. [정답 보기] 줄은 선택하지 마세요.
#   2) `____` 자리만 채웁니다.
#   3) 실행해서 [나와야 할 것] 과 같으면 다음 문제로!   4) 막히면 [힌트] → [정답 보기]
#
# ★ 그림은 이 파일 옆 outputs_16단원 폴더에 png 로 저장됩니다. 열어서 눈으로 확인하세요.
#
# ★ 데이터: 강의 16 파일과 같은 세 파일을 씁니다.
#   data/24_cmapss_fd001_sample.csv        NASA 엔진 자료(C-MAPSS) 5대 분량. 1042줄 26열.
#     unit_nr(엔진 번호 1~5) · time_cycles(작동 회차) · setting_1~3 · s_1 ~ s_21 (센서 21개)
#   data/24_engine1_timestamp.csv          위 표의 엔진 1 에 시각을 입힌 것 (1 사이클 = 1시간). 192줄, 센서 8개
#   data/24_engine1_timestamp_missing.csv  같은 파일에서 줄 8개를 지우고 칸 15개를 비운 것. 184줄 (3장)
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


OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs_16단원")
os.makedirs(OUT, exist_ok=True)  # 그림 저장 폴더 만들기 (이미 있으면 그냥 넘어감)

# 한글 글꼴 설정 (안 하면 한글이 □□ 로 깨져요)
for font_name in ("Malgun Gothic", "AppleGothic", "NanumGothic"):
    if font_name in {f.name for f in font_manager.fontManager.ttflist}:
        plt.rcParams["font.family"] = font_name
        break
plt.rcParams["axes.unicode_minus"] = False

df = pd.read_csv(dp("24_cmapss_fd001_sample.csv"), encoding="utf-8-sig")  # 엔진 5대 1042줄 26열
sc = [f"s_{i}" for i in range(1, 22)]  # 센서 21개 이름 s_1 ~ s_21
CORE = ["s_2", "s_4", "s_7", "s_11", "s_15", "s_21"]  # 강의에서 고른 핵심 센서 여섯
e2 = df[df["unit_nr"] == 2].reset_index(drop=True)  # 엔진 2 (287줄) - 2·4·5장에서 씁니다


# #####################################################################
# 1장. 남은 수명(RUL) 붙이기
# #####################################################################
# [설명]
#   이 자료는 엔진마다 '기록이 끝날 때까지' 사이클이 적혀 있어요. 마지막 사이클 = 고장 직전으로 봅니다.
#   RUL(남은 수명) = 그 엔진의 마지막 사이클 - 지금 사이클.  마지막 줄의 RUL 은 0.
#   엔진마다 '마지막 사이클' 을 모든 줄에 붙이려면
#     df.groupby("unit_nr")["time_cycles"].transform("max")
#   transform 은 그룹별 결과를 원래 줄 수 그대로 펼쳐 줘요. (.max() 는 엔진 5개짜리로 줄어들어요)

# [예제]
_d = pd.DataFrame({"엔진": [1, 1, 2, 2, 2], "회차": [1, 2, 1, 2, 3]})
print("예시: transform", _d.groupby("엔진")["회차"].transform("max").tolist())  # [2, 2, 3, 3, 3]

# ---------------------------------------------------------------------
# 문제 1. (초급) df 에 RUL 열을 만드세요.  (쓰는 줄: 1줄)
#   [힌트] 예제 결과 - df["time_cycles"]
#   [나와야 할 것] [191, 286, 178, 229, 153] [0, 0, 0, 0, 0]
#                  엔진마다 첫 줄 RUL 이 (마지막 사이클 - 1), 마지막 줄은 모두 0
#
# ____                        # ← 여기만 쓰세요
# print(df.groupby("unit_nr")["RUL"].first().tolist(), df.groupby("unit_nr")["RUL"].last().tolist())
#
#   [정답 보기] df["RUL"] = df.groupby("unit_nr")["time_cycles"].transform("max") - df["time_cycles"]


# #####################################################################
# 2장. 죽은 센서 빼기
# #####################################################################
# [설명]
#   센서 21개 중 어떤 건 처음부터 끝까지 값이 거의 안 변해요. 표준편차(std)가 0 근처면 '죽은 센서'.
#   정보가 없으니 분석에서 뺍니다. 기준은 강의와 같이 std <= 0.01.
#     stds[stds <= 0.01]   조건에 맞는 칸만 남김 (불리언 인덱싱, 앞 단원에서 df[조건] 하던 것과 같아요)

# [예제]
_st = pd.Series({"a": 0.0, "b": 2.5, "c": 0.004})
print("예시: 죽은 것", _st[_st <= 0.01].index.tolist())  # ['a', 'c']

# ---------------------------------------------------------------------
# 문제 2. (초급) 엔진 2 센서의 표준편차 stds 에서 죽은 센서 이름만 dead 로 뽑으세요.  (쓰는 줄: 1줄)
#   [힌트] 예제의 _st 자리에 stds
#   [나와야 할 것] 7 ['s_1', 's_5', 's_6', 's_10', 's_16', 's_18', 's_19']
#                  21개 중 7개가 죽은 센서 → 살아있는 센서 14개만 씁니다.
#
# stds = e2[sc].std()
# dead = ____                 # ← 여기만 쓰세요
# print(len(dead), dead)
#
#   [정답 보기] dead = stds[stds <= 0.01].index.tolist()


# #####################################################################
# 3장. 빈 시점 채우고 '채점' 하기
# #####################################################################
# [설명]
#   truth = 엔진 1 에 시각(1시간 간격)을 입힌 완전한 표(정답), miss = 거기서 줄 8개를 지우고 칸 15개를 비운 표예요.
#   순서: miss.asfreq("h") 로 1시간 격자에 올리기 (강의처럼 sort_index 로 시간순 정렬은 먼저 해 둠) → 빠진 줄이 NaN 으로 드러남 → .interpolate() 로 채우기
#   정답(truth)을 알고 있으니, 채운 칸만 골라 |채운 값 - 정답| 평균(오차)을 내면 채우기를 '채점' 할 수 있어요.
#   현장에선 정답이 없죠. 그래서 이렇게 일부러 지워 보고 채점하는 연습이 의미가 있어요.

# 준비 코드 (읽기만 하세요) - 두 파일을 열어 시간 인덱스로 (15단원 4장과 같은 세 단계)
truth = pd.read_csv(dp("24_engine1_timestamp.csv"), encoding="utf-8-sig")  # 정답 표 192줄
truth["timestamp"] = pd.to_datetime(truth["timestamp"])
truth = truth.set_index("timestamp")
miss = pd.read_csv(dp("24_engine1_timestamp_missing.csv"), encoding="utf-8-sig")  # 빈 시점 표 184줄
miss["timestamp"] = pd.to_datetime(miss["timestamp"])
miss = miss.set_index("timestamp").sort_index()
print("준비: truth", truth.shape, "/ miss", miss.shape, "/ miss 빈 칸", int(miss.isna().sum().sum()))

# [예제]
_s = pd.Series([1.0, 3.0], index=pd.to_datetime(["2024-01-01 00:00", "2024-01-01 02:00"]))
print("예시: 격자+보간", _s.asfreq("h").interpolate().tolist())  # [1.0, 2.0, 3.0]

# ---------------------------------------------------------------------
# 문제 3. (중급) 1시간 격자에 올린 grid 의 빈 칸을 보간으로 채워 clean 으로 만드세요.  (쓰는 줄: 1줄)
#   [힌트] 예제의 _s.asfreq("h") 자리에 grid
#   [나와야 할 것] 192 79 0
#                  {'s_2': 0.204, 's_3': 4.301, 's_4': 5.609, 's_7': 0.467, 's_11': 0.236, 's_12': 0.305, 's_15': 0.019, 's_21': 0.053}
#                  격자 192줄, 채운 칸 79개(지운 줄 8개 x 센서 8 + 비운 칸 15), 남은 빈 칸 0.
#                  둘째 줄은 센서별 평균 오차. 값 크기가 큰 s_3·s_4 가 오차도 커요 → 오차는 센서 크기와 같이 봐야 해요.
#
# grid = miss.asfreq("h")
# filled = grid.isna()  # 채울 자리 표시 (True = 빈 칸)
# clean = ____                # ← 여기만 쓰세요
# print(len(clean), int(filled.sum().sum()), int(clean.isna().sum().sum()))
# print((clean - truth).abs()[filled].mean().round(3).to_dict())
#
#   [정답 보기] clean = grid.interpolate()


# #####################################################################
# 4장. 표준화(Z-score)와 여러 센서의 합의
# #####################################################################
# [설명]
#   z = (값 - 평균) / 표준편차.  센서마다 단위·크기가 달라도 'z 가 2 넘으면 평소보다 많이 벗어남' 으로 똑같이 읽어요.
#   센서 하나가 튀면 잡음일 수 있지만, 같은 사이클에 여러 센서가 함께 벗어나면 더 믿을 만해요(합의).
#     (z.abs() > 2)          칸마다 True/False
#     .sum(axis=1)           줄(사이클)마다 True 개수 = 그 사이클에 벗어난 센서 수
#   ★ 기준이 '엔진 2 전체 평균' 이라, 막 나온 엔진(앞쪽)과 끝 무렵(뒤쪽) 둘 다 벗어난 것으로 잡힐 수 있어요.

# [예제]
_z = pd.DataFrame({"a": [0.1, 2.5, -2.1], "b": [0.3, 2.2, 0.0]})
print("예시: 줄마다 벗어난 수", (_z.abs() > 2).sum(axis=1).tolist())  # [0, 2, 1]

# ---------------------------------------------------------------------
# 문제 4. (중급) z 에서 사이클마다 |z| > 2 인 센서 수를 세어 flag 로 만드세요.  (쓰는 줄: 1줄)
#   [힌트] 예제의 _z 자리에 z
#   [나와야 할 것] 3 / 9 [262, 269, 276, 278, 281, 283, 284, 286, 287]
#                  한 사이클에 최대 3개 센서가 함께 벗어났고, 2개 이상 겹친 사이클은 9곳. 9곳 전부 수명 맨 끝(262~287)이에요.
#                  센서 하나만 벗어난 줄은 앞쪽(갓 나온 엔진)에도 있어요. '전체 평균' 이 기준이라 생긴 숫자라, 합의로 걸러야 해요.
#
# z = (e2[CORE] - e2[CORE].mean()) / e2[CORE].std()
# flag = ____                 # ← 여기만 쓰세요
# print(int(flag.max()), "/", int((flag >= 2).sum()), e2.loc[flag >= 2, "time_cycles"].tolist())
#
#   [정답 보기] flag = (z.abs() > 2).sum(axis=1)


# #####################################################################
# 5장. 급변 찾기와 이동 밴드
# #####################################################################
# [설명]
#   d = 열.diff()  바로 앞 사이클과의 차이(변화량). 한 번에 확 뛴 곳을 '급변' 이라 해요.
#   급변 기준(강의와 같음) thr = |d| 의 평균 + 3 x |d| 의 표준편차.   |d| > thr 인 곳이 급변.
#   밴드 = 이동평균 ± 2 x 이동표준편차 (창 20). 값이 밴드 밖으로 나가면 평소 범위를 벗어난 것.

# [예제]
_v = pd.Series([1.0, 1.1, 1.0, 3.0, 3.1])
print("예시: 변화량", _v.diff().round(1).tolist())  # [nan, 0.1, -0.1, 2.0, 0.1]

# ---------------------------------------------------------------------
# 문제 5. (고급) 엔진 2 s_11 의 급변 기준 thr 과 급변 여부 jump(True/False)를 만드세요.  (쓰는 줄: 2줄)
#   [힌트] thr = d.abs().mean() + 3 * d.abs().std()   그다음 jump 는 d.abs() 와 thr 비교
#   [나와야 할 것] 기준 0.762 / 급변 1 곳: [251]
#                  287 사이클 중 251 사이클 한 곳만 한 번에 확 뛰었어요. 기준을 3배에서 2배로 낮추면 더 많이 잡혀요.
#   [그림 확인] 55_급변_밴드.png 위 칸: 회색 원본, 파란 이동평균, 하늘색 밴드. 아래 칸: 변화량과 빨간 급변 점
#
# d = e2["s_11"].diff()
# ____                        # ← 여기 (thr)
# ____                        # ← 여기 (jump)
# print("기준", round(thr, 3), "/ 급변", int(jump.sum()), "곳:", e2.loc[jump, "time_cycles"].tolist())
# ma = e2["s_11"].rolling(20).mean()
# sd = e2["s_11"].rolling(20).std()
# cyc = e2["time_cycles"]
# fig, axes = plt.subplots(2, 1, figsize=(9, 6), sharex=True)
# axes[0].plot(cyc, e2["s_11"], color="lightgray")
# axes[0].plot(cyc, ma, color="blue")
# axes[0].fill_between(cyc, ma - 2 * sd, ma + 2 * sd, color="skyblue", alpha=0.4)
# axes[0].set_title("엔진 2 s_11 - 이동평균과 밴드")
# axes[1].plot(cyc, d.abs(), color="gray", linewidth=1)
# axes[1].scatter(cyc[jump], d.abs()[jump], color="red", zorder=3)
# axes[1].set_title("변화량 |d| 와 급변")
# fig.tight_layout()
# fig.savefig(os.path.join(OUT, "55_급변_밴드.png"))
# plt.close("all")
#
#   [정답 보기] thr = d.abs().mean() + 3 * d.abs().std()  /  jump = d.abs() > thr
