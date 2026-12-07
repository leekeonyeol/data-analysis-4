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
# ★ 데이터 안내 (강의 원본과 다른 점)
#   강의 16 파일은 data/24_cmapss_fd001_sample.csv · 24_engine1_timestamp.csv ·
#   24_engine1_timestamp_missing.csv 세 개를 씁니다. 이 파일들이 없어서
#   같은 NASA 엔진 자료인 data/20_cmapss_fd001_sample.csv (열 이름 unit_nr · s_1~s_21 로 같음) 하나만 씁니다.
#     - 시각 표: 3장 준비 코드에서 엔진 1 에 '1 사이클 = 1시간' 으로 시각을 직접 입혀요.
#     - 빈 시점 표: 그 시각 표에서 정해 둔 줄 8개를 지우고, seed 0 으로 고른 칸 15개를 비워요.
#       (강의의 missing 파일과 '줄 8개 지움 · 칸 15개 비움' 개수만 같고 자리는 달라요)
#   그래서 숫자는 강의 [실제 화면] 과 다릅니다. 이 파일의 [나와야 할 것] 을 기준으로 보세요.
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

df = pd.read_csv(dp("20_cmapss_fd001_sample.csv"), encoding="utf-8-sig")  # 엔진 5대 1116줄 26열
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
#   [나와야 할 것] [191, 286, 178, 188, 268] [0, 0, 0, 0, 0]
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
#   준비 코드가 엔진 1 에 시각(1시간 간격)을 입히고(truth = 정답 표), 거기서 줄 8개를 지우고 칸 15개를 비워 miss 를 만들어요.
#   순서: miss.asfreq("h") 로 1시간 격자에 올리기 → 빠진 줄이 NaN 으로 드러남 → .interpolate() 로 채우기
#   정답(truth)을 알고 있으니, 채운 칸만 골라 |채운 값 - 정답| 평균(오차)을 내면 채우기를 '채점' 할 수 있어요.
#   현장에선 정답이 없죠. 그래서 이렇게 일부러 지워 보고 채점하는 연습이 의미가 있어요.

# 준비 코드 (읽기만 하세요) - 강의의 24_engine1_timestamp_missing.csv 대신
truth = df[df["unit_nr"] == 1].reset_index(drop=True)
truth.index = pd.date_range("2024-01-01 00:00:00", periods=len(truth), freq="h")  # 사이클 1 = 1월 1일 0시
truth = truth[CORE]  # 핵심 센서 여섯만
miss = truth.drop(truth.index[[20, 21, 60, 61, 62, 120, 150, 151]])  # 줄 8개 지움 (정한 자리)
rng = np.random.default_rng(0)  # seed 0 고정 → 늘 같은 칸
for r, c in zip(rng.choice(len(miss), 15, replace=False), rng.integers(0, len(CORE), 15)):
    miss.iloc[r, c] = np.nan  # 칸 15개 비움
print("준비: truth", truth.shape, "/ miss", miss.shape, "/ miss 빈 칸", int(miss.isna().sum().sum()))

# [예제]
_s = pd.Series([1.0, 3.0], index=pd.to_datetime(["2024-01-01 00:00", "2024-01-01 02:00"]))
print("예시: 격자+보간", _s.asfreq("h").interpolate().tolist())  # [1.0, 2.0, 3.0]

# ---------------------------------------------------------------------
# 문제 3. (중급) 1시간 격자에 올린 grid 의 빈 칸을 보간으로 채워 clean 으로 만드세요.  (쓰는 줄: 1줄)
#   [힌트] 예제의 _s.asfreq("h") 자리에 grid
#   [나와야 할 것] 192 63 0
#                  {'s_2': 0.26, 's_4': 4.57, 's_7': 0.63, 's_11': 0.13, 's_15': 0.03, 's_21': 0.05}
#                  격자 192줄, 채운 칸 63개(지운 줄 8개 x 센서 6 + 비운 칸 15), 남은 빈 칸 0.
#                  둘째 줄은 센서별 평균 오차. 값 크기가 큰 s_4 가 오차도 커요 → 오차는 센서 크기와 같이 봐야 해요.
#
# grid = miss.asfreq("h")
# filled = grid.isna()  # 채울 자리 표시 (True = 빈 칸)
# clean = ____                # ← 여기만 쓰세요
# print(len(clean), int(filled.sum().sum()), int(clean.isna().sum().sum()))
# print((clean - truth).abs()[filled].mean().round(2).to_dict())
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
#   [나와야 할 것] 6 [6, 13, 16, 31, 279, 284]
#                  2개 이상 센서가 함께 벗어난 사이클 6곳. 4곳은 맨 앞(갓 나온 엔진), 2곳은 맨 끝(고장 직전)이에요.
#                  앞쪽 4곳은 고장 신호가 아니라 '전체 평균' 을 기준으로 재서 생긴 숫자예요. 숫자의 기준부터 확인!
#
# z = (e2[CORE] - e2[CORE].mean()) / e2[CORE].std()
# flag = ____                 # ← 여기만 쓰세요
# print(int((flag >= 2).sum()), e2.loc[flag >= 2, "time_cycles"].tolist())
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
#   [나와야 할 것] 기준 0.47 / 급변 3 곳: [13, 105, 183]
#                  287 사이클 중 3곳만 한 번에 확 뛰었어요. 기준을 3배에서 2배로 낮추면 더 많이 잡혀요.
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
