# =====================================================================
#  02단원 입문 실습문제 — NumPy 배열 읽기·꺼내기·계산하기  (실습 5개)
# =====================================================================
#  한 줄 요약: CSV 를 NumPy 배열로 읽고, 슬라이싱으로 꺼내고, 한 번에 계산하고, 조건으로 고릅니다.
#
#  ★ 이 파일은 입문용: 풀이는 # TODO 자리에 직접 쓰세요.
#     (# 로 막아 둔 뼈대의 # 를 지우고 ____ 를 채우면 됩니다)
#  ★ [예상 결과] 의 숫자는 정답 코드를 실제로 돌려서 얻은 값입니다.
#  ★ 힌트는 2단입니다 (방향 -> 거의 정답). 막힐 때 한 단씩만 보세요.
#  ★ 실습 1 에서 만든 변수(full, air, tq, fail)를 뒤 실습이 그대로 씁니다. 순서대로 푸세요.
#  ★ 파일은 19_ai4i_샘플.csv (공작기계 800줄). 쓰는 도구: loadtxt · 슬라이싱 · astype ·
#    브로드캐스팅 · 불리언 인덱싱(& 포함) · mean. (결측 nan · IQR 은 03단원이라 안 나옵니다)

import csv
import os

import numpy as np


def dp(name):
    """실행 위치가 어디든 data 폴더를 찾아 주는 도우미 (원본과 같은 함수)"""
    here = os.path.dirname(os.path.abspath(__file__))
    for c in (
        os.path.join("data", name),
        os.path.join(here, "data", name),
        os.path.join(here, "..", "data", name),
    ):
        if os.path.exists(c):
            return c
    return os.path.join("data", name)


AI4I = dp("19_ai4i_샘플.csv")  # 경로만 적어 뒀습니다. 읽는 건 실습 1 입니다

# 원본 파일의 열: 0 UID / 1 제품타입(H·L·M 글자!) / 2 공기온도_K / 3 공정온도_K /
#                 4 회전속도_rpm / 5 토크_Nm / 6 공구마모_min / 7 고장여부(1 = 고장)
# 제품타입(글자)을 빼고 읽으면 열 번호가 아래처럼 한 칸씩 당겨집니다. 외우지 말고 이 표를 보세요.
#    0 UID   1 공기온도   2 공정온도   3 회전속도   4 토크   5 공구마모   6 고장여부


# =====================================================================
# 실습 1 — CSV 를 배열로 읽고 크기 보기
# =====================================================================
# [배울 것]
#   np.loadtxt 는 CSV 를 숫자 배열로 읽습니다. 숫자만 읽을 수 있어서, 글자 열은
#   usecols=(읽을 열 번호들) 로 빼고 읽어야 합니다. 읽은 뒤 .shape 는 (줄 수, 열 수) 입니다.
#
# [작은 예시] 이 코드는 그대로 실행됩니다 (작은 배열).
# small = np.array([[1, 10.5, 3], [2, 11.5, 4]])
# print("예시 shape:", small.shape, "차원:", small.ndim, "dtype:", small.dtype)
# print("예시 둘째 열만:", small[:, 1])

# [문제]
#   ① ★함정 — 아무 손잡이 없이 loadtxt 로 읽으면 어떤 오류가 나는지 try / except 로 받아
#      오류 이름과 메시지를 찍으세요 (첫 줄은 건너뜁니다: skiprows=1).
# try:
#     a = np.loadtxt(AI4I, skiprows=1)
# except ValueError as e:
#     print(e)
#   ② 제품타입(원본 1번 열)을 빼고 읽어 full 로 두고, shape · ndim · dtype 을 찍으세요.
full = np.loadtxt(
    AI4I, delimiter=",", encoding="utf-8-sig", skiprows=1, usecols=(0, 2, 3, 4, 5, 6, 7)
)
# print(full.shape)
# print(full.ndim)
# print(full.dtype)
#   ③ 꺼내 두기 — air = 공기온도 열, tq = 토크 열, fail = 고장여부 열 (위 표의 번호).
#      각각 길이를 찍으세요.
air, tq, fail = full[:, 1], full[:, 4], full[:, 6]
# print(air.size)
# print(tq.size)
# print(fail.size)
#
# [예상 결과]
#   ① ValueError - could not convert string 'H' to float64 at row 0, column 2.
#   ② (800, 7) 2 float64
#   ③ 800 800 800
#
# 힌트 (2단)
#   [1단 · 방향]
#     ① 읽는 줄을 try 아래에 두고, 오류는 except ValueError as e: 로 받습니다.
#     ② usecols 에는 ★원본 번호로 읽을 열만 적습니다. 글자 열(1번)만 빠지면 됩니다.
#     ③ 2차원 배열에서 한 열은 full[:, 열번호] 입니다 (콜론 = 모든 줄).
#   [2단 · 거의 정답]
#     ① try: np.loadtxt(AI4I, delimiter=",", skiprows=1, encoding="utf-8-sig")
#        except ValueError as e: print(type(e).__name__, "-", e)
#     ② usecols=(0, 2, 3, 4, 5, 6, 7)
#     ③ air = full[:, 1] · tq = full[:, 4] · fail = full[:, 6]
#
# TODO ①
# try:
#     np.loadtxt(AI4I, delimiter=",", skiprows=1, encoding="utf-8-sig")
# except ValueError as e:
#     print(type(e).__name__, "-", e)

# TODO ②
# full = np.loadtxt(AI4I, delimiter=",", skiprows=1, encoding="utf-8-sig", usecols=(____))
# print(full.shape, full.ndim, full.dtype)

# TODO ③
# air = full[:, ____]
# tq = full[:, ____]
# fail = full[:, ____]
# print(len(air), len(tq), len(fail))

# [결과 해석]
#   loadtxt 는 글자 'H' 를 숫자로 못 바꿔서 멈춥니다. 글자 열을 usecols 로 빼면 읽힙니다.
#   shape (800, 7) 은 "800줄 x 7칸" 이라는 뜻이고, 숫자 배열이라 dtype 은 float64 입니다.


# =====================================================================
# 실습 2 — 원하는 칸만 꺼내기 (인덱싱·슬라이싱)
# =====================================================================
# [배울 것]
#   배열은 [줄, 열] 순서로 꺼냅니다. 번호는 0 부터, -1 은 맨 끝입니다.
#   a[시작:끝] 슬라이싱의 ★끝은 포함되지 않습니다. 콜론 하나(:)는 "전부" 입니다.
#
# [작은 예시] 이 코드는 그대로 실행됩니다.
# grid = np.array([[10, 11, 12], [20, 21, 22], [30, 31, 32]])
# print("예시 첫 줄:", grid[0], "/ 마지막 줄:", grid[-1])
# print("예시 1줄 2열:", grid[1, 2], "/ 둘째 열 전체:", grid[:, 1], "/ 앞 2개:", grid[:, 1][:2])

# [문제] (실습 1 의 full · air 를 씁니다)
#   ① 첫 줄과 마지막 줄을 찍으세요.
# print(full[0], full[-1])
#   ② 공기온도 air 의 앞 5개를 찍고, 최솟값·최댓값도 찍으세요.
# print(air[:5], np.max(air), np.min(air))
#   ③ 공정온도·회전속도 두 열(위 표의 2번, 3번 열)을 슬라이싱으로 꺼내 앞 5줄을 찍으세요.
# print(full[:5, 2:4])
#
# [예상 결과]
#   ① [1.000e+00 3.004e+02 3.099e+02 1.503e+03 4.200e+01 2.280e+02 0.000e+00]
#      [ 800.   299.6  309.4 1761.    51.   158.     0. ]
#   ② [300.4 300.7 301.1 301.4 297.8] 294.2 306.2
#   ③ [[ 309.9 1503. ]
#       [ 310.7 1460. ]
#       [ 312.6 1190. ]
#       [ 311.5 1815. ]
#       [ 308.6 1873. ]]
#
# 힌트 (2단)
#   [1단 · 방향]
#     ① 줄 번호만 적으면 그 줄 전체입니다. 마지막은 음수 번호.
#     ② 이미 만든 air 에 [:5] 를 쓰고, 최소·최대는 배열의 메서드입니다.
#     ③ 열 범위는 시작:끝 이고 끝은 안 들어갑니다. 2번, 3번이 모두 들어오려면 끝을 얼마로?
#   [2단 · 거의 정답]
#     ① full[0] · full[-1]
#     ② air[:5] · air.min() · air.max()
#     ③ full[:5, 2:4]
#
# TODO ①
# print(full[____])
# print(full[____])

# TODO ②
# print(air[:____], air.min(), air.max())

# TODO ③
# print(full[:5, ____:____])

# [결과 해석]
#   full[0] 은 첫 줄(UID 1), full[-1] 은 마지막 줄(UID 800)입니다. 줄 수가 800 이라 마지막 번호는 799 지만 -1 이면 편합니다.
#   슬라이싱 끝(2:4 의 4)은 포함되지 않아서 2번, 3번 열만 나옵니다.


# =====================================================================
# 실습 3 — 배열 전체를 한 번에 계산하기 (브로드캐스팅)  + 정수로 바꾸기
# =====================================================================
# [배울 것]
#   배열에 숫자 하나를 빼거나 곱하면 모든 칸에 한 번에 적용됩니다 (for 문이 필요 없어요).
#   .astype(int) 는 소수를 정수로 바꾸는데, ★소수점 아래를 "버립니다" (0 쪽으로 자름).
#
# [작은 예시] 이 코드는 그대로 실행됩니다.
# t = np.array([20.5, 21.7, 18.2, 19.9])
# print("예시 -20:", t - 20)
# print("예시 정수로:", (t - 20).astype(int))  # 0.5 -> 0, 1.7 -> 1, -1.8 -> -1 (버림)
# print("예시 내림:", np.floor(t - 20).astype(int))  # -1.8 -> -2 (내림)

# [문제] (실습 1 의 air 를 씁니다. 공기온도는 300 K 근처입니다)
#   ① dev = air - 300 을 만들어 앞 5개를 찍으세요 (np.round 로 소수 첫째 자리).
# dev = np.round(air - 300, 1)
# print(dev[:5])
#   ② ★함정 — dev 의 앞 5개를 astype(int) 로 바꾼 것과 np.floor(dev) 를 astype(int) 로 바꾼 것을
#      나란히 찍어 보세요. 5번째 값(-2.2)이 어떻게 다른가요?
# print(dev[:5].astype(int))
# print(np.floor(dev)[:5].astype(int))
#   ③ 전체 800개에서 두 방법의 결과가 다른 칸이 몇 개인지 찍으세요.
# print((dev.astype(int) != np.floor(dev).astype(int)).sum())
#
# [예상 결과]
#   ① [ 0.4  0.7  1.1  1.4 -2.2]
#   ② [ 0  0  1  1 -2]
#      [ 0  0  1  1 -3]
#   ③ 363
#
# 힌트 (2단)
#   [1단 · 방향]
#     ① 배열에서 숫자를 빼기만 하면 됩니다. 반올림은 np.round(배열, 자리수).
#     ② 같은 dev[:5] 에 방법 두 개를 각각 씁니다.
#     ③ 두 800개 배열을 != 로 비교하면 참/거짓 배열이 나옵니다. 참(True)의 개수는 sum() 입니다.
#   [2단 · 거의 정답]
#     ① dev = air - 300 · np.round(dev[:5], 1)
#     ② dev[:5].astype(int) · np.floor(dev[:5]).astype(int)
#     ③ (dev.astype(int) != np.floor(dev).astype(int)).sum()
#
# TODO ①
# dev = air - ____
# print(np.round(dev[:5], 1))

# TODO ②
# print(dev[:5].astype(____))
# print(np.floor(dev[:5]).astype(int))

# TODO ③
# print((dev.astype(int) != np.floor(dev).astype(int)).____())

# [결과 해석]
#   astype(int) 는 -2.2 를 -2 로(0 쪽으로), floor 는 -3 으로(아래쪽으로) 바꿉니다. 양수에선 같지만 음수에선 달라요.
#   음수가 섞인 값을 정수로 바꿀 땐 "버림" 인지 "내림" 인지 먼저 정하세요. (800칸 중 363칸이 달랐습니다)


# =====================================================================
# 실습 4 — 조건에 맞는 줄 고르기 (불리언 인덱싱)
# =====================================================================
# [배울 것]
#   배열 > 값 은 칸마다 참/거짓을 담은 배열을 만듭니다. 참(True)을 세면 건수(sum),
#   평균을 내면 비율(mean)이 됩니다. 이 참/거짓 배열을 [ ] 안에 넣으면 참인 칸만 꺼내집니다.
#
# [작은 예시] 이 코드는 그대로 실행됩니다.
# x = np.array([5, 12, 7, 20, 9])
# big = x > 8
# print("예시 참/거짓:", big, "/ 건수:", big.sum(), "/ 비율:", big.mean())
# print("예시 8 초과만 꺼내기:", x[big], "/ 그 평균:", x[big].mean())

# [문제] (실습 1 의 tq · fail 을 씁니다)
#   ① 토크 tq 가 60 보다 큰 줄의 건수와 비율(%, 소수 첫째 자리)을 찍으세요.
print((tq > 60).sum())
print(np.mean((tq > 60)))
#   ② bad = fail == 1 (고장인가)로 두고, 고장 건수와 고장률(%, 소수 첫째 자리)을 찍으세요.
bad = fail == 1
print(bad.sum())
print(np.mean(bad))

#   ③ 고장 줄의 토크 평균과 정상 줄(~bad)의 토크 평균을 소수 둘째 자리로 찍으세요.
print(round(np.mean(full[:, 4][bad]), 2))
print(round(np.mean(full[:, 4][~bad]), 2))
# [예상 결과]
#   ① 20 2.5
#   ② 48 6.0
#   ③ 44.28 40.37
#
# 힌트 (2단)
#   [1단 · 방향]
#     ① 예시의 big 과 같은 모양입니다. 비율은 평균에 100 을 곱합니다.
#     ② fail 이 1 인지 묻는 == 입니다. 건수·비율은 ① 과 같은 방법입니다.
#     ③ bad 를 tq 의 [ ] 안에 넣어 고장 줄만 꺼내 평균을 냅니다. 반대(정상)는 앞에 ~ 를 붙입니다.
#   [2단 · 거의 정답]
#     ① hi = tq > 60 · hi.sum() · round(hi.mean() * 100, 1)
#     ② bad = fail == 1 · bad.sum() · round(bad.mean() * 100, 1)
#     ③ round(tq[bad].mean(), 2) · round(tq[~bad].mean(), 2)
#
# TODO ①
# hi = tq > ____
# print(hi.sum(), round(hi.mean() * 100, 1))

# TODO ②
# bad = fail == ____
# print(bad.sum(), round(bad.mean() * 100, 1))

# TODO ③
# print(round(tq[bad].mean(), 2), round(tq[~bad].mean(), 2))

# [결과 해석]
#   고장 줄은 800줄 중 48줄(6.0%)이고, 고장 줄의 평균 토크(44.28)가 정상 줄(40.37)보다 조금 큽니다.
#   다만 평균 차이 하나로 "토크가 원인" 이라고 단정할 수는 없습니다. 비교의 출발점일 뿐이에요.


# =====================================================================
# 실습 5 — 조건 두 개를 겹쳐서 고르기 (&)
# =====================================================================
# [배울 것]
#   조건 두 개를 "둘 다" 만족하는 줄을 고르려면 각 조건을 ( ) 로 감싸고 & 로 잇습니다.
#   배열에서는 and 가 아니라 & 를 쓰고, 괄호를 빼먹으면 오류가 납니다.
#
# [작은 예시] 이 코드는 그대로 실행됩니다.
# p = np.array([5, 12, 7, 20, 9])
# q = np.array([1, 0, 1, 1, 0])
# both_pq = (p > 6) & (q == 1)
# print("예시 둘 다 만족:", both_pq, "/ 건수:", both_pq.sum(), "/ 해당 p 값:", p[both_pq])

# [문제] (실습 1 의 full · tq · fail 을 씁니다)
#   ① wear = 공구마모 열(위 표의 5번)을 꺼내고, 토크 tq 가 50 보다 크고 wear 가 200 보다 큰
#      줄을 hard 로 두어 건수를 찍으세요.
wear = full[:, 5]
hard = (tq > 50) & (wear > 200)
print(hard.sum())
#   ② hard 인 줄 중 고장(fail 이 1)인 줄이 몇 줄인지 정수로 찍으세요.
print(hard[fail == 1].sum())
#   ③ hard 줄의 고장률(%)과 나머지 줄(~hard)의 고장률(%)을 소수 첫째 자리로 찍으세요.
print(fail[hard].mean())
print(fail[~hard].mean())

#
# [예상 결과]
#   ① 24
#   ② 6
#   ③ 25.0 5.4
#
# 힌트 (2단)
#   [1단 · 방향]
#     ① 조건 두 개를 각각 ( ) 로 감싸 & 로 잇습니다. 건수는 sum() 입니다.
#     ② fail[hard] 는 hard 인 줄의 고장여부만 꺼냅니다. 합계가 고장 건수입니다. int() 로 감싸면 정수로 보입니다.
#     ③ fail[hard].mean() 에 100 을 곱합니다. 반대 줄은 ~hard 입니다.
#   [2단 · 거의 정답]
#     ① wear = full[:, 5] · hard = (tq > 50) & (wear > 200) · hard.sum()
#     ② int(fail[hard].sum())
#     ③ round(fail[hard].mean() * 100, 1) · round(fail[~hard].mean() * 100, 1)
#
# TODO ①
# wear = full[:, ____]
# hard = (tq > ____) & (wear > ____)
# print(hard.sum())

# TODO ②
# print(int(fail[____].sum()))

# TODO ③
# print(round(fail[hard].mean() * 100, 1), round(fail[~hard].mean() * 100, 1))

# [결과 해석]
#   토크도 크고 공구도 많이 닳은 24줄은 고장률이 25.0% 로, 나머지(5.4%)보다 훨씬 높습니다.
#   조건을 겹치면 줄 수는 줄지만 위험한 줄을 더 잘 가려낼 수 있습니다.
