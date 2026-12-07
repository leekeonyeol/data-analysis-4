# =====================================================================
#  10단원 (교재형) - 그림 한 장으로 말하기: 분포 · 흩어짐 · 관계 · 여러 칸
# =====================================================================
# ★ 09단원과 같은 방식이에요. 위에서 아래로 읽으면서 순서대로 푸세요.
#   - 장마다 [설명] → [예제](그대로 실행됨) → [문제]
#   - 문제 하나에 내가 쓰는 코드는 1~2줄. 나머지 줄은 미리 써 뒀어요.
#
# ★ 문제 푸는 법
#   1) 문제 아래 코드 줄들(빈 `#` 줄 사이)만 선택 → Ctrl + / 로 # 를 한 번에 풀기. [정답 보기] 줄은 선택하지 마세요.
#   2) `____` 자리 한 곳(또는 두 곳)만 채웁니다.
#   3) 실행해서 [나와야 할 것] 과 같으면 다음 문제로!   4) 막히면 [힌트] → [정답 보기]
#
# ★ 그림은 이 파일 옆 outputs_10단원_입문 폴더에 png 로 저장됩니다. 열어서 눈으로 확인하세요.
# ★ matplotlib 이 없으면 `pip install matplotlib`.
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


OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs_10단원_입문")
os.makedirs(OUT, exist_ok=True)  # 그림 저장 폴더 만들기 (이미 있으면 그냥 넘어감)

# 한글 글꼴 설정 (안 하면 한글이 □□ 로 깨져요)
for font_name in ("Malgun Gothic", "AppleGothic", "NanumGothic"):
    if font_name in {f.name for f in font_manager.fontManager.ttflist}:
        plt.rcParams["font.family"] = font_name
        break
plt.rcParams["axes.unicode_minus"] = False

df = pd.read_csv(
    dp("14_hydraulic_26_261112_1.csv"), encoding="utf-8-sig"
)  # 유압 냉각기 120줄 8열

# 표 생김새 (빈 칸 0개)
#    숫자 열: 온도 · 진동 · 압력 · 냉각효율
#    범주 열: 냉각기상태(정상·저하·고장) · 운전부하(저부하·고부하) · 밸브상태 · result
#    ★ 단위는 파일에 안 적혀 있어서 축 이름에 단위를 쓰지 않습니다.
temp = df["온도"]  # 자주 쓰는 열은 미리 이름 붙여 둡니다
pres = df["압력"]
loads = ["저부하", "고부하"]  # 막대 순서를 이 순서로 고정하려고 만든 목록


# #####################################################################
# 1장. 표 먼저 확인하기 (앞 단원 복습)
# #####################################################################
# [설명]
#   그림부터 그리지 말고, 표가 몇 줄·몇 열인지, 빈 칸은 없는지 먼저 봐요.

# ---------------------------------------------------------------------
# 문제 1-1. df 의 크기(줄 수, 열 수)를 찍으세요.  (쓰는 줄: 1줄)
#   [나와야 할 것] (120, 8)
#
print(df.shape)  # ← 여기만 쓰세요
#
#   [정답 보기] print(df.shape)

# ---------------------------------------------------------------------
# 문제 1-2. df 전체의 빈 칸 개수를 찍으세요.  (쓰는 줄: 1줄)
#   [힌트] df.isna().sum() 은 '열마다' 빈 칸 수 → 뒤에 .sum() 을 한 번 더 붙이면 전체 합
#   [나와야 할 것] 0
#
print(df.isna().sum().sum())  # ← 여기만 쓰세요
#
#   [정답 보기] print(int(df.isna().sum().sum()))


# #####################################################################
# 2장. 새 그리기 방식 fig, ax  +  히스토그램
# #####################################################################
# [설명]
#   09단원에선 plt.plot, plt.title 처럼 plt 로 바로 그렸죠. 10단원부턴 이렇게 그려요.
#       fig, ax = plt.subplots(figsize=(6, 4))   fig = 도화지 전체,  ax = 그 안의 그림 칸 하나
#       ax.hist(...)                             그리기는 칸(ax)에게
#       ax.set_title("제목")                      plt.title → ax.set_title   (set_ 이 붙어요)
#       fig.savefig(경로)                         저장은 도화지(fig)가
#   왜? 3장 뒤에서 칸을 2개 만들 때 "왼쪽 칸에 이거, 오른쪽 칸에 저거" 를 정확히 시킬 수 있거든요.
#
#   np.histogram(열, bins=5) 는 그림 없이 칸별 개수만 세어 줘요. 그림 막대와 비교하면 검산이 됩니다.

# [예제] 00_예시_히스토그램.png
_c, _e = np.histogram([1, 2, 2, 3, 9], bins=2)
print("예시: 칸별 개수", _c.tolist())  # [4, 1]
_fig, _ax = plt.subplots(figsize=(4, 3))  # 도화지와 칸
_ax.hist([1, 2, 2, 3, 9], bins=2, edgecolor="white")  # 칸에게 그리기
_ax.set_title("예시")  # 칸에게 제목
_fig.savefig(os.path.join(OUT, "00_예시_히스토그램.png"))  # 도화지가 저장
plt.close("all")

# ---------------------------------------------------------------------
# 문제 2-1. 온도(temp)를 np.histogram 으로 5칸에 나눠 세세요. (그림 없이)  (쓰는 줄: 1줄)
#   [힌트] 예제 첫 줄에서 숫자 목록 자리에 temp, bins=5
#   [나와야 할 것] [41, 8, 32, 5, 34]
#
counts, edges = np.histogram(temp, bins=5)  # ← 여기만 쓰세요 # 개수와 경계값
print(counts.tolist())
print(edges)
#
#   [정답 보기] counts, edges = np.histogram(temp, bins=5)

# ---------------------------------------------------------------------
# 문제 2-2. 칸(ax)에게 온도 히스토그램(5칸)을 그리라고 시키세요.  (쓰는 줄: 1줄)
#   [그림 확인] 22_온도분포.png 막대가 높-낮-높-낮-높 (2-1 숫자와 같으면 성공)
#              온도가 낮은 덩어리와 높은 덩어리로 나뉘어 있어요. 평균 하나로는 이 모양을 몰라요.
#
fig, ax = plt.subplots(figsize=(6, 4))
ax.hist(temp, bins=5, edgecolor="white")  # ← 여기만 쓰세요
fig.savefig(os.path.join(OUT, "22_온도분포.png"))
plt.close("all")

# fig, ax = plt.subplots(figsize=(6,4))
# ax.hist = plt.hist(temp, bins = 5, edgecolor = "white")
# fig.savefig(os.path.joint(""))
# plt.close("all")
#
#   [정답 보기] ax.hist(temp, bins=5, edgecolor="white")

# ---------------------------------------------------------------------
# 문제 2-3. 같은 그림에 제목 '온도 분포' 를 다세요. (plt.title 이 아니라 ax 에게!)  (쓰는 줄: 1줄)
#   [그림 확인] 23_제목.png 맨 위에 제목이 보이면 성공
#
fig, ax = plt.subplots(figsize=(6, 4))
ax.hist(temp, bins=5, edgecolor="white")
ax.set_title("온도 분포")  # ← 여기만 쓰세요
fig.savefig(os.path.join(OUT, "23_제목.png"))
plt.close("all")

# fig, ax = plt.subplots(figsize = (6,4))
# ax.hist(temp, bins=5, edgecolor="white")
# ax.set_title("온도분포")
# fig.savefig(os.path.join(""))
# plt.close("")
#
#   [정답 보기] ax.set_title("온도 분포")


# #####################################################################
# 3장. 평균 막대 - 그리고 그 함정
# #####################################################################
# [설명]
#   평균(mean)은 '가운데 값', 표준편차(std)는 '평균에서 얼마나 흩어졌나' 예요. 클수록 들쭉날쭉.
#   ax.bar(이름, 평균, yerr=표준편차, capsize=8) 처럼 yerr 를 주면 막대 머리에 흩어짐이 '수염' 으로 붙어요.
#   .reindex(loads) 는 결과 순서를 loads 목록 순서(저부하 → 고부하)로 맞춰 줍니다.

# ---------------------------------------------------------------------
# 문제 3-1. 운전부하별 압력 평균을 loads 순서로, 소수 셋째 자리로 반올림해 m 으로 만드세요.  (쓰는 줄: 1줄)
#   [힌트] df.groupby("운전부하")["압력"] 뒤에 .mean()  .reindex(loads)  .round(3) 이어 붙이기
#   [나와야 할 것] {'저부하': 157.88, '고부하': 164.124}
#
m = df.groupby("운전부하")["압력"].mean().reindex(loads).round(3)  # ← 여기만 쓰세요
print(m.to_dict())
#
#   [정답 보기] m = df.groupby("운전부하")["압력"].mean().reindex(loads).round(3)

# ---------------------------------------------------------------------
# 문제 3-2. 같은 방법으로 표준편차를 s 로 만드세요.  (쓰는 줄: 1줄)
#   [힌트] 3-1 에서 .mean() 만 .std() 로 바꾸기
#   [나와야 할 것] {'저부하': 0.937, '고부하': 6.16}   ← 고부하가 6배 넘게 흩어져 있어요!
#
s = df.groupby("운전부하")["압력"].std().reindex(loads).round(3)  # ← 여기만 쓰세요
print(s.to_dict())
#
#   [정답 보기] s = df.groupby("운전부하")["압력"].std().reindex(loads).round(3)

# ---------------------------------------------------------------------
# 문제 3-3. 평균 막대에 표준편차 수염(yerr)을 달아 그리세요.  (쓰는 줄: 1줄)
#   [힌트] ax.bar(loads, m.tolist(), yerr=s.tolist(), capsize=8)
#   [그림 확인] 33_평균막대.png 막대 높이는 비슷해 보이지만, 고부하 수염이 훨씬 길어요.
#              수염이 없었다면 이 흩어짐은 안 보였을 거예요. → 이게 '평균 막대의 함정'
#
fig, ax = plt.subplots(figsize=(5, 4))
ax.bar(loads, m.tolist(), yerr=s.tolist(), capsize=8)  # ← 여기만 쓰세요
ax.set_title("부하별 평균 압력")
fig.savefig(os.path.join(OUT, "33_평균막대.png"))
plt.close("all")

# fig, ax = plt.subplots(figsize = (5,4))
# ax.bar(loads, m.tolist(), yerr=s.tolist(), capsize = 8)
# ax.set_title("부하별 평균 압력")
# fig.savefig(os.path.join(""))
# plt.close("all")
#
#   [정답 보기] ax.bar(loads, m.tolist(), yerr=s.tolist(), capsize=8)


# #####################################################################
# 4장. 박스플롯 - 흩어짐을 통째로 보기
# #####################################################################
# [설명]
#   ax.boxplot([묶음1, 묶음2], tick_labels=[이름1, 이름2]) 는 묶음마다 상자 하나를 그려요.
#     상자 가운데 선 = 중앙값(줄 세웠을 때 한가운데 값)
#     상자 길이     = 가운데 절반의 값이 퍼진 폭 (길수록 들쭉날쭉)
#     따로 찍힌 동그라미 = 다른 값들과 동떨어진 값

# [예제] 00_예시_박스플롯.png  B 는 9 하나 때문에 동그라미가 튀어나와요.
_fig, _ax = plt.subplots(figsize=(4, 3))
_ax.boxplot([[1, 2, 3, 2, 2], [1, 2, 3, 2, 9]], tick_labels=["A", "B"])
_fig.savefig(os.path.join(OUT, "00_예시_박스플롯.png"))
plt.close("all")

# ---------------------------------------------------------------------
# 문제 4-1. 저부하 압력은 low 로 골라 뒀어요. 고부하 압력만 high 로 고르세요.  (쓰는 줄: 1줄)
#   [힌트] low 줄에서 "저부하" 만 "고부하" 로
#   [나와야 할 것] 60 60
#
low = df[df["운전부하"] == "저부하"]["압력"]
high = df[df["운전부하"] == "고부하"]["압력"]  # ← 여기만 쓰세요
print(len(low), len(high))
#
#   [정답 보기] high = df[df["운전부하"] == "고부하"]["압력"]

# ---------------------------------------------------------------------
# 문제 4-2. low, high 의 중앙값을 소수 둘째 자리로 찍으세요.  (쓰는 줄: 1줄)
#   [힌트] 중앙값은 .median(),  반올림은 round(값, 2)
#   [나와야 할 것] 158.19 161.02
#
print(round(low.median(), 2), round(high.median(), 2))  # ← 여기만 쓰세요
#
#   [정답 보기] print(round(low.median(), 2), round(high.median(), 2))

# ---------------------------------------------------------------------
# 문제 4-3. low, high 로 박스플롯을 그리세요.  (쓰는 줄: 1줄)
#   [힌트] ax.boxplot([low, high], tick_labels=loads)
#   [그림 확인] 43_박스플롯.png 저부하 상자는 납작, 고부하는 길고 위로 멀리(180 근처) 뻗어요.
#              상자 가운데 선이 4-2 의 중앙값(158, 161) 근처면 성공. 3-3 그림과 나란히 비교해 보세요.
#
fig, ax = plt.subplots(figsize=(5, 4))
ax.boxplot([low, high], tick_labels=loads)  # ← 여기만 쓰세요
ax.set_title("부하별 압력 분포")
fig.savefig(os.path.join(OUT, "43_박스플롯.png"))
plt.close("all")

# fig, ax = plt.subplots(figsieze=(5,4))
# ax.boxplot([low, high], tick_labels=loads)
# ax.set_title("부하별 압력 분포")
# fig.savefig(os.path.join(""))
# plt.close("all")
# #
#   [정답 보기] ax.boxplot([low, high], tick_labels=loads)


# #####################################################################
# 5장. 상관과 산점도 - 칸 두 개짜리 그림
# #####################################################################
# [설명]
#   열1.corr(열2) 는 두 열이 같이 움직이는 정도를 -1 ~ 1 숫자로 알려 줘요.
#     1 에 가까움: 하나가 크면 다른 것도 큼  /  -1 에 가까움: 하나가 크면 다른 건 작음  /  0 근처: 관계 약함
#   fig, axes = plt.subplots(1, 2) 는 칸 2개(1줄 2칸). 왼쪽 칸 = axes[0], 오른쪽 칸 = axes[1].
#   fig.suptitle("전체 제목") 은 도화지 맨 위 제목, fig.tight_layout() 은 칸끼리 겹치지 않게 정리.

# [예제] 00_예시_두칸.png
print(
    "예시: 상관", round(pd.Series([1, 2, 3, 4]).corr(pd.Series([2, 4, 6, 8])), 3)
)  # 1.0
_fig, _axes = plt.subplots(1, 2, figsize=(6, 3))
_axes[0].scatter([1, 2, 3], [1, 2, 3])  # 왼쪽 칸
_axes[1].scatter([1, 2, 3], [3, 2, 1])  # 오른쪽 칸
_fig.suptitle("예시 전체 제목")
_fig.tight_layout()
_fig.savefig(os.path.join(OUT, "00_예시_두칸.png"))
plt.close("all")

# ---------------------------------------------------------------------
# 문제 5-1. 온도와 압력의 상관을 소수 셋째 자리로 찍으세요.  (쓰는 줄: 1줄)
#   [나와야 할 것] 0.284   (약한 관계)
#
print(round(temp.corr(pres), 3))  # ← 여기만 쓰세요
#
#   [정답 보기] print(round(temp.corr(pres), 3))

# ---------------------------------------------------------------------
# 문제 5-2. 온도와 냉각효율의 상관을 소수 셋째 자리로 찍으세요.  (쓰는 줄: 1줄)
#   [나와야 할 것] -0.951   (아주 강한 반대 관계)
#
print(round(temp.corr(df["냉각효율"]), 3))  # ← 여기만 쓰세요
#
#   [정답 보기] print(round(temp.corr(df["냉각효율"]), 3))

# ---------------------------------------------------------------------
# 문제 5-3. 왼쪽 칸은 그려 뒀어요. 오른쪽 칸(axes[1])에 온도-냉각효율 산점도를 그리세요.  (쓰는 줄: 1줄)
#   [그림 확인] 53_두칸.png 왼쪽은 점이 넓게 퍼지고(0.284), 오른쪽은 왼쪽 위→오른쪽 아래로 거의 한 줄(-0.951)
#              ★ 상관이 크다고 한쪽이 원인이라는 뜻은 아니에요. '같이 움직인다' 까지만.
#
fig, axes = plt.subplots(1, 2, figsize=(9, 4))
axes[0].scatter(temp, pres)
axes[0].set_title("온도-압력")
axes[1].scatter(temp, df["냉각효율"])  # ← 여기만 쓰세요
axes[1].set_title("온도-냉각효율")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "53_두칸.png"))
plt.close("all")

# fig, axes = plt.subplots(1, 2, figsize = (9,4))
# axes[0].scatter(temp, pres)
# axes[0].set_title("온도-압력")
# axes[1].scatter(temp, df["냉각효율"])
# axse[1].set_title("온도-냉각효율")
# fig.savefig(os.path.join(""))
# plt.close("all")
#
#   [정답 보기] axes[1].scatter(temp, df["냉각효율"])

# ---------------------------------------------------------------------
# 문제 5-4. 5-3 그림에 전체 제목 '온도와 관계' 를 다세요.  (쓰는 줄: 1줄)
#   [힌트] 칸 하나가 아니라 도화지(fig) 전체 제목 → fig.suptitle
#   [그림 확인] 54_전체제목.png 맨 위 가운데에 큰 제목이 생겼으면 성공
#
fig, axes = plt.subplots(1, 2, figsize=(9, 4))
axes[0].scatter(temp, pres)
axes[1].scatter(temp, df["냉각효율"])
fig.suptitle("온도와 관계")  # ← 여기만 쓰세요
fig.tight_layout()
fig.savefig(os.path.join(OUT, "54_전체제목.png"))
plt.close("all")

# fig, axes = plt.subplots(1,2, figsize=(9,4))
# axes[0].scatter(temp, pres)
# axes[0].set_title("")
# axes[1].scatter(temp, df["냉각효율"])
# axes[1].set_title("")
# fig.suptitle("온도와 관계")
# fig.savefig(os.path.join(""))
# plt.close("all")
#
#   [정답 보기] fig.suptitle("온도와 관계")


# #####################################################################
# 6장. 가로 막대 - 이름이 길 때
# #####################################################################
# [설명]
#   ax.barh(이름 목록, 값 목록) 은 막대를 옆으로 눕힌 그림이에요. (bar 뒤에 h = horizontal, 가로)
#   막대가 옆으로 뻗으니 값 축은 가로축 → 축 이름은 ax.set_xlabel 로 달아요.

# [예제] 00_예시_가로막대.png
_fig, _ax = plt.subplots(figsize=(4, 3))
_ax.barh(["가", "나"], [3.0, 5.0])
_ax.set_xlabel("예시 값")
_fig.savefig(os.path.join(OUT, "00_예시_가로막대.png"))
plt.close("all")

# ---------------------------------------------------------------------
# 문제 6-1. 냉각기상태별 냉각효율 평균을 소수 둘째 자리로 반올림, 작은 것부터 정렬해 g 로 만드세요.  (쓰는 줄: 1줄)
#   [힌트] 3-1 과 같은 모양. groupby 열은 "냉각기상태", 고를 열은 "냉각효율", 마지막에 .sort_values()
#   [나와야 할 것] {'고장': 20.13, '저하': 27.24, '정상': 46.95}
#
g = (
    df.groupby("냉각기상태")["냉각효율"].mean().round(2).sort_values()
)  # ← 여기만 쓰세요
print(g.to_dict())
#
#   [정답 보기] g = df.groupby("냉각기상태")["냉각효율"].mean().round(2).sort_values()

# ---------------------------------------------------------------------
# 문제 6-2. g 로 가로 막대를 그리고, 가로축 이름 '평균 냉각효율' 을 다세요.  (쓰는 줄: 2줄)
#   [그림 확인] 62_가로막대.png 아래부터 고장 · 저하 · 정상 순으로 길어지면 성공. 고장(20)은 정상(47)의 절반도 안 돼요.
#
fig, ax = plt.subplots(figsize=(5, 3))
ax.barh(g.index.tolist(), g.values.tolist())  # ← 여기 (가로 막대)
ax.set_xlabel("평균 냉각효율")  # ← 여기 (가로축 이름)
ax.set_title("상태별 냉각효율")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "62_가로막대.png"))
plt.close("all")

# fig, ax = plt.subplots(figsize=(5,3))
# ax.barh(g.index.tolist(), g.values.tolist())
# ax.set_xlabel("평균 냉각효율")
# ax.set_title("상태별 냉각효율")
# fig.savefig(os.path.join(""))
# plt.close("")

#
#   [정답 보기] ax.barh(g.index.tolist(), g.values.tolist())  /  ax.set_xlabel("평균 냉각효율")


# #####################################################################
# 7장. 종합 - 그룹별 히스토그램 두 칸 나란히
# #####################################################################
# [설명]
#   5장의 '칸 두 개' + 2장의 '히스토그램' 을 합쳐요. 칸마다 다른 그룹을 그리면 모양을 나란히 비교할 수 있어요.
#   (4장의 low, high 를 그대로 씁니다.)

# ---------------------------------------------------------------------
# 문제 7-1. 왼쪽 칸에 low, 오른쪽 칸에 high 의 히스토그램(5칸)을 그리세요.  (쓰는 줄: 2줄)
#   [힌트] axes[0].hist(low, bins=5, edgecolor="white")  그리고 오른쪽도 같은 모양으로
#   [그림 확인] 71_부하별분포.png 저부하(왼쪽)는 오른쪽 두 칸이 높고, 고부하(오른쪽)는 맨 왼쪽 한 칸만 우뚝(44개).
#              ★ 두 칸의 가로축 숫자를 보세요. 저부하 156~159, 고부하 158~181 로 범위가 달라요.
#                칸마다 구간을 따로 잡기 때문이라, 막대 폭을 그대로 비교하면 안 됩니다.
#
fig, axes = plt.subplots(1, 2, figsize=(8, 3))
axes[0].hist(low, bins=5, edgecolor="white")  # ← 여기 (왼쪽 칸)
axes[1].hist(high, bins=5, edgecolor="white")  # ← 여기 (오른쪽 칸)
axes[0].set_title("저부하")
axes[1].set_title("고부하")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "71_부하별분포.png"))
plt.close("all")

# fig, axes = plt.subplots(1,2, figsize=(8,3))
# axes[0].hist(low, bins=5, edgecolor = "white")
# axes[0].set_title("저부하")
# axes[1].hist(high, bins=5, edgecolor="white")
# axes[1].set_title("고부하")
# fig.savefig(os.path.join(""))
# plt.close("all")
#
#   [정답 보기] axes[0].hist(low, bins=5, edgecolor="white")  /  axes[1].hist(high, bins=5, edgecolor="white")
