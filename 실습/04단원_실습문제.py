# =====================================================================
#  04단원 실습 문제 (입문용) - Pandas: 표 열기 · 구조 보기 · describe · 세기 · 저장
# =====================================================================
# 한 줄 요약: CSV 를 표(DataFrame)로 열고, 크기와 열을 확인하고, 빈 칸과 가짜 숫자를 가려내고, 세고, 저장합니다.
# ★ 이 파일은 입문용입니다. 풀이는 # TODO 자리에 직접 채우세요. (빈칸 ____ 를 채우면 됩니다)
# 실습 5개, 소문항마다 도구는 딱 하나입니다. [예상 결과] 와 맞으면 성공이에요.
# 힌트는 2단입니다. (1단: 방향 → 2단: 거의 정답) 막힐 때 한 단씩만 보세요.
# 기억할 문장 하나: "읽었으면 shape 를 본다."
# 쓰는 pandas 는 3.x 기준입니다. pandas 2 라면 글자 열 dtype 이 str 대신 object 로 찍힙니다.
import os

import pandas as pd


def dp(name):
    """실행 위치가 어디든 data 폴더를 찾아 주는 도우미 (01·02·03단원과 같은 함수)"""
    here = os.path.dirname(os.path.abspath(__file__))
    for c in (
        os.path.join("data", name),
        os.path.join(here, "data", name),
        os.path.join(here, "..", "data", name),
    ):
        if os.path.exists(c):
            return c
    return os.path.join("data", name)


LOG = dp(
    "15_사출성형_로그_28_261113_2.csv"
)  # 16줄 7열. 실습 1·2 에서 읽습니다 (맨 앞에 BOM 이 있어요)
DIE = dp("16_diecasting_30_261117_1.csv")  # 202줄 7열. 실습 3·4 에서 읽습니다
OUT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "outputs", "04단원_입문"
)  # 실습 4 저장 폴더

# 열 이름은 파일에 적힌 이름 그대로 부릅니다 (열 번호는 안 씁니다).
#   LOG: 측정시각 · 사출기(글자) · 배럴온도 · 사출압력 · 스크루속도 · 누적샷 · 불량여부(0/1)
#   DIE: 샷 · 실린더압력 · 주조압력 · 사이클타임 · 비스킷두께 · 형체력 · 상태(0/1)
# 변수 이름: log(LOG 표) log2(가짜 숫자를 빈 칸으로 본 표) die(DIE 표)
# 단위는 파일에 안 적혀 있어서 단위는 말하지 않습니다.

# print("파일 확인:", os.path.exists(LOG), os.path.exists(DIE))

# =====================================================================
# 실습 1 - 표 열고 뼈대 보기 (read_csv · shape · columns · dtypes · head)
# =====================================================================
# [배울 것] pd.read_csv 로 CSV 를 표로 엽니다. 열고 나면 먼저 shape(줄 수, 열 수), columns(열 이름),
#   dtypes(열마다 종류), head(앞 몇 줄)로 뼈대를 확인합니다. 한글 CSV 는 encoding="utf-8-sig" 를 주면
#   맨 앞의 보이지 않는 표시(BOM)가 열 이름에 안 붙습니다.
# [작은 예시] (파일 대신 작은 표를 직접 만든 시연입니다)
# _demo = pd.DataFrame({"이름": ["가", "나", "다"], "점수": [80, 90.5, 70]})
# print("예시 shape:", _demo.shape)  # (3, 2)
# print("예시 열:", _demo.columns.tolist())
# print(_demo.dtypes)
# print(_demo.head(2))
#
# [문제]
#   ① LOG 를 utf-8-sig 로 읽어 log 로 두고 shape 를 찍으세요
log = pd.read_csv(LOG, encoding="utf-8-sig")
print(log.shape)
#   ② log 의 열 이름을 리스트로 찍고, 이어서 dtypes 를 찍으세요
print(log.columns.tolist())
print(log.dtypes)
#   ③ log 의 앞 3줄을 찍으세요
print(log.head(3))
#
# [예상 결과]
#   ① (16, 7)
#   ② ['측정시각', '사출기', '배럴온도', '사출압력', '스크루속도', '누적샷', '불량여부']
#      dtypes: 측정시각 str · 사출기 str · 배럴온도 float64 · 사출압력 float64 · 스크루속도 float64 · 누적샷 int64 · 불량여부 int64
#   ③              측정시각  사출기   배럴온도  사출압력  스크루속도   누적샷  불량여부
#      0  2024-05-07 08:00  1호기  201.2  1.32   45.1  1200     0
#      1  2024-05-07 08:01  1호기  201.5  1.33   45.0  1201     0
#      2  2024-05-07 08:02  1호기    NaN  1.31   44.9  1202     0
#
#  ── 힌트 (2단) ─────────────────────────────────────────────────
#   [1단 · 방향] ① 읽는 함수 이름은 read_ 로 시작합니다 ② 열 이름은 표의 .columns, 종류는 .dtypes
#                ③ 앞 몇 줄 보는 함수에 숫자를 줍니다
#   [2단 · 거의 정답]
#     ① log = pd.read_csv(LOG, encoding="utf-8-sig") / print(log.shape)
#     ② print(log.columns.tolist()) / print(log.dtypes)
#     ③ print(log.head(3))
#
# [결과 해석] shape (16, 7) 은 "16줄, 7열" 입니다. 3번 줄(번호 2)의 배럴온도가 NaN 인데, NaN 은 칸이 비었다는 표시예요.
#   숫자 열인데 dtype 이 float64 인 것도 NaN 이 섞여 있어서입니다.

print("=" * 60)
print("[실습 1] 표 열고 뼈대 보기")

# TODO ① 읽기
# log = None  # pd.read_csv(LOG, encoding="____")
# print(log.shape)

# TODO ② 열 이름과 dtypes
# print(log.____.tolist())
# print(log.____)

# TODO ③ 앞 3줄
# print(log.head(____))

# =====================================================================
# 실습 2 - 빈 칸 세기와 가짜 숫자 (isna · describe · na_values)
# =====================================================================
# [배울 것] df.isna() 는 "빈 칸이야?" 를 칸마다 묻고, .sum() 을 붙이면 열마다 빈 칸 개수가 나옵니다.
#   df["열"].describe() 는 개수·평균·최솟값·최댓값 같은 요약입니다. 그런데 센서가 못 읽을 때 빈 칸 대신
#   999 나 -999 를 적어 두는 경우가 있어요. 이건 빈 칸이 아니라 '가짜 숫자'라서 na_values 로 따로 알려 줘야 합니다.
# [작은 예시]
# _s = pd.DataFrame({"a": [1.0, None, 3.0], "b": [10, 999, 30]})
# print("예시 열별 빈 칸:", _s.isna().sum().to_dict())  # a 1, b 0
# _s2 = pd.DataFrame({"b": [10, 999, 30]}).replace(
#     999, float("nan")
# )  # 시연용. 아래 문제는 read_csv 로 합니다
# print("예시 999 를 빈 칸으로 본 뒤 b 의 빈 칸:", _s2["b"].isna().sum())  # 1
#
# [문제]
#   ① log 의 열별 빈 칸 개수를 찍고, 표 전체 빈 칸 수도 찍으세요
print(log.isna().sum())
print(log.isna().sum().sum())
#   ② ★함정(이 단원 첫 번째): log["배럴온도"].describe() 를 찍고 max 와 평균을 보세요.
#      그리고 log["스크루속도"] 의 최솟값(min)도 찍으세요
print(log["배럴온도"].describe())
print(log["스크루속도"].min())
#   ③ 999 와 -999 를 빈 칸으로 보라고(na_values) 다시 읽어 log2 로 두고, 표 전체 빈 칸 수와
#      배럴온도·스크루속도의 평균(소수 둘째 자리)을 찍으세요

log2 = pd.read_csv(LOG, encoding="utf-8-sig", na_values=[999, -999])
print(log2.isna().sum().sum())
print(round(log2["배럴온도"].mean(), 2))
print(round(log2["스크루속도"].mean(), 2))

#
# [예상 결과]
#   ① 측정시각 0 · 사출기 1 · 배럴온도 2 · 사출압력 1 · 스크루속도 1 · 누적샷 0 · 불량여부 0 / 전체 5
#   ② 배럴온도 count 14 · mean 257.9 · max 999.0 / 스크루속도 min -999.0
#   ③ 전체 빈 칸 8 (5 에서 늘어남) / 배럴온도 평균 200.89 / 스크루속도 평균 44.6
#
#  ── 힌트 (2단) ─────────────────────────────────────────────────
#   [1단 · 방향] ① 칸마다 묻고(isna) 열마다 합, 표 전체는 합을 한 번 더 ② 열 하나는 표["열 이름"] 으로 꺼냅니다
#                ③ read_csv 에 na_values 손잡이로 리스트를 줍니다
#   [2단 · 거의 정답]
#     ① log.isna().sum() / log.isna().sum().sum()
#     ② log["배럴온도"].describe() / log["스크루속도"].min()
#     ③ log2 = pd.read_csv(LOG, encoding="utf-8-sig", na_values=[999, -999])
#        log2["배럴온도"].mean() / log2["스크루속도"].mean()
#
# [결과 해석] 배럴온도의 보통 값은 200 대인데 평균이 257.9 로 부풀었고, 스크루속도 평균은 -94.5 로 말이 안 됩니다.
#   범인은 999 와 -999 라는 가짜 숫자예요. 빈 칸으로 바꾸고 다시 구하면 평균이 200.89 와 44.6 으로 자연스러워집니다.
#   describe() 는 숫자만 보고 계산하니, "이 값이 말이 되나?" 는 사람이 봐야 해요.

print("=" * 60)
print("[실습 2] 빈 칸과 가짜 숫자")

# TODO ① 열별 빈 칸과 전체 빈 칸
# print(log.isna().____())
# print(log.isna().sum().____())

# TODO ② 배럴온도 describe, 스크루속도 min
# print(log["배럴온도"].____())
# print(log["스크루속도"].min())

# TODO ③ 999, -999 를 빈 칸으로 보고 다시 읽기
log2 = None  # pd.read_csv(LOG, encoding="utf-8-sig", na_values=[____, ____])
# print(log2.isna().sum().sum(), round(log2["배럴온도"].mean(), 2), round(log2["스크루속도"].mean(), 2))

# =====================================================================
# 실습 3 - 세기와 요약 (value_counts · describe)
# =====================================================================
# [배울 것] value_counts() 는 한 열에서 값이 몇 번씩 나왔는지 세어 줍니다(0/1 이나 글자 열에 좋아요).
#   describe() 는 숫자 열의 개수(count)·평균(mean)·가운데 값(50%)을 한 번에 보여 줍니다.
#   평균과 가운데 값이 많이 다르면 값이 한쪽으로 몰렸거나 두 덩어리라는 신호입니다.
# [작은 예시]
_c = pd.Series(["A", "B", "A", "A", "B"])
print("예시 세기:", _c.value_counts().to_dict())  # A 3, B 2
print(
    "예시 count/mean/50%:",
    pd.Series([1, 2, 3, 100]).describe()[["count", "mean", "50%"]].to_dict(),
)
#
# [문제] (다이캐스팅 표 202줄)
#   ① DIE 를 utf-8-sig 로 읽어 die 로 두고 shape 를 찍으세요
die = pd.read_csv(DIE, encoding="utf-8-sig")
print(die.shape)
#   ② die["상태"] (0/1 열)의 종류별 개수를 찍으세요
print(die["상태"].value_counts())
#   ③ die["주조압력"] 의 개수(count) · 평균 · 가운데 값(50%)을 소수 첫째 자리로 찍으세요
d = die["주조압력"].describe()
print(d["count"], d["mean"], d["50%"])

# [예상 결과]
#   ① (202, 7)
#   ② 상태 0 이 182개, 1 이 20개 (합 202)
#   ③ count 188.0 / mean 848.7 / 50% 1037.0
#
#  ── 힌트 (2단) ─────────────────────────────────────────────────
#   [1단 · 방향] ① 실습 1 의 읽기와 같습니다 ② 한 열에서 종류별 세는 함수 ③ describe 결과에서 이름표로 꺼냅니다
#   [2단 · 거의 정답]
#     ① die = pd.read_csv(DIE, encoding="utf-8-sig")
#     ② die["상태"].value_counts()
#     ③ d = die["주조압력"].describe().round(1) / print(d["count"], d["mean"], d["50%"])
#
# [결과 해석] 주조압력은 202줄인데 count 가 188 이라 14칸이 비어 있습니다(describe 는 빈 칸을 빼고 셉니다).
#   그리고 평균(848.7)이 가운데 값(1037.0)보다 훨씬 낮아요. 값들이 한 덩어리가 아니라 낮은 쪽에 따로 몰린 값이 있다는 신호입니다.

print("=" * 60)
print("[실습 3] 세기와 요약")

# TODO ① 읽기
# die = None  # pd.read_csv(DIE, encoding="utf-8-sig")
# print(die.shape)

# TODO ② 상태 종류별 개수
# print(die["상태"].____())

# TODO ③ 주조압력 요약
# d = die["주조압력"].describe().round(1)
# print(d["____"], d["mean"], d["50%"])

# =====================================================================
# 실습 4 - 저장하고 다시 읽기 (to_csv · index=False)
# =====================================================================
# [배울 것] df.to_csv(경로) 로 표를 파일로 저장합니다. 그냥 저장하면 줄 번호(index)가 새 열로 같이 저장되어
#   다시 읽을 때 'Unnamed: 0' 이라는 이상한 열이 생깁니다. 줄 번호가 필요 없으면 index=False 를 줍니다.
#   폴더가 없으면 os.makedirs(폴더, exist_ok=True) 로 먼저 만듭니다.
# [작은 예시] (파일을 만들지 않고 글자로만 보는 시연입니다)
_t = pd.DataFrame({"x": [1, 2], "y": [3, 4]})
print("예시 index=False:\n" + _t.to_csv(index=False))  # 줄 번호 없음
print("예시 기본값:\n" + _t.to_csv())  # 맨 앞에 줄 번호 열이 생김
#
# [문제] (die 의 앞 5줄을 저장합니다. 실습 3 의 die 가 필요해요)
#   ① 저장 폴더 OUT 을 만드세요 (이미 있어도 오류 없이)
os.makedirs("실습/OUT", exist_ok=True)  # 폴더 만들기
#   ② ★함정(이 단원 두 번째): die.head(5) 를 index=False, encoding="utf-8-sig" 로 OUT 안의 "die5.csv" 에 저장하세요
path = os.path.join("실습/OUT", "die5.csv")  # 파일 만들기
data = die.head(5).to_csv(path, index=False, encoding="utf-8-sig")  # 집어 넣기


#   ③ 저장한 파일을 다시 읽어 shape 와 열 이름을 찍으세요
r = pd.read_csv(path, encoding="utf-8-sig")
print(r)
#
# [예상 결과]
#   ③ (5, 7) / ['샷', '실린더압력', '주조압력', '사이클타임', '비스킷두께', '형체력', '상태']
#      (index=False 를 빼고 저장하면 (5, 8) 이 되고 첫 열 이름이 'Unnamed: 0' 으로 나옵니다)
#
#  ── 힌트 (2단) ─────────────────────────────────────────────────
#   [1단 · 방향] ① os 의 폴더 만드는 함수 ② 표.to_csv(경로, 손잡이들) ③ 다시 읽기는 실습 1 과 같습니다
#   [2단 · 거의 정답]
#     ① os.makedirs(OUT, exist_ok=True)
#     ② path = os.path.join(OUT, "die5.csv") / die.head(5).to_csv(path, index=False, encoding="utf-8-sig")
#     ③ back = pd.read_csv(path, encoding="utf-8-sig") / print(back.shape, back.columns.tolist())
#
# [결과 해석] 저장하고 다시 읽었을 때 shape 가 원래와 같아야 "제대로 저장됐다" 고 믿을 수 있습니다.
#   줄 번호 열이 따라붙으면 열이 하나 늘어서 (5, 8) 이 됩니다. 저장 뒤에는 꼭 shape 를 비교해 보세요.

print("=" * 60)
print("[실습 4] 저장하고 다시 읽기")

# TODO ① 폴더 만들기
# os.makedirs(____, exist_ok=True)

# TODO ② 저장
# path = os.path.join(OUT, "die5.csv")
# die.head(5).to_csv(path, ____=False, encoding="utf-8-sig")

# TODO ③ 다시 읽어 확인
# back = pd.read_csv(path, encoding="utf-8-sig")
# print(back.____, back.columns.tolist())

# =====================================================================
# 실습 5 - 조건으로 줄 거르기 (참/거짓 거르기)
# =====================================================================
# [배울 것] 표[표["열"] == 값] 은 조건이 참인 줄만 남긴 새 표를 줍니다. 안쪽 표["열"] == 값 은 줄마다
#   참/거짓을 만들고, 바깥 대괄호가 참인 줄만 고릅니다. 거른 표도 shape 와 열 하나의 mean 을 똑같이 쓸 수 있어요.
# [작은 예시] (정답이 아니라 작은 표로 한 시연입니다)
_g = pd.DataFrame({"반": ["A", "B", "A"], "점수": [70, 90, 80]})
print("예시 A 반 shape:", _g[_g["반"] == "A"].shape)  # (2, 2)
print("예시 A 반 평균:", _g[_g["반"] == "A"]["점수"].mean())  # 75.0
#
# [문제] (실습 3 의 die 가 필요해요)
#   ① die 에서 상태가 1 인 줄만 거른 표를 bad 로 두고 shape 를 찍으세요
bad = die[die["상태"] == 1]
print(bad.shape)
#   ② bad 의 사이클타임 평균을 소수 둘째 자리로 찍으세요
print(round(bad["사이클타임"].describe()["mean"], 2))
#   ③ 상태가 0 인 줄만 거른 표를 good 으로 두고 사이클타임 평균을 소수 둘째 자리로 찍으세요
good = die[die["상태"] == 0]
print(round(good["사이클타임"].describe()["mean"], 2))
#
# [예상 결과]
#   ① (20, 7)
#   ② 437.76
#   ③ 27.67
#
#  ── 힌트 (2단) ─────────────────────────────────────────────────
#   [1단 · 방향] ① 표[ 표["상태"] 가 1 인가 ] 모양 ② 거른 표에서 열 하나 꺼내 mean ③ ① 과 같은데 값만 0
#   [2단 · 거의 정답]
#     ① bad = die[die["상태"] == 1] / print(bad.shape)
#     ② round(bad["사이클타임"].mean(), 2)
#     ③ good = die[die["상태"] == 0] / round(good["사이클타임"].mean(), 2)
#
# [결과 해석] 상태 1 인 20줄의 사이클타임 평균(437.76)이 상태 0 의 평균(27.67)보다 훨씬 큽니다.
#   다만 평균은 튄 값 몇 개에 끌려갈 수 있으니, 왜 그런지는 값을 직접 열어 확인해야 해요.

print("=" * 60)
print("[실습 5] 조건으로 줄 거르기")

# TODO ① 상태 1 인 줄 거르기
# bad = die[die["상태"] == ____]
# print(bad.shape)

# TODO ② bad 의 사이클타임 평균
# print(round(bad["사이클타임"].____(), 2))

# TODO ③ 상태 0 인 줄의 사이클타임 평균
# good = die[die["상태"] == ____]
# print(round(good["사이클타임"].mean(), 2))

print("=" * 60)
print("입문 실습 5개 끝. 수고하셨습니다.")
