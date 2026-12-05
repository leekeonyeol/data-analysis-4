# =====================================================================
#  09단원 실습 문제 (입문용) - 시각화 첫걸음: 선 · 막대 · 산점도 · 히스토그램을 그리고 숫자로 확인하기
# =====================================================================
# ★ 이 파일은 입문용: 풀이는 # TODO 자리에 직접 쓰세요. 정답 코드는 들어 있지 않습니다.
# 각 실습 앞 [배울 것]의 '작은 예시'는 그대로 실행됩니다(다른 숫자). 풀이가 아니니 읽고 나서 푸세요.
# [예상 결과]와 맞으면 성공입니다. 힌트는 2단(방향 -> 거의 정답)이에요.
# `# ____` 는 빈칸입니다. 주석(#)을 풀고 ____ 자리를 채우세요.
#
# ★ 화면 없이 그립니다: 맨 위 matplotlib.use("Agg") 는 창을 띄우지 않고 메모리에만 그리는 모드입니다.
#    그래서 눈 대신 "그림이 가진 값"(제목 글자, 선 개수, 막대 높이, 파일이 생겼나)을 코드로 읽어 확인합니다.
#    plt.show() 는 쓰지 마세요.
# ★ matplotlib 이 없으면 `pip install matplotlib` 을 먼저 하세요.
# ★ 그림 파일은 이 파일 옆 outputs/09_입문_그림 폴더에 저장됩니다(연습 부산물이니 git 에 올리지 마세요).
# 범위: plot · bar · scatter · hist / title · xlabel · ylabel · legend · ylim / figure · savefig · close
#       + 앞 단원 pandas (조건 필터 · groupby · value_counts · head)
import os

import matplotlib

matplotlib.use("Agg")  # 반드시 pyplot 을 불러오기 전에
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
os.makedirs(OUT, exist_ok=True)  # exist_ok=True: 여러 번 실행해도 안전

for font_name in ("Malgun Gothic", "AppleGothic", "NanumGothic"):
    if font_name in {f.name for f in font_manager.fontManager.ttflist}:
        plt.rcParams["font.family"] = font_name
        break
plt.rcParams["axes.unicode_minus"] = False

HT = pd.read_csv(dp("18_열처리.csv"), encoding="utf-8-sig")  # 열처리 가마 기록 297줄
AI = pd.read_csv(dp("19_ai4i_샘플.csv"), encoding="utf-8-sig")  # 공작기계 센서 800줄

# ★ 표 생김새
#    HT: 라인(주간 100 · 야간 99 · 특근 98) · 소입로온도 · 제어출력 · 건조출력 · 세정기 · CP값 · 판정
#    AI: UID · 제품타입(L·M·H) · 공기온도_K · 공정온도_K · 회전속도_rpm · 토크_Nm · 공구마모_min · 고장여부
#    ★ 단위는 파일에 안 적혀 있어요. 축 이름의 (℃) 는 열 이름을 따른 표기일 뿐입니다.
#
# ★ 함정 2개: 1) legend 를 안 부르면 label 이 있어도 범례가 안 뜬다(실습 2)
#             2) 막대의 세로축을 자르면 작은 차이가 크게 보인다(실습 3)

# =====================================================================
# 실습 1 - 선 그래프: 점을 잇고, 그린 것을 숫자로 읽기
# =====================================================================
# [배울 것]
#   선 그래프는 가로 번호(x)와 세로 값(y)을 짝지어 점을 잇는 그림입니다.
#   Agg 로 그리면 화면이 없으니, 그림 틀(ax)에게 "제목이 뭐니? 선이 몇 개니?" 하고 물어 확인합니다.
#
#   [작은 예시 - 다른 숫자]
plt.plot([1, 2, 3], [5, 7, 6])
plt.title("예시 제목")
_ax = plt.gca()  # 지금 그리는 틀
print(
    "예시:",
    _ax.get_title(),
    "/ 선 개수",
    len(_ax.get_lines()),
    "/ y값",
    _ax.get_lines()[0].get_ydata().tolist(),
)
plt.close("all")  # 다음 그림과 안 섞이게 치웁니다
#
# [문제]
#   ① HT 에서 라인이 '주간' 인 줄만 day, '야간' 인 줄만 night 로 고르고 각각 줄 수를 찍으세요.

#   ② day 의 소입로온도 앞 10개를 리스트 y 로, 측정 순서 1~10 을 리스트 x 로 만들고 y 를 찍으세요.
#   ③ plt.figure(figsize=(6, 3)) 후 x, y 로 마커(o) 선을 그리고 제목 '주간 소입로온도',
#      가로 '측정 순서(회)', 세로 '소입로온도(℃)'. ax = plt.gca() 로 제목·가로·세로 이름·선 개수·첫 선의
#      점 개수를 찍고 plt.close("all").
#
# [예상 결과]  (정답을 실제로 돌려 얻은 값)
#   ① 100 99
#   ② [861.9, 857.8, 860.4, 859.2, 858.5, 859.8, 859.4, 858.7, 859.9, 860.0]
#   ③ 주간 소입로온도 / 측정 순서(회) / 소입로온도(℃) / 선 1개 / 점 10개
#
# 힌트 (1단: 방향)
#   ① 조건 필터: 표[표["열"] == "값"]  ② 열 -> head -> 리스트 변환, x 는 1부터 10까지 세는 도구
#   ③ 틀 먼저 -> 그리기 -> 제목·축 이름. 읽는 도구는 위 작은 예시에 있어요
# 힌트 (2단: 거의 정답)
#   ① day = HT[HT["라인"] == "주간"]  ·  print(len(day), len(night))
#   ② y = day["소입로온도"].head(10).tolist()  ·  x = list(range(1, 11))
#   ③ plt.plot(x, y, marker="o") · plt.title(...) · plt.xlabel(...) · plt.ylabel(...)
#      ax.get_xlabel() · ax.get_ylabel() · len(ax.get_lines()[0].get_ydata())
#
# TODO ①
# day = HT[HT["라인"] == ____]
# night = ____
# print(len(day), len(night))

# TODO ②
# y = day["소입로온도"]____
# x = ____
# print(y)

# TODO ③
# plt.figure(figsize=(6, 3))
# plt.plot(____)
# (제목 · 가로축 이름 · 세로축 이름)
# ax = plt.gca()
# print(____)
# plt.close("all")
#
# [결과 해석]
#   - 그림은 눈 대신 get_title · get_lines 같은 읽기 도구로 확인할 수 있어요.
#   - 점 개수가 y 길이(10)와 같으면 데이터가 빠짐없이 들어간 겁니다.
#   - 그린 뒤에는 plt.close("all") 로 치워야 다음 그림에 선이 섞이지 않아요.

# =====================================================================
# 실습 2 - 선 두 개 겹치기와 범례 (함정 1)
# =====================================================================
# [배울 것]
#   plt.plot 을 두 번 부르면 같은 틀에 선이 두 개 겹칩니다. 선마다 label="이름" 을 달고
#   plt.legend() 를 불러야 범례(어느 선이 누구인지 쪽지)가 나옵니다.
#   ★ label 만 쓰고 legend() 를 안 부르면 오류도 없이 범례만 빠집니다.
#
#   [작은 예시 - 다른 숫자]
plt.plot([1, 2, 3], [4, 5, 4], label="가")
plt.plot([1, 2, 3], [2, 1, 2], label="나")
_ax = plt.gca()
print(
    "예시: 선", len(_ax.get_lines()), "개 / legend 전 None?", _ax.get_legend() is None
)
plt.legend()
print(
    "예시: legend 후 None?",
    _ax.get_legend() is None,
    [t.get_text() for t in _ax.get_legend().get_texts()],
)
plt.close("all")
#
# [문제]  (실습 1 의 x, y, night 를 그대로 씁니다. 실습 1 을 안 풀었으면 거기부터요.)
#   ① night 의 소입로온도 앞 10개를 리스트 y2 로 만들어 찍으세요.
#   ② 새 틀에 x, y 를 label="주간" 으로, x, y2 를 label="야간" 으로 그리세요.
#      그리고 (아직 legend 호출 전) 선 개수와 get_legend() 가 None 인지 찍으세요.
#   ③ plt.legend() 를 부른 뒤 get_legend() 가 None 인지, 범례 글자 목록을 찍고 plt.close("all").
#
# [예상 결과]
#   ① [857.6, 856.4, 858.4, 860.0, 857.5, 859.0, 859.9, 859.6, 862.2, 859.5]
#   ② 선 2개 / None 여부 True
#   ③ None 여부 False / ['주간', '야간']
#
# 힌트 (1단: 방향)
#   ① 실습 1 ② 와 같은 방법을 night 에 합니다
#   ② 선마다 이름표(label), 범례는 아직 부르지 않습니다  ③ 범례를 부르는 함수 하나
# 힌트 (2단: 거의 정답)
#   ① y2 = night["소입로온도"].head(10).tolist()
#   ② plt.plot(x, y, label="주간") · ax = plt.gca() · print(len(ax.get_lines()), ax.get_legend() is None)
#   ③ plt.legend() · [t.get_text() for t in ax.get_legend().get_texts()]
#
# TODO ①
# y2 = ____

# TODO ②
# plt.figure(figsize=(6, 3))
# plt.plot(x, y, label="주간")
# plt.plot(____)
# ax = plt.gca()
# print(len(ax.get_lines()), ax.get_legend() is None)

# TODO ③
# ____
# print(ax.get_legend() is None, [t.get_text() for t in ax.get_legend().get_texts()])
# plt.close("all")
#
# [결과 해석]
#   - label 은 이름표만 붙이는 것이고, legend() 를 불러야 화면에 쪽지가 뜹니다.
#   - 오류가 안 나서 놓치기 쉬우니, 선이 둘 이상이면 legend 를 습관으로 부르세요.

# =====================================================================
# 실습 3 - 막대 그래프와 세로축 자르기 (함정 2)
# =====================================================================
# [배울 것]
#   막대 그래프 plt.bar(이름 목록, 값 목록) 는 항목끼리 크기를 견줍니다. 막대 하나하나는 ax.patches 에 들어 있어요.
#   plt.ylim(아래, 위) 로 세로축을 자르면 막대가 달라 보입니다. 값은 그대로인데도요.
#
#   [작은 예시 - 다른 숫자]
plt.bar(["A", "B"], [10.0, 10.5])
_ax = plt.gca()
print(
    "예시: 막대",
    len(_ax.patches),
    "개 / 높이",
    [float(p.get_height()) for p in _ax.patches],
)
plt.ylim(10.0, 10.6)
print(
    "예시: 자른 뒤 높이",
    [float(p.get_height()) for p in _ax.patches],
    "/ 세로 범위",
    tuple(float(v) for v in _ax.get_ylim()),
)
plt.close("all")
#
# [문제]
#   ① HT 를 라인별로 묶어 소입로온도 평균을 구하고 소수 둘째 자리로 반올림, 큰 것부터 정렬해 tm 으로 찍으세요.
#   ② plt.figure(figsize=(5, 3)) 후 tm 의 이름 목록과 값 목록으로 막대를 그리고,
#      막대 개수와 막대 높이 목록(소수 둘째 자리)을 찍으세요. 그림은 닫지 마세요(③에서 이어 씁니다).
#   ③ ★ 같은 그림의 세로축을 859.0 ~ 859.8 로 자르고, get_ylim() 과 자른 뒤 막대 높이 목록을 찍으세요.
#      (그다음 plt.close("all"))
#
# [예상 결과]
#   ① 야간 859.64 / 특근 859.43 / 주간 859.2
#   ② 막대 3개 / 높이 [859.64, 859.43, 859.2]
#   ③ 세로 범위 (859.0, 859.8) / 높이 [859.64, 859.43, 859.2] (그대로)
#
# 힌트 (1단: 방향)
#   ① 그룹 평균(06단원) -> 반올림 -> 정렬(05단원)  ② 막대에는 '이름 목록' 과 '값 목록'
#   ③ 축 범위를 정하는 명령은 plt 에 있고, 값은 안 바뀝니다
# 힌트 (2단: 거의 정답)
#   ① tm = HT.groupby("라인")["소입로온도"].mean().round(2).sort_values(ascending=False)
#   ② plt.bar(tm.index.tolist(), tm.values.tolist()) · [round(p.get_height(), 2) for p in ax.patches]
#   ③ plt.ylim(859.0, 859.8) · ax.get_ylim()
#
# TODO ①
# tm = HT.groupby("라인")["소입로온도"]____
# print(tm)

# TODO ②
# plt.figure(figsize=(5, 3))
# plt.bar(____, ____)
# ax = plt.gca()
# print(len(ax.patches), [round(float(p.get_height()), 2) for p in ax.patches])

# TODO ③
# plt.ylim(____)
# print(tuple(float(v) for v in ax.get_ylim()), [round(float(p.get_height()), 2) for p in ax.patches])
# plt.close("all")
#
# [결과 해석]
#   - 세 라인의 평균 차이는 1 도도 안 되는 아주 작은 차이입니다.
#   - 축을 859 부터 자르면 같은 값이 몇 배 차이처럼 보입니다. 막대는 0 부터 그리는 게 정직해요.
#   - 높이는 그대로니, 그림 속 숫자(높이)로 다시 확인하는 습관이 안전합니다.

# =====================================================================
# 실습 4 - 산점도 · 히스토그램, 그리고 파일로 저장
# =====================================================================
# [배울 것]
#   산점도 plt.scatter(x, y) 는 두 열의 관계를 점으로 찍습니다. 히스토그램 plt.hist(열, bins=칸수) 는
#   값을 칸으로 나눠 칸마다 몇 개인지 막대로 세우고, (칸별 개수, 칸 경계, 막대들)을 돌려줍니다.
#   그림은 plt.savefig(경로) 로 파일에 저장하고, os.path.exists(경로) 로 생겼는지 확인합니다.
#
#   [작은 예시 - 다른 숫자]
_cnt, _edges, _ = plt.hist([1, 2, 2, 3, 3, 3, 9], bins=2)
print("예시: 칸별 개수", [int(c) for c in _cnt], "/ 합", int(sum(_cnt)))
_p = os.path.join(OUT, "예시.png")
plt.savefig(_p)
print("예시: 저장됨?", os.path.exists(_p))
plt.close("all")
#
# [문제]
#   ① AI 의 앞 20줄에서 회전속도_rpm 을 가로, 토크_Nm 을 세로로 산점도를 그리고,
#      점 개수를 ax.collections[0].get_offsets() 의 길이로 찍으세요. (그다음 plt.close("all"))
#   ② HT 의 CP값을 bins=5 히스토그램으로 그리고 칸별 개수와 그 합을 찍으세요. (그림은 닫지 않습니다)
#   ③ ② 의 그림을 OUT 폴더의 "04_CP값.png" 로 저장하고, 파일이 생겼는지 os.path.exists 로 찍은 뒤 plt.close("all").
#
# [예상 결과]
#   ① 점 20개
#   ② 칸별 개수 [3, 293, 0, 0, 1] / 합 297
#   ③ True
#
# 힌트 (1단: 방향)
#   ① 앞 20줄만 고른 표의 두 열을 그대로 scatter 에 줍니다  ② 돌려받는 값 세 개 중 맨 앞이 칸별 개수입니다
#   ③ 저장 -> 존재 확인 -> 닫기 순서. 닫은 뒤에 저장하면 백지가 저장돼요
# 힌트 (2단: 거의 정답)
#   ① t = AI.head(20) · plt.scatter(t["회전속도_rpm"], t["토크_Nm"]) · len(plt.gca().collections[0].get_offsets())
#   ② counts, edges, _ = plt.hist(HT["CP값"], bins=5) · [int(c) for c in counts] · int(sum(counts))
#   ③ path = os.path.join(OUT, "04_CP값.png") · plt.savefig(path) · os.path.exists(path)
#
# TODO ①
# t = AI.head(20)
# plt.scatter(____, ____)
# print(len(plt.gca().collections[0].get_offsets()))
# plt.close("all")

# TODO ②
# counts, edges, _ = plt.hist(____, bins=5)
# print([int(c) for c in counts], int(sum(counts)))

# TODO ③
# path = os.path.join(OUT, "04_CP값.png")
# plt.savefig(____)
# print(os.path.exists(path))
# plt.close("all")
#
# [결과 해석]
#   - CP값은 거의 다 한 칸(293개)에 몰려 있고, 양 끝에 동떨어진 값이 몇 개 있습니다.
#   - 산점도의 점 개수가 줄 수와 같으면 빠진 데이터가 없는 겁니다.
#   - 파일은 닫기 전에 저장해야 하고, os.path.exists 로 진짜 생겼는지 꼭 확인하세요.

# =====================================================================
# 실습 5 - 개수 세어 막대로 그리고, 이름 붙여 저장하기
# =====================================================================
# [배울 것]
#   value_counts() 는 값별 개수를 세어 큰 것부터 줄 세워 줍니다. 이 결과의 이름(.index)과 값(.values)이
#   그대로 막대 그래프의 '이름 목록' 과 '값 목록' 이 됩니다.
#   세로축 이름은 plt.ylabel("글자"), 읽기는 ax.get_ylabel() 입니다.
#
#   [작은 예시 - 다른 숫자]
_vc = pd.Series(["가", "나", "나", "다", "다", "다"]).value_counts()
print("예시: 개수", _vc.to_dict())
plt.bar(_vc.index.tolist(), _vc.values.tolist())
plt.ylabel("예시 개수")
print("예시: 막대", len(plt.gca().patches), "개 / 세로 이름", plt.gca().get_ylabel())
plt.close("all")
#
# [문제]
#   ① AI 의 제품타입별 줄 수를 value_counts() 로 세어 vc 로 찍으세요.
#   ② plt.figure(figsize=(4, 3)) 후 vc 의 이름 목록과 값 목록으로 막대를 그리고, 막대 개수와 높이 목록을 찍으세요.
#   ③ 제목 '제품타입별 개수', 세로축 이름 '개수(줄)' 를 달고, 제목과 세로축 이름을 찍으세요.
#      OUT 의 "05_제품타입.png" 로 저장 -> 존재 확인 -> plt.close("all").
#
# [예상 결과]
#   ① L 410 / M 229 / H 161
#   ② 막대 3개 / 높이 [410, 229, 161]
#   ③ 제품타입별 개수 / 개수(줄) / 파일 True
#
# 힌트 (1단: 방향)
#   ① 열 하나에 개수 세는 도구  ② 이름은 index, 값은 values 를 리스트로  ③ 제목·세로축 이름 -> 저장 -> 확인 -> 닫기
# 힌트 (2단: 거의 정답)
#   ① vc = AI["제품타입"].value_counts()
#   ② plt.bar(vc.index.tolist(), vc.values.tolist()) · ax = plt.gca() · [int(p.get_height()) for p in ax.patches]
#   ③ plt.title(...) · plt.ylabel(...) · ax.get_title() · ax.get_ylabel() · plt.savefig(path) · os.path.exists(path)
#
# TODO ①
# vc = AI["제품타입"]____
# print(vc.to_dict())

# TODO ②
# plt.figure(figsize=(4, 3))
# plt.bar(____, ____)
# ax = plt.gca()
# print(len(ax.patches), [int(p.get_height()) for p in ax.patches])

# TODO ③
# plt.title(____)
# plt.ylabel(____)
# path = os.path.join(OUT, "05_제품타입.png")
# plt.savefig(____)
# print(ax.get_title(), ax.get_ylabel(), os.path.exists(path))
# plt.close("all")
#
# [결과 해석]
#   - L 타입이 410줄로 가장 많고, H 는 161줄로 가장 적어요. 막대 높이가 value_counts 숫자와 같으면 정확히 그려진 겁니다.
#   - 제목과 축 이름을 달아야 그림만 봐도 무엇을 센 건지 알 수 있어요.
