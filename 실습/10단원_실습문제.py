# =====================================================================
#  10단원 실습 문제 (입문용) - 그림 한 장으로 말하기: 분포 · 평균 막대 vs 박스플롯 · 관계 · 파일 저장
# =====================================================================
# ★ 이 파일은 입문용: 풀이는 # TODO 자리에 직접 쓰세요. 정답 코드는 들어 있지 않습니다.
# 각 실습 앞 [배울 것]의 '작은 예시'는 그대로 실행됩니다(다른 숫자). 풀이가 아니니 읽고 나서 푸세요.
# [예상 결과]와 맞으면 성공입니다. 힌트는 2단(방향 -> 거의 정답)이에요.
# `# ____` 는 빈칸입니다. 주석(#)을 풀고 ____ 자리를 채우세요.
#
# ★ 화면 없이 그립니다: matplotlib.use("Agg") 로 창 없는 그림판을 고릅니다. plt.show() 는 쓰지 마세요.
#    그림이 잘 그려졌는지는 눈이 아니라 숫자·속성·파일 존재로 확인합니다
#    (ax.get_title() 제목, len(ax.patches) 막대 수, os.path.exists 파일 존재).
# ★ matplotlib 이 없으면 `pip install matplotlib` 을 먼저 하세요.
# ★ 그림 파일은 이 파일 옆 outputs_10단원_입문 폴더에 저장됩니다(연습 부산물이니 git 에 올리지 마세요).
# 범위: hist(bins) · bar(yerr, capsize) · barh · boxplot · scatter · subplots · suptitle · tight_layout · savefig · corr
#       + 앞 단원 pandas (groupby · 조건 필터) · np.histogram
import os

import matplotlib

matplotlib.use("Agg")  # 반드시 pyplot 을 불러오기 전에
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
os.makedirs(OUT, exist_ok=True)  # exist_ok=True: 여러 번 실행해도 안전

for font_name in ("Malgun Gothic", "AppleGothic", "NanumGothic"):
    if font_name in {f.name for f in font_manager.fontManager.ttflist}:
        plt.rcParams["font.family"] = font_name
        break
plt.rcParams["axes.unicode_minus"] = False

df = pd.read_csv(dp("14_hydraulic_26_261112_1.csv"), encoding="utf-8-sig")  # 유압 냉각기 120줄 8열

# ★ 표 생김새 (빈 칸 0개)
#    숫자 열: 온도 · 진동 · 압력 · 냉각효율
#    범주 열: 냉각기상태(정상·저하·고장) · 운전부하(저부하·고부하) · 밸브상태 · result
#    ★ 단위는 파일에 안 적혀 있어서 축 이름에 단위를 쓰지 않습니다.
temp = df["온도"]
pres = df["압력"]
loads = ["저부하", "고부하"]  # 막대 순서를 못 박기 위한 목록

# ★ 함정 1개: 평균 막대만 보면 값이 얼마나 흩어졌는지 숨겨집니다(실습 2).

# =====================================================================
# 실습 1 - 표를 확인하고 히스토그램 한 장을 그려 저장하기
# =====================================================================
# [배울 것]
#   히스토그램은 숫자 열을 칸(bins)으로 나눠 칸마다 몇 개인지 세운 막대 그림입니다.
#   np.histogram(열, bins=칸수) 는 그림 없이 (칸별 개수, 칸 경계)만 계산해요. 그림과 비교하면 검산이 됩니다.
#   fig, ax = plt.subplots() 는 그림 전체(fig)와 한 칸(ax)을 함께 줍니다. 제목은 칸에게(ax.set_title) 합니다.
#
#   [작은 예시 - 다른 숫자]
_c, _e = np.histogram([1, 2, 2, 3, 9], bins=2)
print("예시: 칸별 개수", _c.tolist(), "/ 경계", _e.tolist())
_fig, _ax = plt.subplots(figsize=(4, 3))
_ax.hist([1, 2, 2, 3, 9], bins=2, edgecolor="white")
_ax.set_title("예시")
print("예시: 막대", len(_ax.patches), "개 / 제목", _ax.get_title())
plt.close("all")
#
# [문제]
#   ① df 의 크기(shape)와 빈 칸 총 개수를 찍으세요.
#   ② 온도를 np.histogram(bins=5) 로 세어 칸별 개수와 합을 찍으세요(그림 없이).
#   ③ fig, ax = plt.subplots(figsize=(6, 4)) 로 온도 히스토그램(bins=5)을 그리고 제목 '온도 분포' 를 단 뒤,
#      제목 · 막대 개수 · 막대 높이 목록을 찍고, OUT 의 "01_온도분포.png" 로 저장 -> 존재 확인 -> plt.close("all").
#
# [예상 결과]
#   ① (120, 8) / 빈 칸 0
#   ② [41, 8, 32, 5, 34] / 합 120
#   ③ 온도 분포 / 막대 5개 / 높이 [41, 8, 32, 5, 34] / 파일 True   (② 와 ③ 의 숫자가 같아야 합니다)
#
# 힌트 (1단: 방향)
#   ① 표의 크기와 빈 칸 세기는 앞 단원에서 늘 하던 것  ② np 의 함수가 개수와 경계를 돌려줍니다
#   ③ 칸(ax)에게 그리라고 시키고, 저장은 그림 전체(fig)가 합니다
# 힌트 (2단: 거의 정답)
#   ① df.shape · int(df.isna().sum().sum())
#   ② counts, edges = np.histogram(temp, bins=5) · counts.tolist() · int(counts.sum())
#   ③ ax.hist(temp, bins=5, edgecolor="white") · ax.set_title("온도 분포") · [int(p.get_height()) for p in ax.patches]
#      path = os.path.join(OUT, "01_온도분포.png") · fig.savefig(path) · os.path.exists(path)
#
# TODO ①
# print(____, int(df.isna()____))

# TODO ②
# counts, edges = np.histogram(____, bins=5)
# print(counts.tolist(), int(counts.sum()))

# TODO ③
# fig, ax = plt.subplots(figsize=(6, 4))
# ax.hist(____, bins=5, edgecolor="white")
# ax.set_title(____)
# print(ax.get_title(), len(ax.patches), [int(p.get_height()) for p in ax.patches])
# path = os.path.join(OUT, "01_온도분포.png")
# fig.savefig(____)
# print(os.path.exists(path))
# plt.close("all")
#
# [결과 해석]
#   - 그림 막대 높이와 np.histogram 개수가 같으면 그림이 데이터를 정확히 옮긴 겁니다.
#   - 온도는 낮은 쪽(41)과 높은 쪽(34)에 두 덩어리가 보여요. 평균 하나로는 이 모양을 알 수 없습니다.

# =====================================================================
# 실습 2 - 평균 막대와 박스플롯 (함정)
# =====================================================================
# [배울 것]
#   평균 막대에 yerr=표준편차 를 주면 막대 머리에 '흩어진 정도' 수염이 붙습니다(capsize = 수염 끝 가로선 길이).
#   박스플롯 ax.boxplot([값묶음1, 값묶음2], tick_labels=[이름1, 이름2]) 은 그룹마다 값의 분포를 한 상자로 보여 주고,
#   돌려받은 딕셔너리의 "boxes"(상자들) · "medians"(중앙값 선들)로 그림에서 숫자를 꺼낼 수 있습니다.
#
#   [작은 예시 - 다른 숫자]
_fig, _ax = plt.subplots(figsize=(4, 3))
_ax.bar(["A", "B"], [5, 6], yerr=[0.5, 3], capsize=6)
print("예시: 막대", len(_ax.patches), "개")
_fig, _ax = plt.subplots(figsize=(4, 3))
_bp = _ax.boxplot([[1, 2, 3], [1, 2, 9]], tick_labels=["A", "B"])
print("예시: 상자", len(_bp["boxes"]), "개 / 중앙값", [float(m.get_ydata()[0]) for m in _bp["medians"]])
plt.close("all")
#
# [문제]
#   ① 운전부하별 압력의 평균과 표준편차(소수 셋째 자리)를 loads 순서로 dict 로 찍으세요.
#   ② 평균 막대를 yerr=표준편차 · capsize=8 로 그리고 막대 개수와 높이 목록(소수 셋째 자리)을 찍으세요.
#   ③ ★ 같은 압력을 운전부하별 박스플롯으로 그리고, 상자 개수와 중앙값 목록(소수 둘째 자리)을 찍으세요.
#      (그림은 매번 plt.subplots() 로 새로 열고, 끝나면 plt.close("all"))
#
# [예상 결과]
#   ① 평균 {'저부하': 157.88, '고부하': 164.124} / 표준편차 {'저부하': 0.937, '고부하': 6.16}
#   ② 막대 2개 / 높이 [157.88, 164.124]
#   ③ 상자 2개 / 중앙값 [158.19, 161.02]
#
# 힌트 (1단: 방향)
#   ① 그룹 평균과 그룹 표준편차(06단원), 순서는 목록으로 다시 세웁니다
#   ② 막대 함수의 손잡이 두 개  ③ 그룹마다의 압력 묶음을 목록으로 만들어 넘깁니다
# 힌트 (2단: 거의 정답)
#   ① g = df.groupby("운전부하")["압력"] · g.mean().reindex(loads).round(3).to_dict() · g.std() 도 같게
#   ② ax.bar(loads, m.tolist(), yerr=s.tolist(), capsize=8) · [round(float(p.get_height()), 3) for p in ax.patches]
#   ③ groups = [df[df["운전부하"] == l]["압력"] for l in loads] · bp = ax.boxplot(groups, tick_labels=loads)
#      len(bp["boxes"]) · [round(float(m.get_ydata()[0]), 2) for m in bp["medians"]]
#
# TODO ①
# g = df.groupby("운전부하")["압력"]
# m = g.mean()____
# s = ____
# print(m.to_dict(), s.to_dict())

# TODO ②
# fig, ax = plt.subplots(figsize=(5, 4))
# ax.bar(loads, m.tolist(), ____=s.tolist(), capsize=8)
# print(len(ax.patches), [round(float(p.get_height()), 3) for p in ax.patches])
# plt.close("all")

# TODO ③
# groups = [df[df["운전부하"] == l]["압력"] for l in loads]
# fig, ax = plt.subplots(figsize=(5, 4))
# bp = ax.boxplot(____, tick_labels=loads)
# print(len(bp["boxes"]), [round(float(md.get_ydata()[0]), 2) for md in bp["medians"]])
# plt.close("all")
#
# [결과 해석]
#   - 평균은 164 와 158 로 6 정도 차이지만, 고부하의 표준편차(6.16)는 저부하(0.937)의 6배가 넘게 흩어져 있어요.
#   - 평균 막대만 보면 이 흩어짐이 안 보이고, 박스플롯의 상자 길이로 보입니다(고부하 쪽이 훨씬 깁니다).
#   - 그래서 평균을 비교할 땐 흩어짐 정보를 함께 보여 주는 그림을 곁들이세요.

# =====================================================================
# 실습 3 - 산점도와 상관, 그림 두 칸 묶어 저장하기
# =====================================================================
# [배울 것]
#   두 숫자 열의 관계는 산점도(ax.scatter(x, y))로 봅니다. 관계의 세기는 열1.corr(열2) 가 -1 ~ 1 숫자로 알려 줍니다
#   (0 에 가까우면 관계 약함, 1 이나 -1 에 가까우면 강함).
#   plt.subplots(1, 2) 는 칸 두 개(axes)를 주고, fig.suptitle 은 전체 제목, fig.tight_layout() 은 칸 겹침을 정리합니다.
#
#   [작은 예시 - 다른 숫자]
print("예시: 상관", round(pd.Series([1, 2, 3, 4]).corr(pd.Series([2, 4, 6, 8])), 3), "/ 반대로", round(pd.Series([1, 2, 3, 4]).corr(pd.Series([8, 6, 4, 2])), 3))
_fig, _axes = plt.subplots(1, 2, figsize=(6, 3))
_axes[0].scatter([1, 2, 3], [3, 2, 1])
_fig.suptitle("예시 전체 제목")
print("예시: 점", len(_axes[0].collections[0].get_offsets()), "개 / 칸", len(_axes))
plt.close("all")
#
# [문제]
#   ① 온도와 압력, 온도와 냉각효율의 상관(소수 셋째 자리)을 각각 찍으세요.
#   ② fig, axes = plt.subplots(1, 2, figsize=(9, 4)) 로 왼쪽 칸에 온도-압력, 오른쪽 칸에 온도-냉각효율 산점도를 그리고
#      왼쪽 칸의 점 개수를 찍으세요.
#   ③ fig.suptitle("온도와 관계") 와 tight_layout 을 하고, 전체 제목 글자(fig._suptitle.get_text())를 찍은 뒤
#      OUT 의 "03_관계.png" 로 저장하고 존재 확인 -> plt.close("all").
#
# [예상 결과]
#   ① 0.284 / -0.951
#   ② 점 120개
#   ③ 온도와 관계 / 파일 True
#
# 힌트 (1단: 방향)
#   ① 열 하나에게 "다른 열과의 상관" 을 묻습니다  ② 칸 묶음에서 0번, 1번 칸을 골라 각각 그립니다
#   ③ 전체 제목 -> 정리 -> 저장 -> 확인 순서
# 힌트 (2단: 거의 정답)
#   ① round(temp.corr(pres), 3) · round(temp.corr(df["냉각효율"]), 3)
#   ② axes[0].scatter(temp, pres) · axes[1].scatter(temp, df["냉각효율"]) · len(axes[0].collections[0].get_offsets())
#   ③ fig.suptitle("온도와 관계") · fig.tight_layout() · fig.savefig(path) · os.path.exists(path)
#
# TODO ①
# print(round(temp.corr(____), 3), round(temp.corr(____), 3))

# TODO ②
# fig, axes = plt.subplots(1, 2, figsize=(9, 4))
# axes[0].scatter(____, ____)
# axes[1].scatter(____, ____)
# print(len(axes[0].collections[0].get_offsets()))

# TODO ③
# fig.suptitle(____)
# fig.tight_layout()
# path = os.path.join(OUT, "03_관계.png")
# fig.savefig(____)
# print(fig._suptitle.get_text(), os.path.exists(path))
# plt.close("all")
#
# [결과 해석]
#   - 온도와 냉각효율은 -0.951 로 아주 강한 반대 관계(온도가 높을수록 효율이 낮은 경향)입니다.
#   - 온도와 압력은 0.284 로 약한 관계예요. 상관이 크다고 한쪽이 원인이라는 뜻은 아닙니다.
#   - 점 120개가 줄 수와 같으니 빠진 데이터는 없습니다.

# =====================================================================
# 실습 4 - 그룹 평균을 가로 막대로 그리기
# =====================================================================
# [배울 것]
#   groupby 평균은 ax.barh(이름 목록, 값 목록) 로 가로 막대로 그릴 수 있어요. 이름이 길 때 읽기 편합니다.
#   가로 막대는 길이가 '너비' 라서 p.get_width() 로 읽고, 축 이름은 세로가 아니라 ax.set_xlabel 로 답니다.
#
#   [작은 예시 - 다른 숫자]
_fig, _ax = plt.subplots(figsize=(4, 3))
_ax.barh(["가", "나"], [3.0, 5.0])
_ax.set_xlabel("예시 값")
print("예시: 막대", len(_ax.patches), "개 / 너비", [float(p.get_width()) for p in _ax.patches], "/ 가로 이름", _ax.get_xlabel())
plt.close("all")
#
# [문제]
#   ① 냉각기상태별 냉각효율 평균을 소수 둘째 자리로 반올림하고 작은 것부터 정렬해 g 로 찍으세요.
#   ② fig, ax = plt.subplots(figsize=(5, 3)) 로 g 의 이름·값 목록을 가로 막대로 그리고, 막대 개수와 너비 목록(소수 둘째 자리)을 찍으세요.
#   ③ 가로축 이름 '평균 냉각효율', 제목 '상태별 냉각효율' 을 달고 fig.tight_layout() 한 뒤, 제목 · 가로축 이름을 찍고
#      OUT 의 "04_상태별.png" 로 저장 -> 존재 확인 -> plt.close("all").
#
# [예상 결과]
#   ① 고장 20.13 / 저하 27.24 / 정상 46.95
#   ② 막대 3개 / 너비 [20.13, 27.24, 46.95]
#   ③ 상태별 냉각효율 / 평균 냉각효율 / 파일 True
#
# 힌트 (1단: 방향)
#   ① 그룹 평균(06단원) -> 반올림 -> 정렬(05단원)  ② 세로 막대 bar 의 가로 버전 함수  ③ 가로축 이름은 set_xlabel
# 힌트 (2단: 거의 정답)
#   ① g = df.groupby("냉각기상태")["냉각효율"].mean().round(2).sort_values()
#   ② ax.barh(g.index.tolist(), g.values.tolist()) · [round(float(p.get_width()), 2) for p in ax.patches]
#   ③ ax.set_xlabel(...) · ax.set_title(...) · fig.savefig(path) · os.path.exists(path)
#
# TODO ①
# g = df.groupby("냉각기상태")["냉각효율"]____
# print(g.to_dict())

# TODO ②
# fig, ax = plt.subplots(figsize=(5, 3))
# ax.barh(____, ____)
# print(len(ax.patches), [round(float(p.get_width()), 2) for p in ax.patches])

# TODO ③
# ax.set_xlabel(____)
# ax.set_title(____)
# fig.tight_layout()
# path = os.path.join(OUT, "04_상태별.png")
# fig.savefig(____)
# print(ax.get_title(), ax.get_xlabel(), os.path.exists(path))
# plt.close("all")
#
# [결과 해석]
#   - 고장 상태는 냉각효율이 20 정도로, 정상(47)의 절반도 안 됩니다.
#   - 가로 막대는 '길이' 가 너비라서 get_width 로 읽는다는 점만 기억하세요.

# =====================================================================
# 실습 5 - 그룹별 히스토그램을 두 칸으로 나란히 그리기
# =====================================================================
# [배울 것]
#   plt.subplots(1, 2) 로 칸 두 개를 만들고, 칸마다 다른 그룹의 히스토그램을 그리면 모양을 나란히 견줄 수 있어요.
#   칸마다 ax.set_title 을 달고, 막대 높이를 모두 더하면 그 그룹의 줄 수와 같아야 합니다(검산).
#
#   [작은 예시 - 다른 숫자]
_fig, _axes = plt.subplots(1, 2, figsize=(5, 2))
_axes[0].hist([1, 2, 2, 3], bins=2)
_axes[1].hist([5, 5, 6], bins=2)
print("예시: 칸별 막대 합", [int(sum(p.get_height() for p in a.patches)) for a in _axes])
plt.close("all")
#
# [문제]
#   ① loads 의 저부하·고부하 각각의 압력 줄 수를 dict 로 찍으세요(loads 순서).
#   ② fig, axes = plt.subplots(1, 2, figsize=(8, 3)) 로 왼쪽 칸에 저부하, 오른쪽 칸에 고부하 압력 히스토그램(bins=5,
#      edgecolor="white")을 그리고, 칸마다 제목을 loads 이름으로 달아 칸별 막대 높이 목록을 찍으세요.
#   ③ fig.tight_layout() 후 OUT 의 "05_부하별분포.png" 로 저장 -> 존재 확인 -> plt.close("all").
#
# [예상 결과]
#   ① {'저부하': 60, '고부하': 60}
#   ② 저부하 [9, 11, 6, 17, 17] / 고부하 [44, 2, 0, 11, 3]
#   ③ True
#
# 힌트 (1단: 방향)
#   ① 그룹별 개수 세기  ② 칸 묶음과 loads 를 짝지어 한 칸씩 그립니다  ③ 정리 -> 저장 -> 확인
# 힌트 (2단: 거의 정답)
#   ① df["운전부하"].value_counts().reindex(loads).to_dict()
#   ② for ax, l in zip(axes, loads): ax.hist(df[df["운전부하"] == l]["압력"], bins=5, edgecolor="white") · ax.set_title(l)
#      print(l, [int(p.get_height()) for p in ax.patches])
#   ③ fig.tight_layout() · fig.savefig(path) · os.path.exists(path)
#
# TODO ①
# print(df["운전부하"]____.reindex(loads).to_dict())

# TODO ②
# fig, axes = plt.subplots(1, 2, figsize=(8, 3))
# for ax, l in zip(axes, loads):
#     ax.hist(____, bins=5, edgecolor="white")
#     ax.set_title(____)
#     print(l, [int(p.get_height()) for p in ax.patches])

# TODO ③
# fig.tight_layout()
# path = os.path.join(OUT, "05_부하별분포.png")
# fig.savefig(____)
# print(os.path.exists(path))
# plt.close("all")
#
# [결과 해석]
#   - 저부하는 오른쪽 두 칸에 몰려 있고, 고부하는 맨 왼쪽 한 칸(44개)에 몰려 있어 모양이 다릅니다.
#   - 칸마다 구간이 다르게 잡혀서 막대 폭 비교는 조심하세요. 두 칸 모두 높이 합이 60이라 줄 수는 맞아요.
