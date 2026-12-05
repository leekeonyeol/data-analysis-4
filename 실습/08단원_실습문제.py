# =====================================================================
#  08단원 입문 실습  (이상치 · 중복 - IQR · Z-score · 경계 밖 줄 보기 · 중복 지우기)
# =====================================================================
# 이 파일은 입문용: 풀이는 # TODO 자리에 직접 쓰세요. 뼈대(____ 빈칸)는 주석으로 적어 두었으니
# 주석 기호(#)를 지우고 ____ 를 채우면 됩니다. [예상 결과] 와 같으면 성공입니다.
# 기억할 문장: "이상치는 틀린 값이 아니라 멀리 있는 값이다."
# 실습 5개. 함정은 실습 2 (개수만 보지 말고 줄을 본다) 와 실습 4 (무엇이 '같다' 인가) 에 하나씩 있습니다.
import os

import pandas as pd


def dp(name):
    """실행 위치가 어디든 data 폴더를 찾아 주는 도우미 (08단원 강의 파일과 같은 함수)"""
    here = os.path.dirname(os.path.abspath(__file__))
    for c in (
        os.path.join("data", name),
        os.path.join(here, "data", name),
        os.path.join(here, "..", "data", name),
    ):
        if os.path.exists(c):
            return c
    return os.path.join("data", name)


TOOL_FILE = dp("10_mct_tool_18_261104.csv")  # 공구 가공 기록 40줄 (실습 1~3)
PRESS_FILE = dp("08_press_13_261029_3.csv")  # 프레스 진동 18줄 (실습 4)

tool = pd.read_csv(TOOL_FILE, encoding="utf-8-sig")
press = pd.read_csv(PRESS_FILE, encoding="utf-8-sig")
cyc = tool[
    "사이클타임"
]  # 사이클타임 40개 (한 공구를 40번 잰 값. 단위는 파일에 없습니다)

print("파일 확인:", os.path.exists(TOOL_FILE), os.path.exists(PRESS_FILE))
print("표 크기:", tool.shape, press.shape)

# =====================================================================
# 실습 1 - IQR 경계 만들기
# =====================================================================
# [배울 것] IQR 규칙: Q1(아래 25% 지점)과 Q3(위 75% 지점)를 구하고, IQR = Q3 - Q1 로 '가운데 절반의 폭' 을 잽니다.
#   아래 경계 = Q1 - 1.5 x IQR, 위 경계 = Q3 + 1.5 x IQR. 이 경계 밖에 있는 값이 이상치 후보입니다.
#
# [작은 예시]  (그대로 실행됩니다)
ex = pd.Series([10, 11, 12, 12, 13, 14, 40])
eq1, eq3 = ex.quantile(0.25), ex.quantile(0.75)
eiqr = eq3 - eq1
elow, ehigh = eq1 - 1.5 * eiqr, eq3 + 1.5 * eiqr
print("예시 Q1·Q3·IQR:", eq1, eq3, eiqr)  # 11.5 13.5 2.0
print(
    "예시 경계:", elow, ehigh, "/ 경계 밖:", ex[(ex < elow) | (ex > ehigh)].tolist()
)  # 8.5 16.5 / [40]

print("=" * 60)
print("[실습 1] IQR 경계 만들기")

# [문제]
#   ① cyc 의 Q1 · Q3 · IQR 을 찍으세요
q1 = cyc.quantile(0.25)
q3 = cyc.quantile(0.75)
iqr = q3 - q1
#   ② 아래 경계(low) 와 위 경계(high) 를 1.5 배로 만들어 찍으세요
low = q1 - 1.5 * iqr
high = q3 + 1.5 * iqr
#   ③ 경계 밖 값이 모두 몇 개인지 찍으세요 (아래쪽 · 위쪽 개수도 같이)
print(((cyc < low) | (cyc > high)).sum())
#
# [예상 결과]
#   ① Q1 15589.75 / Q3 15611.0 / IQR 21.25
#   ② low 15557.875 / high 15642.875
#   ③ 11개 (아래쪽 8 / 위쪽 3)
#
# [힌트]
#   [1단 · 방향] ② 앞에서 구한 세 숫자로 식을 그대로 옮깁니다. ③ '아래 밖 또는 위 밖' 을 참/거짓으로 만들어 셉니다
#   [2단 · 거의 정답] ① cyc.quantile(0.25), cyc.quantile(0.75)  ② q1 - 1.5 * iqr, q3 + 1.5 * iqr
#                      ③ far = (cyc < low) | (cyc > high)  ->  far.sum(), (cyc < low).sum(), (cyc > high).sum()

# TODO ①
# q1 = cyc.quantile(____)
# q3 = cyc.quantile(0.75)
# iqr = q3 - q1
# print(q1, q3, iqr)
# TODO ②
# low = q1 - 1.5 * iqr
# high = q3 + ____ * iqr
# print(low, high)
# TODO ③
# far = (cyc < low) | (cyc > high)
# print(far.sum(), (cyc < low).sum(), (cyc > high).sum())

# [결과 해석] 경계 밖이 11개 나왔습니다. "이상한 값이 11개" 라고 바로 말하기 전에 실습 2 로 넘어가 보세요.
#   IQR 은 가운데 절반의 폭이라, 이 표처럼 값이 한곳에 몰려 있으면 경계도 아주 좁게 그어집니다.

# =====================================================================
# 실습 2 - 개수 말고 줄을 보기  (함정)
# =====================================================================
# [배울 것] 경계 밖 개수만 보면 '반 걸음 넘은 값' 과 '아주 먼 값' 이 똑같이 한 칸에 들어갑니다.
#   그래서 경계 밖 값을 실제로 작은 순으로 늘어놓고 눈으로 봅니다(sorted). 배수를 1.5 에서 3.0 으로 넓히면
#   정말 먼 값만 남습니다.
#
# [작은 예시]  (그대로 실행됩니다)
print(
    "\n예시 경계 밖 값 정렬:", sorted(ex[(ex < elow) | (ex > ehigh)].tolist())
)  # [40]
print("예시 배수 3.0 경계:", eq1 - 3.0 * eiqr, eq3 + 3.0 * eiqr)  # 5.5 19.5

print("=" * 60)
print("[실습 2] 개수 말고 줄을 보기")
# q1, q3 = cyc.quantile(0.25), cyc.quantile(
#     0.75
# 실습 1 의 결과를 그대로 다시 만들어 둡니다
# iqr = q3 - q1
# low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
# far = (cyc < low) | (cyc > high)

# [문제]
#   ① 경계 밖 값을 작은 순으로 늘어놓아 찍으세요
print(cyc[((cyc < low) | (cyc > high))].sort_values().tolist())
#   ② 배수를 3.0 으로 바꾼 경계로 경계 밖이 몇 개인지 찍으세요
print(((cyc < q1 - 3.0 * iqr) | (cyc > q3 + 3.0 * iqr)).sum())
#   ③ cyc 의 중앙값을 찍으세요 (①의 값들이 중앙값에서 얼마나 떨어졌는지 눈으로 비교해 보세요)
print(cyc.median())
#
# [예상 결과]
#   ① [2149, 2154, 2223, 15554, 15557, 15557, 15557, 15557, 21156, 21207, 21213]
#   ② 6개   (경계 15526.0 ~ 15674.75)
#   ③ 15605.0
#
# [힌트]
#   [1단 · 방향] ① 참/거짓 열로 값을 골라낸 뒤 정렬합니다. ② 실습 1 의 식에서 1.5 자리만 3.0 으로 바꿉니다
#   [2단 · 거의 정답] ① sorted(cyc[far].tolist())  ② ((cyc < q1 - 3.0 * iqr) | (cyc > q3 + 3.0 * iqr)).sum()
#                      ③ cyc.median()

# TODO ①
# print(sorted(cyc[____].tolist()))
# TODO ②
# print(((cyc < q1 - 3.0 * iqr) | (cyc > q3 + 3.0 * iqr)).____())
# TODO ③
# print(cyc.____())

# [결과 해석] 11개 중 15554 · 15557 은 중앙값 15605 에서 거의 안 떨어졌고, 2149 · 21156 같은 값은 완전히 딴 세상 값입니다.
#   배수를 3.0 으로 넓히면 먼 값 6개만 남습니다. 보고서에는 개수만 쓰지 말고 배수(1.5배)와 값도 같이 적으세요.

# =====================================================================
# 실습 3 - Z-score 로 보기
# =====================================================================
# [배울 것] Z-score(표준점수) = (값 - 평균) / 표준편차. "평균에서 표준편차의 몇 배만큼 떨어졌나" 입니다.
#   보통 절댓값이 2 나 3 을 넘으면 먼 값으로 봅니다. 같은 표라도 IQR 과 Z-score 는 다른 개수를 말할 수 있습니다.
#
# [작은 예시]  (그대로 실행됩니다)
ez = (ex - ex.mean()) / ex.std()
print("\n예시 z:", ez.round(2).tolist())  # 마지막 40 이 약 2.25 로 가장 큼
print("예시 |z| > 2 개수:", (ez.abs() > 2).sum())  # 1

print("=" * 60)
print("[실습 3] Z-score 로 보기")

# [문제]
#   ① cyc 의 평균과 표준편차(std)를 소수 둘째 자리까지 찍으세요
print(cyc.mean(), cyc.std())
#   ② z = (cyc - 평균) / 표준편차 를 만들고 |z| 가 2 를 넘는 개수를 찍으세요
z = (cyc - cyc.mean()) / cyc.std()
#   ③ |z| 가 2 를 넘는 값들을 찍으세요 (실습 2 의 경계 밖 11개와 비교해 보세요)
print(cyc[z.abs() > 2].tolist())
#
# [예상 결과]
#   ① 평균 15012.03 / std 3989.32
#   ② 3
#   ③ [2149, 2154, 2223]
#
# [힌트]
#   [1단 · 방향] ② 열 전체에 한 번에 식을 적용하면 됩니다. abs() 로 부호를 없앱니다
#   [2단 · 거의 정답] ① cyc.mean(), cyc.std()  ② z = (cyc - cyc.mean()) / cyc.std()  ->  (z.abs() > 2).sum()
#                      ③ cyc[z.abs() > 2].tolist()

# TODO ①
# print(round(cyc.mean(), 2), round(cyc.____(), 2))
# TODO ②
# z = (cyc - cyc.mean()) / cyc.std()
# print((z.abs() > ____).sum())
# TODO ③
# print(cyc[z.abs() > 2].tolist())

# [결과 해석] IQR 은 11개, Z-score 는 3개를 말합니다. 21000 대 값 3개가 Z-score 에서 빠진 이유는, 큰 값들이 평균과
#   표준편차 자체를 끌어올려 자기 자신을 덜 이상해 보이게 만들기 때문입니다. 어느 쪽이 맞다기보다 '보는 눈이 다르다' 로 이해하세요.

# =====================================================================
# 실습 4 - 중복 지우기  (함정: 무엇이 같다는 걸까)
# =====================================================================
# [배울 것] duplicated() 는 앞에 이미 나온 줄과 완전히 같은 줄이면 참, drop_duplicates() 는 그런 줄을 지웁니다.
#   subset=[열 이름] 을 주면 '그 열만 같아도 같은 줄' 로 봅니다. 기준을 어떻게 잡느냐에 따라 남는 줄이 달라집니다.
#
# [작은 예시]  (그대로 실행됩니다)
ed = pd.DataFrame({"이름": ["가", "가", "나", "나"], "점수": [1, 1, 2, 3]})
print("\n예시 완전 중복 수:", ed.duplicated().sum())  # 1
print("예시 이름만 보면:", ed.drop_duplicates(subset=["이름"]).shape)  # (2, 2)

print("=" * 60)
print("[실습 4] 중복 지우기")
print(
    "press 표 크기:",
    press.shape,
    "(설비 PRESS-01 ~ 12 가 한 번씩 찍히고, 그 뒤 6줄은 PRESS-01 이 다시 나옵니다)",
)

# [문제]
#   ① press 에서 완전히 같은 줄(앞에 이미 나온 줄)이 몇 줄인지 찍으세요
print(press.duplicated().sum())
#   ② 완전 중복을 지운 표의 크기(shape)를 찍으세요
print(press.drop_duplicates().shape)
#   ③ '설비ID' 만 같으면 같은 줄로 보고 지웠을 때 표의 크기를 찍으세요
print(press.drop_duplicates(subset=["설비ID"]).shape)
#
# [예상 결과]
#   ① 4
#   ② (14, 6)
#   ③ (12, 6)
#
# [힌트]
#   [1단 · 방향] ① 참/거짓을 세면 됩니다. ③ 기준 열을 subset 으로 넘깁니다
#   [2단 · 거의 정답] ① press.duplicated().sum()  ② press.drop_duplicates().shape
#                      ③ press.drop_duplicates(subset=["설비ID"]).shape

# TODO ①
# print(press.____().sum())
# TODO ②
# print(press.drop_duplicates().____)
# TODO ③
# print(press.drop_duplicates(subset=["____"]).shape)

# [결과 해석] 완전히 같은 줄은 4줄이라 지워도 14줄이 남지만, 설비ID 만 보면 12줄만 남습니다.
#   PRESS-01 이 여러 번 나온 줄들은 시각이나 진동 값이 달라서 '같은 측정' 이 아닐 수 있어요. 무엇을 '같다' 로 볼지 먼저 정하세요.

# =====================================================================
# 실습 5 - 지우지 말고 표시하거나 경계로 누르기
# =====================================================================
# [배울 것] 이상치 후보는 바로 지우지 말고 먼저 '표시 열' 을 하나 붙여 두면 안전합니다. 표시가 참인 줄만 골라 볼 수도 있어요.
#   clip(아래, 위) 는 경계 밖 값을 경계 값으로 눌러 줍니다. 줄은 그대로 남고 값만 바뀝니다.
#
# [작은 예시]  (그대로 실행됩니다)
ex5 = pd.DataFrame({"값": [10, 11, 12, 40]})
ex5["이상"] = ex5["값"] > 20
print(
    "\n예시 표시 열 합계:", ex5["이상"].sum(), "/ 표시된 줄:", ex5[ex5["이상"]].shape
)  # 1 / (1, 2)
print("예시 clip:", ex5["값"].clip(8.5, 16.5).tolist())  # [10.0, 11.0, 12.0, 16.5]

print("=" * 60)
print("[실습 5] 지우지 말고 표시하거나 경계로 누르기")
# q1, q3, iqr, low, high, far 는 실습 2 에서 만든 값(IQR 1.5배 경계)을 그대로 씁니다.

# [문제]
#   ① tool 표에 far 를 '이상' 열로 붙이고, 그 열의 참 개수를 찍으세요
far = (cyc < low) | (cyc > high)
tool["이상"] = far
print(tool["이상"].sum())
#   ② 이상이 참인 줄만 골라 그 표의 크기(shape)를 찍으세요
print(tool[tool["이상"]].shape)
#   ③ cyc 를 low ~ high 로 누른(clip) 뒤 최솟값과 최댓값을 찍으세요
c = cyc.clip(low, high)
print(c.min(), c.max())
#
# [예상 결과]  (정답 코드를 직접 돌려 얻은 값)
#   ① 11
#   ② (11, 7)   (열이 6개에서 '이상' 열 하나가 늘어 7개)
#   ③ 15557.875 15642.875
#
# [힌트]
#   [1단 · 방향] ① 새 열 이름에 far 를 대입합니다. ③ clip 에 아래 경계와 위 경계를 순서대로 줍니다
#   [2단 · 거의 정답] ① tool["이상"] = far  ->  tool["이상"].sum()  ② tool[tool["이상"]].shape
#                      ③ c = cyc.clip(low, high)  ->  c.min(), c.max()

# TODO ①
# tool["이상"] = ____
# print(tool["이상"].sum())
# TODO ②
# print(tool[tool["____"]].shape)
# TODO ③
# c = cyc.clip(low, ____)
# print(c.min(), c.max())

# [결과 해석] 표시만 하면 표는 40줄 그대로이고, 나중에 어떤 줄이 후보였는지 다시 볼 수 있습니다.
#   clip 은 11개 값을 경계로 눌러 최솟값·최댓값이 정확히 경계와 같아집니다. 틀린 값이라고 확인된 게 아니라면 지우는 쪽은 신중하게 하세요.
