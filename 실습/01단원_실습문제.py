# =====================================================================
#  01단원 입문 실습문제 — 파일을 열고, 세고, 평균 내기  (실습 5개)
# =====================================================================
#  한 줄 요약: csv 로 파일을 열어 for · if · 딕셔너리 · 함수로 세고 평균을 냅니다.
#
#  ★ 이 파일은 입문용: 풀이는 # TODO 자리에 직접 쓰세요.
#     (# 로 막아 둔 뼈대의 # 를 지우고 ____ 를 채우면 됩니다)
#  ★ [예상 결과] 의 숫자는 정답 코드를 실제로 돌려서 얻은 값입니다.
#  ★ 힌트는 2단입니다 (방향 -> 거의 정답). 막힐 때 한 단씩만 보세요.
#  ★ NumPy 와 Pandas 는 쓰지 않습니다. csv · for · if · 리스트 · 딕셔너리 · 함수만 씁니다.

import csv
import os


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


# 모든 실습이 같은 파일(18_열처리.csv)을 씁니다. 읽는 코드는 미리 적어 뒀습니다.
# header 에는 열 이름, rows 에는 데이터 297줄이 들어 있습니다.
#   열 번호: 0 라인 / 1 소입로온도 / 2 제어출력 / 3 건조출력 / 4 세정기 / 5 CP값 / 6 판정
with open(dp("18_열처리.csv"), encoding="utf-8-sig") as f:
    r = csv.reader(f)
    header = next(r)
    rows = list(r)


# =====================================================================
# 실습 1 — 몇 줄, 몇 칸, 어떤 종류가 몇 개?
# =====================================================================
# [배울 것]
#   파일을 열면 제일 먼저 "몇 줄이고 무엇이 몇 개인가" 를 셉니다.
#   len() 은 길이를 알려 주고, 딕셔너리에 d[k] = d.get(k, 0) + 1 을 쓰면 종류별로 셀 수 있습니다.
#   ★ csv 로 읽은 값은 숫자처럼 보여도 전부 글자입니다 (실습 2 에서 만납니다).
#
# [작은 예시] 이 코드는 그대로 실행됩니다 (다른 데이터입니다).
# fruits = ["사과", "배", "사과", "귤", "사과", "배"]
# print("예시 개수:", len(fruits))
# count = {}
# for x in fruits:
#     count[x] = count.get(x, 0) + 1
# print("예시 종류별:", count)

# [문제]
#   ① rows 가 몇 줄이고 header 가 몇 칸인지 찍으세요.
# print(len(rows))
# print(len(header))
#   ② 라인(0번 열)이 종류별로 몇 줄인지 딕셔너리로 세어 찍으세요.

# result = {}

# for row in rows:
#     result[row[0]] = result.get(row[0], 0) + 1
# print(result)

#   ③ ★함정 — 같은 파일을 encoding="utf-8" 로 열어 첫 줄의 첫 칸 이름을 repr 로 찍고,
#      그 이름이 "라인" 과 같은지(==) 도 찍으세요. 미리 열어 둔 header[0] 는 어떤가요?
# with open(dp("18_열처리.csv"), encoding="utf-8") as f:
#     r = csv.reader(f)
#     header = next(r)
#     rows = list(r)
# print(repr(header[0]) == "라인")
#
# [예상 결과]
#   ① 297 7
#   ② {'주간': 100, '야간': 99, '특근': 98}
#   ③ '﻿라인' 3 False True    (순서: repr · 글자 수 · utf-8 로 연 이름 == "라인" · header[0] == "라인")
#
# 힌트 (2단)
#   [1단 · 방향]
#     ① 길이를 재는 함수 하나면 됩니다.
#     ② 예시의 for 문 모양에서 x 대신 row[0] 을 씁니다.
#     ③ 파일 여는 줄에서 encoding 만 바꿉니다. 눈에 안 보이는 글자가 하나 숨어 있습니다.
#   [2단 · 거의 정답]
#     ① print(len(rows), len(header))
#     ② for row in rows:  kinds[row[0]] = kinds.get(row[0], 0) + 1
#     ③ with open(dp("18_열처리.csv"), encoding="utf-8") as f: first = next(csv.reader(f))[0]
#
# TODO ①
# print(len(____), len(____))
# TODO ②
# kinds = {}
# for row in rows:
#     kinds[____] = kinds.get(____, 0) + 1
# print(kinds)
# TODO ③
# with open(dp("18_열처리.csv"), encoding="____") as f:
#     first = next(csv.reader(f))[0]
# print(repr(first), len(first), first == "라인", header[0] == "라인")
# [결과 해석]
#   엑셀이 저장한 CSV 는 맨 앞에 BOM 이라는 보이지 않는 표식이 붙어 있습니다.
#   utf-8 로 열면 그 표식이 글자로 남아 첫 칸만 '﻿라인' 이 되고, utf-8-sig 로 열면 알아서 떼 줍니다.
#   한글 CSV 의 첫 열만 이상하면 이 표식을 의심하세요.
# =====================================================================
# 실습 2 — 글자를 숫자로 바꿔 평균·최대·최소·중앙값
# =====================================================================
# [배울 것]
#   csv 의 값은 글자라서 float() 로 숫자로 바꿔야 계산됩니다. 리스트 안에서 한 번에 바꿀 수 있어요.
#   평균은 sum / len, 최대·최소는 max · min, 중앙값은 줄 세운(sorted) 뒤 가운데 번호입니다.
#
# [작은 예시] 이 코드는 그대로 실행됩니다.
# raw = ["3", "9", "6", "1", "5"]
# nums = [float(v) for v in raw]
# print("예시 숫자:", nums)
# print("예시 평균:", sum(nums) / len(nums), "최대:", max(nums), "최소:", min(nums))
# print(
#     "예시 중앙값:", sorted(nums)[len(nums) // 2]
# 개수가 홀수(5개)일 때 가운데 한 칸

# [문제] 제어출력(2번 열)의 ★앞 9줄만 씁니다 (눈으로 검산하기 쉽게 줄였습니다).
#   ① rows 의 앞 9줄에서 제어출력을 숫자 리스트 ctrl 로 만들어 찍으세요.
# ctrl = [float(row[2]) for row in rows][:9]
#   ② ctrl 의 평균(소수 둘째 자리)·최대·최소를 찍으세요.
# print(round(sum(ctrl) / len(ctrl), 2), max(ctrl), min(ctrl))
#   ③ ctrl 의 중앙값을 찍으세요 (9개라 홀수입니다).
# print(sorted(ctrl)[len(ctrl) // 2])
# [예상 결과]
#   ① [42.9, 68.5, 70.8, 84.2, 96.5, 92.1, 78.3, 89.8, 84.1]
#   ② 78.58 96.5 42.9
#   ③ 84.1
#
# 힌트 (2단)
#   [1단 · 방향]
#     ① 앞 9줄은 rows[:9] 로 자릅니다. 예시처럼 float 로 바꾸는 리스트 만들기입니다.
#     ② 소수 자르기는 round(값, 2) 입니다.
#     ③ 줄 세운 리스트의 가운데 번호는 길이 // 2 입니다.
#   [2단 · 거의 정답]
#     ① ctrl = [float(row[2]) for row in rows[:9]]
#     ② round(sum(ctrl) / len(ctrl), 2) · max(ctrl) · min(ctrl)
#     ③ s = sorted(ctrl) · s[len(s) // 2]
#
# TODO ①
# ctrl = [float(row[____]) for row in rows[:____]]
# print(ctrl)

# TODO ②
# print(round(sum(ctrl) / len(____), 2), max(____), min(____))

# TODO ③
# s = sorted(ctrl)
# print(s[len(s) // ____])

# [결과 해석]
#   평균(78.58)과 중앙값(84.1)이 조금 다릅니다. 가장 작은 값 42.9 가 평균을 끌어내렸기 때문이에요.
#   값이 한쪽으로 튀어 있을 땐 평균과 중앙값을 같이 보면 좋습니다.


# =====================================================================
# 실습 3 — 조건으로 고르고, 함수로 묶어 그룹별 평균
# =====================================================================
# [배울 것]
#   if 로 조건에 맞는 줄만 셀 수 있고, 같은 계산을 반복할 땐 def 로 함수를 만들면 편합니다.
#   함수는 값을 return 으로 돌려줍니다.
#
# [작은 예시] 이 코드는 그대로 실행됩니다.
# def average(values):
#     return sum(values) / len(values)


# scores = [("A", 80), ("B", 70), ("A", 90)]
# print("예시 A 학생 수:", len([s for s in scores if s[0] == "A"]))
# print("예시 A 평균:", average([s[1] for s in scores if s[0] == "A"]))

# [문제]
#   ① 판정(6번 열)이 "이상" 인 줄이 몇 줄인지 찍으세요.
# bad = 0
# for row in rows:
#     if row[6] == "이상":
#         bad += 1
# print(bad)


#   ② 숫자 리스트를 받아 평균을 돌려주는 함수 avg 를 만드세요.
# def avg(data):
#     a = sum(data) / len(data)
#     return a


#   ③ 라인 이름(주간·야간·특근)을 for 로 돌면서, 그 라인의 세정기(4번 열) 평균을
#      avg 로 구해 소수 둘째 자리로 찍으세요.
# for row in ("주간", "야간", "특근"):
#     num = [float(i[4]) for i in rows if i[0] == row]
#     print(avg(num))

# [예상 결과]
#   ① 12
#   ② (출력 없음. ③ 에서 사용됩니다)
#   ③ 주간 67.03
#      야간 66.28
#      특근 67.63
#
# 힌트 (2단)
#   [1단 · 방향]
#     ① 조건에 맞는 줄만 모아 길이를 재면 됩니다. 예시의 학생 수 세기와 같은 모양입니다.
#     ② 예시의 average 함수와 거의 같습니다.
#     ③ 조건을 row[0] == 라인이름 으로 걸러 float 리스트를 만든 뒤 avg 에 넘깁니다.
#   [2단 · 거의 정답]
#     ① len([row for row in rows if row[6] == "이상"])
#     ② def avg(values): return sum(values) / len(values)
#     ③ for line in ("주간", "야간", "특근"):
#            v = [float(row[4]) for row in rows if row[0] == line]
#            print(line, round(avg(v), 2))
#
# TODO ①
# print(len([row for row in rows if row[6] == "____"]))

# TODO ②
# def avg(values):
#     return ____ / ____

# TODO ③
# for line in ("주간", "야간", "특근"):
#     v = [float(row[____]) for row in rows if row[0] == line]
#     print(line, round(avg(v), 2))

# [결과 해석]
#   297줄 중 이상은 12줄(약 4%)로 드뭅니다. 세정기 평균은 세 라인이 66~68 로 비슷합니다.
#   함수로 묶어 두면 라인이 늘어도 for 문 한 줄만 바꾸면 됩니다.


# =====================================================================
# 실습 4 — 열 이름으로 번호 찾기, 종류별 세기, 가장 큰 줄 찾기
# =====================================================================
# [배울 것]
#   열 번호를 외우기 어려우면 header.index("열이름") 으로 번호를 물어볼 수 있습니다.
#   리스트에서 max() 는 가장 큰 값을, .index(값) 은 그 값이 몇 번째 칸인지 알려 줍니다.
#
# [작은 예시] 이 코드는 그대로 실행됩니다 (다른 데이터입니다).
# names = ["이름", "나이", "도시"]
# ages = [31, 25, 40, 25]
# print("예시 '나이' 열 번호:", names.index("나이"))
# print("예시 최댓값:", max(ages), "/ 그 값의 번호:", ages.index(max(ages)))

# [문제]
#   ① header 에서 "CP값" 열이 몇 번인지 찍으세요.
print(header.index("CP값"))

#   ② 판정(6번 열)이 종류별로 몇 줄인지 딕셔너리로 세어 찍으세요.
result = {}
for row in rows:
    result[row[6]] = result.get(row[6], 0) + 1
print(result)
#   ③ CP값(5번 열)을 숫자 리스트 cp 로 만들고, 가장 큰 값과 그 값이 있는 줄의
#      라인·판정을 찍으세요.
cp = [float(i[5]) for i in rows]
print(cp.index(max(cp)))
print(rows[cp.index(max(cp))][0], rows[cp.index(max(cp))][6])

# [예상 결과]
#   ① 5
#   ② {'정상': 285, '이상': 12}
#   ③ 0.607 주간 정상
#
# 힌트 (2단)
#   [1단 · 방향]
#     ① 예시의 names.index 와 같은 모양입니다. 리스트 이름만 바꾸세요.
#     ② 실습 1 ② 의 for 문에서 row[0] 대신 판정 칸을 씁니다.
#     ③ float 리스트를 만든 뒤, max 로 값을 구하고 index 로 몇 번째 줄인지 찾아 rows 에 넣습니다.
#   [2단 · 거의 정답]
#     ① header.index("CP값")
#     ② for row in rows:  kinds[row[6]] = kinds.get(row[6], 0) + 1
#     ③ cp = [float(row[5]) for row in rows] · i = cp.index(max(cp)) · rows[i][0], rows[i][6]
#
# TODO ①
# print(header.index("____"))

# TODO ②
# kinds = {}
# for row in rows:
#     kinds[row[____]] = kinds.get(row[____], 0) + 1
# print(kinds)

# TODO ③
# cp = [float(row[____]) for row in rows]
# i = cp.index(max(cp))
# print(max(cp), rows[i][0], rows[i][____])

# [결과 해석]
#   열 이름으로 번호를 찾으면 열 순서가 바뀌어도 코드가 덜 깨집니다.
#   CP값이 가장 큰 줄(0.607)은 판정이 "정상" 이었습니다. 값이 크다고 꼭 이상은 아니에요.


# =====================================================================
# 실습 5 — 두 조건 함께 걸기, 비율 함수, 라인별 이상 비율
# =====================================================================
# [배울 것]
#   if 조건 두 개를 모두 만족해야 할 땐 and 로 묶습니다.
#   "몇 %인가" 는 (일부 / 전체 * 100) 이고, 자주 쓰면 함수로 만들어 두면 편합니다.
#
# [작은 예시] 이 코드는 그대로 실행됩니다.
def pct(part, total):
    return round(part / total * 100, 1)


# pairs = [("A", 80), ("B", 70), ("A", 90), ("A", 60)]
# print("예시 A 이면서 80 이상:", len([p for p in pairs if p[0] == "A" and p[1] >= 80]))
# print("예시 A 의 비율(%):", pct(len([p for p in pairs if p[0] == "A"]), len(pairs)))

# [문제]
#   ① 라인이 "주간" 이면서 판정이 "이상" 인 줄이 몇 줄인지 찍으세요.
count = 0
for row in rows:
    if row[0] == "주간" and row[6] == "이상":
        count += 1
print(count)
#   ② 소입로온도(1번 열)가 860 이상인 줄 중 판정이 "이상" 인 줄은 몇 줄이고,
#      860 이상인 줄은 전체 몇 줄인지 찍으세요 (float 로 바꿔 비교).
print(len([row for row in rows if float(row[1]) >= 860 and row[6] == "이상"]))
print(len([row for row in rows if float(row[1]) >= 860]))
#   ③ 예시의 pct 를 써서, 라인(주간·야간·특근)별 "이상" 비율(%)을 찍으세요.
for line in ("주간", "야간", "특근"):
    total = len([row for row in rows if row[0] == line])
    part = len([row for row in rows if row[0] == line and row[6] == "이상"])

    print(pct(part, total))


# [예상 결과]t
#   ① 7
#   ② 3 115
#   ③ 주간 7.0
#      야간 3.0
#      특근 2.0
#
# 힌트 (2단)
#   [1단 · 방향]
#     ① 조건 두 개를 and 로 이어 줄 개수를 셉니다. 실습 3 ① 과 비슷합니다.
#     ② 숫자 비교는 float(row[1]) >= 860 입니다. 두 숫자를 한 줄에 같이 찍으면 됩니다.
#     ③ for 로 라인을 돌며, 그 라인 줄 수와 그중 이상 줄 수를 각각 구해 pct 에 넣습니다.
#   [2단 · 거의 정답]
#     ① len([row for row in rows if row[0] == "주간" and row[6] == "이상"])
#     ② hot = [row for row in rows if float(row[1]) >= 860] · len([r for r in hot if r[6] == "이상"]), len(hot)
#     ③ mine = [row for row in rows if row[0] == line] · pct(len([r for r in mine if r[6] == "이상"]), len(mine))
#
# TODO ①
# print(len([row for row in rows if row[0] == "____" and row[6] == "____"]))

# TODO ②
# hot = [row for row in rows if float(row[____]) >= 860]
# print(len([r for r in hot if r[6] == "이상"]), len(hot))

# TODO ③
# for line in ("주간", "야간", "특근"):
#     mine = [row for row in rows if row[0] == line]
#     print(line, pct(len([r for r in mine if r[6] == "이상"]), len(____)))

# [결과 해석]
#   이상은 주간 7.0%, 야간 3.0%, 특근 2.0% 로 주간이 가장 많습니다.
#   소입로온도가 860 이상인 115줄 중 이상은 3줄뿐이라, 온도만으로는 이상을 거의 가려내지 못합니다.
