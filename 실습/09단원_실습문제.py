# =====================================================================
#  09단원 (교재형) - 시각화 첫걸음: 선 · 막대 · 산점도 · 히스토그램
# =====================================================================
# ★ 이 파일은 위에서 아래로 '읽으면서' 푸는 교재입니다. 순서대로 진행하세요.
#   - 장마다 [설명] → [예제](그대로 실행됨) → [문제] 순서예요.
#   - 문제 하나에 내가 쓰는 코드는 1~2줄뿐입니다. 나머지 줄은 미리 써 뒀어요.
#
# ★ 문제 푸는 법
#   1) 문제 아래 코드 줄들(빈 `#` 줄 사이)만 선택 → Ctrl + / 를 누르면 # 가 한 번에 풀립니다.
#      [정답 보기] 줄은 선택하지 마세요(같이 풀리면 오류 나요).
#   2) `____` 자리 한 곳(또는 두 곳)만 채웁니다.  ← "여기만 쓰세요" 표시가 있는 줄
#   3) 실행해서 [나와야 할 것] 과 같으면 다음 문제로!
#   4) 막히면 [힌트] → 그래도 막히면 [정답 보기] (문제 맨 아래)
#
# ★ 그림은 화면에 안 뜨고 png 로 저장됩니다. 이 파일 옆 outputs/09_입문_그림 폴더에서 열어 보세요.
# ★ matplotlib 이 없으면 터미널에서 `pip install matplotlib`.
import os

import matplotlib

matplotlib.use("Agg")  # 창을 띄우지 않고 파일로만 그리는 모드 (pyplot 보다 먼저)
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib import font_manager


def dp(name):
    """실행 위치가 어디든 data 폴더를 찾아 주는 도우미 (01단원부터 쓰던 함수)"""
    here = os.path.dirname(os.path.abspath(__file__))
    for c in (
        os.path.join("data", name),
        os.path.join(here, "data", name),
        os.path.join(here, "..", "data", name),
    ):
        if os.path.exists(c):
            return c
    return os.path.join("data", name)


OUT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "outputs", "09_입문_그림"
)
os.makedirs(OUT, exist_ok=True)  # 그림 저장 폴더 만들기 (이미 있으면 그냥 넘어감)

# 한글 글꼴 설정 (안 하면 한글이 □□ 로 깨져요)
for font_name in ("Malgun Gothic", "AppleGothic", "NanumGothic"):
    if font_name in {f.name for f in font_manager.fontManager.ttflist}:
        plt.rcParams["font.family"] = font_name
        break
plt.rcParams["axes.unicode_minus"] = False

HT = pd.read_csv(dp("18_열처리.csv"), encoding="utf-8-sig")  # 열처리 가마 기록 297줄
AI = pd.read_csv(dp("19_ai4i_샘플.csv"), encoding="utf-8-sig")  # 공작기계 센서 800줄

# 표 생김새
#    HT 열: 라인(주간·야간·특근) · 소입로온도 · 제어출력 · 건조출력 · 세정기 · CP값 · 판정
#    AI 열: UID · 제품타입(L·M·H) · 공기온도_K · 공정온도_K · 회전속도_rpm · 토크_Nm · 공구마모_min · 고장여부


# #####################################################################
# 1장. 그릴 데이터 준비하기 (앞 단원 복습)
# #####################################################################
# [설명]
#   그림을 그리려면 먼저 '무엇을 그릴지' 숫자 목록이 있어야 해요.
#   이번 장에서는 주간 라인의 온도 10개(y)와 순서 번호 1~10(x)을 만듭니다.

# ---------------------------------------------------------------------
# 문제 1-1. 라인이 '주간' 인 줄만 day, '야간' 인 줄만 night 로 골라 줄 수를 찍으세요.
#   [나와야 할 것] 100 99
day = HT[HT["라인"] == "주간"]
night = HT[HT["라인"] == "야간"]
print(len(day), len(night))

# ---------------------------------------------------------------------
# 문제 1-2. day 의 소입로온도 앞 10개를 리스트 y 로 만들어 찍으세요.
#   [나와야 할 것] [861.9, 857.8, 860.4, 859.2, 858.5, 859.8, 859.4, 858.7, 859.9, 860.0]
y = day["소입로온도"].head(10).tolist()
print(y)

# ---------------------------------------------------------------------
# 문제 1-3. 측정 순서 1~10 을 리스트 x 로 만드세요.  (쓰는 줄: 1줄)
#   [힌트] range(1, 11) 은 1부터 10까지 세어 줘요. list( ) 로 감싸면 리스트가 됩니다.
#   [나와야 할 것] [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
x = list(range(1, 11))
print(x)
# x = ____                    # ← 여기만 쓰세요
# print(x)
#
#   [정답 보기] x = list(range(1, 11))


# #####################################################################
# 2장. 선 그래프 - 그림 그리기 4단계
# #####################################################################
# [설명]
#   matplotlib 으로 그림을 그리는 건 늘 같은 4단계예요.
#     ① plt.figure(figsize=(가로, 세로))   새 도화지를 폅니다
#     ② plt.plot(x, y)                    x, y 점을 선으로 잇습니다  (marker="o" 를 붙이면 점에 동그라미)
#     ③ plt.title("제목")                  제목·축 이름을 답니다 (plt.xlabel · plt.ylabel)
#     ④ plt.savefig(경로)                  파일로 저장하고,  plt.close("all") 로 도화지를 치웁니다
#   ★ 저장 → 닫기 순서! 닫고 나서 저장하면 빈 그림이 저장돼요.
#   이 장에서는 ②, ③, ④ 를 한 문제에 하나씩 연습합니다.

# [예제] 그대로 실행됩니다. outputs/09_입문_그림/00_예시_선.png 를 열어 보세요.
plt.figure(figsize=(4, 3))  # ① 도화지
plt.plot([1, 2, 3], [5, 7, 6], marker="o")  # ② 선 그리기
plt.title("예시 제목")  # ③ 제목
plt.savefig(os.path.join(OUT, "00_예시_선.png"))  # ④ 저장
plt.close("all")  # ④ 닫기

# plt.figure(figsize=(4,3)) # 도화지
# plt.plot([1,2,3],[4,5,6], marker = "o") # x,y,점 생성
# plt.title("예시 제목")
# plt.savefig(os.path.join(OUT,"00_예시_선.png"))
# plt.close("all")

# ---------------------------------------------------------------------
# 문제 2-1. (② 연습) x, y 로 동그라미가 찍힌 선을 그리세요.  (쓰는 줄: 1줄)
#   [힌트] 예제의 ② 줄에서 숫자 목록 자리에 x, y
#   [그림 확인] 21_선.png 에 동그라미 10개가 선으로 이어져 있으면 성공

plt.figure(figsize=(6, 3))
plt.plot(x, y, marker="o")  # ← 여기만 쓰세요
plt.savefig(os.path.join(OUT, "21_선.png"))
plt.close("all")

# plt.figure(figsize=(6,3))
# plt.plot(x, y, marker="o")
# plt.savefig(os.path.join(OUT,"21_선.png"))
# plt.close("all")
#
#   [정답 보기] plt.plot(x, y, marker="o")

# ---------------------------------------------------------------------
# 문제 2-2. (③ 연습) 같은 그림에 제목 '주간 소입로온도' 를 다세요.  (쓰는 줄: 1줄)
#   [그림 확인] 22_제목.png 맨 위에 제목이 한글로 잘 보이면 성공
#
plt.figure(figsize=(6, 3))
plt.plot(x, y, marker="o")
plt.title("주간 소입로온도")  # ← 여기만 쓰세요
plt.savefig(os.path.join(OUT, "22_제목.png"))
plt.close("all")

# plt.figure(figsize=(6,3))
# plt.plot(x,y,marker="o")
# plt.title("주간 소입로온도")
# plt.savefig(os.path.join(OUT, "22_제목.png"))
# plt.close("all")
# #
#   [정답 보기] plt.title("주간 소입로온도")

# ---------------------------------------------------------------------
# 문제 2-3. (③ 연습) 가로축 이름 '측정 순서(회)', 세로축 이름 '소입로온도(℃)' 를 다세요.  (쓰는 줄: 2줄)
#   [힌트] 가로축 = plt.xlabel,  세로축 = plt.ylabel
#   [그림 확인] 23_축이름.png 아래쪽과 왼쪽에 축 이름이 보이면 성공
#
plt.figure(figsize=(6, 3))
plt.plot(x, y, marker="o")
plt.title("주간 소입로온도")
plt.xlabel("측정 순서(회)")  # ← 여기 (가로축)
plt.ylabel("소입로온도(℃)")  # ← 여기 (세로축)
plt.savefig(os.path.join(OUT, "23_축이름.png"))
plt.close("all")

# plt.figure(figsize=(6,3))
# plt.plot(x,y,marker="o")
# plt.xlabel("측정순서")
# plt.ylabel("소입로온도")
# plt.title("제목예시")
# plt.savefig(os.path.join(OUT,"23_축이름.png"))
# plt.close("all")
#
#   [정답 보기] plt.xlabel("측정 순서(회)")  /  plt.ylabel("소입로온도(℃)")

# ---------------------------------------------------------------------
# 문제 2-4. (④ 연습) 이번엔 저장을 직접 해 보세요. path 에 저장하는 한 줄을 쓰세요.  (쓰는 줄: 1줄)
#   os.path.exists(path) 는 파일이 진짜 생겼는지 True/False 로 알려 줍니다.
#   [나와야 할 것] True
#
plt.figure(figsize=(6, 3))
plt.plot(x, y, marker="o")
path = os.path.join(OUT, "24_저장.png")
plt.savefig(path)  # ← 여기만 쓰세요
print(os.path.exists(path))
plt.close("all")


#
#   [정답 보기] plt.savefig(path)


# #####################################################################
# 3장. 선 두 개와 범례
# #####################################################################
# [설명]
#   plt.plot 을 두 번 부르면 한 도화지에 선이 두 개 그려져요.
#   선마다 label="이름" 을 달고 plt.legend() 를 부르면, 어느 선이 누구인지 알려 주는 쪽지(범례)가 생깁니다.
#   ★ 함정: label 만 쓰고 plt.legend() 를 빼먹으면 오류도 없이 쪽지만 안 나와요.

# [예제] 00_예시_범례.png 를 열어 보세요. 구석에 '가', '나' 쪽지가 있어요.
plt.figure(figsize=(4, 3))
plt.plot([1, 2, 3], [4, 5, 4], label="가")
plt.plot([1, 2, 3], [2, 1, 2], label="나")
plt.legend()
plt.savefig(os.path.join(OUT, "00_예시_범례.png"))
plt.close("all")

# plt.figure(figsize=(6,3))
# plt.plot([1,2,3], [4,5,6], label = "가")
# plt.plot([1,2,3], [2,1,2], label = "나")
# plt.legend()
# plt.savefig(os.path.join(OUT, "00_예시_범례.png"))
# plt.close("all")
# ---------------------------------------------------------------------
# 문제 3-1. night 의 소입로온도 앞 10개를 리스트 y2 로 만드세요.  (쓰는 줄: 1줄)
#   [힌트] 문제 1-2 와 똑같이, day 자리에 night
#   [나와야 할 것] [857.6, 856.4, 858.4, 860.0, 857.5, 859.0, 859.9, 859.6, 862.2, 859.5]
#
y2 = night["소입로온도"].head(10).tolist()  # ← 여기만 쓰세요
print(y2)
#
#   [정답 보기] y2 = night["소입로온도"].head(10).tolist()

# ---------------------------------------------------------------------
# 문제 3-2. 야간 선(x, y2)을 label="야간" 으로 하나 더 그리세요. (범례는 아직 X)  (쓰는 줄: 1줄)
#   [그림 확인] 32_선두개.png 에 선이 2개 있지만 범례 쪽지는 없어요. ← 이게 함정!
#
plt.figure(figsize=(6, 3))
plt.plot(x, y, marker="o", label="주간")
plt.plot(x, y2, marker="o", label="야간")  # ← 여기만 쓰세요
plt.savefig(os.path.join(OUT, "32_선두개.png"))
plt.close("all")


#
#   [정답 보기] plt.plot(x, y2, marker="o", label="야간")

# ---------------------------------------------------------------------
# 문제 3-3. 이제 범례를 켜세요.  (쓰는 줄: 1줄)
#   [그림 확인] 33_범례.png 구석에 '주간', '야간' 쪽지가 생겼으면 성공. 32번 그림과 비교해 보세요.
#
plt.figure(figsize=(6, 3))
plt.plot(x, y, marker="o", label="주간")
plt.plot(x, y2, marker="o", label="야간")
plt.legend()  # ← 여기만 쓰세요
plt.savefig(os.path.join(OUT, "33_범례.png"))
plt.close("all")
#
#   [정답 보기] plt.legend()


# #####################################################################
# 4장. 막대 그래프와 세로축 자르기의 함정
# #####################################################################
# [설명]
#   plt.bar(이름 목록, 값 목록) 은 항목끼리 크기를 비교하는 막대 그림이에요.
#   groupby 결과(Series)는 .index 가 이름, .values 가 값이라서 그대로 막대에 넣을 수 있어요.
#   plt.ylim(아래, 위) 는 세로축 범위를 정합니다.
#   ★ 함정: 세로축을 0 이 아닌 곳부터 자르면, 아주 작은 차이가 몇 배 차이처럼 보여요.

# [예제] 00_예시_막대_0부터.png 와 00_예시_막대_자름.png 를 비교해 보세요. 같은 숫자인데 달라 보이죠?
plt.figure(figsize=(3, 3))
plt.bar(["A", "B"], [10.0, 10.5])
plt.savefig(os.path.join(OUT, "00_예시_막대_0부터.png"))
plt.ylim(9.9, 10.6)
plt.savefig(os.path.join(OUT, "00_예시_막대_자름.png"))
plt.close("all")

# plt.figure(figsize=(6,3))
# plt.bar(["A","B"], [10.0, 10.5])
# plt.savefig(os.path.join(OUT, ))
# plt.ylim(9.9, 10.5)
# plt.savefig(os.path.join(OUT, ))
# plt.close("all")

# ---------------------------------------------------------------------
# 문제 4-1. 라인별 소입로온도 평균을 소수 둘째 자리로 반올림하고, 큰 것부터 정렬해 tm 으로 만드세요.  (쓰는 줄: 1줄)
#   [힌트] HT.groupby("라인")["소입로온도"] 뒤에 .mean()  .round(2)  .sort_values(ascending=False) 를 차례로 이어 붙이기
#   [나와야 할 것] {'야간': 859.64, '특근': 859.43, '주간': 859.2}
#
tm = (
    HT.groupby("라인")["소입로온도"].mean().round(2).sort_values(ascending=False)
)  # ← 여기만 쓰세요
print(tm.to_dict())
#
#   [정답 보기] tm = HT.groupby("라인")["소입로온도"].mean().round(2).sort_values(ascending=False)

# ---------------------------------------------------------------------
# 문제 4-2. tm 으로 막대를 그리세요.  (쓰는 줄: 1줄)
#   [힌트] plt.bar(이름 목록, 값 목록)  →  이름 = tm.index.tolist(),  값 = tm.values.tolist()
#   [그림 확인] 42_막대.png 에 막대 3개, 높이가 거의 똑같아 보이면 성공 (실제로 차이가 1도도 안 돼요)
#
plt.figure(figsize=(5, 3))
plt.bar(tm.index.tolist(), tm.values.tolist())  # ← 여기만 쓰세요
plt.savefig(os.path.join(OUT, "42_막대.png"))
plt.close("all")

# plt.figure(figsize=(6,3))
# plt.bar(tm.index.tolist(), tm.values.tolist())
# plt.savefig(os.path.join(OUT, ""))
# plt.close("all")
#
#   [정답 보기] plt.bar(tm.index.tolist(), tm.values.tolist())

# ---------------------------------------------------------------------
# 문제 4-3. 같은 막대 그림의 세로축을 859.0 ~ 859.8 로 잘라 보세요.  (쓰는 줄: 1줄)
#   [그림 확인] 43_막대_자름.png 를 42번과 나란히 열어 보세요. 야간이 주간보다 몇 배 커 보이죠?
#              숫자는 그대로인데 그림이 과장하는 거예요. → 막대는 0 부터 그리는 게 정직합니다.
#
plt.figure(figsize=(5, 3))
plt.bar(tm.index.tolist(), tm.values.tolist())
plt.ylim(859.0, 859.8)  # ← 여기만 쓰세요
plt.savefig(os.path.join(OUT, "43_막대_자름.png"))
plt.close("all")

# plt.figure(figsize=(6,3))
# plt.bar(tm.index.tolist(), tm.values.tolist())
# plt.ylim(859.0, 859.8)
# plt.savefig(OUT, "")
# plt.close("all")
#
#   [정답 보기] plt.ylim(859.0, 859.8)


# #####################################################################
# 5장. 산점도 - 두 열의 관계 보기
# #####################################################################
# [설명]
#   plt.scatter(가로 열, 세로 열) 은 줄 하나를 점 하나로 찍어요. 두 값이 같이 움직이는지 볼 때 씁니다.

# [예제] 00_예시_산점도.png
plt.figure(figsize=(3, 3))
plt.scatter([1, 2, 3, 4], [4, 3, 3, 1])
plt.savefig(os.path.join(OUT, "00_예시_산점도.png"))
plt.close("all")

# plt.figure(figsize=(6,3))
# plt.scatter([1,2,3,4], [4,3,3,1])
# plt.savefig(os.path.join(OUT, ""))
# plt.close("all")

# ---------------------------------------------------------------------
# 문제 5-1. AI 의 앞 20줄을 t 로 고르세요.  (쓰는 줄: 1줄)
#   [나와야 할 것] 20
#
t = AI.head(20)  # ← 여기만 쓰세요
#   [정답 보기] t = AI.head(20)

# ---------------------------------------------------------------------
# 문제 5-2. t 의 회전속도_rpm 을 가로, 토크_Nm 을 세로로 산점도를 그리세요.  (쓰는 줄: 1줄)
#   [그림 확인] 52_산점도.png 에 점 20개. 회전속도가 빠른 점일수록 토크가 조금 낮은 편이에요(뚜렷하진 않아요).
#
plt.figure(figsize=(5, 3))
plt.scatter(t["회전속도_rpm"], t["토크_Nm"])  # ← 여기만 쓰세요
plt.xlabel("회전속도_rpm")
plt.ylabel("토크_Nm")
plt.savefig(os.path.join(OUT, "52_산점도.png"))
plt.close("all")

# plt.figure(figsize=(6,3))
# plt.scatter(t["회전속도_rpm"], t["토크_Nm"])
# plt.xlabel("회전속도")
# plt.ylabel("토크")
# plt.savefig(os.path.join(OUT, ""))
# plt.close("all")
#
#   [정답 보기] plt.scatter(t["회전속도_rpm"], t["토크_Nm"])


# #####################################################################
# 6장. 히스토그램 - 값이 어디에 몰려 있나
# #####################################################################
# [설명]
#   plt.hist(열, bins=칸수) 는 값의 범위를 칸으로 나눠, 칸마다 몇 개인지 막대로 세웁니다.
#   plt.hist 는 값 3개를 돌려줘요 → (칸별 개수, 칸 경계, 막대들). 그래서 받을 때 이름 3개를 씁니다.

# [예제] 1~5 칸에 6개, 5~9 칸에 1개
plt.figure(figsize=(3, 3))
_cnt, _edges, _ = plt.hist([1, 2, 2, 3, 3, 3, 9], bins=2)
print("예시: 칸별 개수", [int(c) for c in _cnt])
plt.savefig(os.path.join(OUT, "00_예시_히스토그램.png"))
plt.close("all")

plt.figure(figsize=(6, 3))


# ---------------------------------------------------------------------
# 문제 6-1. HT 의 CP값으로 5칸짜리 히스토그램을 그리세요.  (쓰는 줄: 1줄)
#   [힌트] 예제 줄에서 숫자 목록 자리에 HT["CP값"],  bins=5
#   [나와야 할 것] [3, 293, 0, 0, 1]
#   [그림 확인] 61_CP값.png 에서 막대 하나만 우뚝(293개). 거의 다 한 구간에 몰려 있고 양 끝에 튀는 값이 몇 개 있어요.
#
plt.figure(figsize=(5, 3))
counts, edges, _ = plt.hist(HT["CP값"], bins=5, edgecolor="white")  # ← 여기만 쓰세요
print([int(c) for c in counts])
plt.savefig(os.path.join(OUT, "61_CP값.png"))
plt.close("all")

# plt.figure(figsize=(6,3))
# counts, edges, _ = plt.hist(HT["CP값"], bins=5, edgecolor = "white")
# plt.savefig(os.path.join(OUT, "61_CP값.png"))
# plt.close("all")

#   [정답 보기] counts, edges, _ = plt.hist(HT["CP값"], bins=5)


# #####################################################################
# 7장. 종합 - 개수 세어 막대로 그리기
# #####################################################################
# [설명]
#   value_counts() 는 값별로 몇 개인지 세어 많은 것부터 줄 세워요.
#   결과는 4장의 tm 과 같은 모양(이름=index, 값=values)이라 그대로 막대에 넣을 수 있어요.

# [예제]
print("예시:", pd.Series(["가", "나", "나", "다", "다", "다"]).value_counts().to_dict())

# ---------------------------------------------------------------------
# 문제 7-1. AI 의 제품타입별 줄 수를 세어 vc 로 만드세요.  (쓰는 줄: 1줄)
#   [나와야 할 것] {'L': 410, 'M': 229, 'H': 161}
#
vc = AI["제품타입"].value_counts()  # ← 여기만 쓰세요
print(vc.to_dict())
#
#   [정답 보기] vc = AI["제품타입"].value_counts()

# ---------------------------------------------------------------------
# 문제 7-2. vc 로 막대를 그리고, 제목 '제품타입별 개수' 를 다세요.  (쓰는 줄: 2줄)
#   [힌트] 4-2 의 막대 한 줄 + 2-2 의 제목 한 줄
#   [그림 확인] 72_제품타입.png 에 막대가 L > M > H 순서로 낮아지고, L 이 400 조금 넘으면 성공
#
plt.figure(figsize=(4, 3))
plt.bar(vc.index.tolist(), vc.values.tolist())  # ← 여기 (막대)
plt.title("제품타입별 개수")  # ← 여기 (제목)
plt.ylabel("개수(줄)")
plt.savefig(os.path.join(OUT, "72_제품타입.png"))
plt.close("all")

# plt.figure(figsize=(6,3))
# plt.bar(vc.index.tolist(), vc.values.tolist())
# plt.title("제품타입별 개수")
# plt.ylabel("개수")
# plt.savefig(os.path.join())
# plt.close("all")
#
#   [정답 보기] plt.bar(vc.index.tolist(), vc.values.tolist())  /  plt.title("제품타입별 개수")
