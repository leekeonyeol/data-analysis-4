# =====================================================================
#  12단원 (교재형) - 시계열 데이터와 시간 인덱스: 순서도 데이터다
# =====================================================================
# ★ 09·10단원과 같은 방식이에요. 위에서 아래로 읽으면서 순서대로 푸세요.
#   - 장마다 [설명] → [예제](그대로 실행됨) → [문제]
#   - 문제 하나에 내가 쓰는 코드는 1~2줄(고급은 3줄까지). 나머지 줄은 미리 써 뒀어요.
#   - 문제는 5개: 초급 2 · 중급 2 · 고급 1
#
# ★ 문제 푸는 법
#   1) 문제 아래 코드 줄들(빈 `#` 줄 사이)만 선택 → Ctrl + / 로 # 를 한 번에 풀기. [정답 보기] 줄은 선택하지 마세요.
#   2) `____` 자리만 채웁니다.
#   3) 실행해서 [나와야 할 것] 과 같으면 다음 문제로!   4) 막히면 [힌트] → [정답 보기]
#
# ★ 그림은 이 파일 옆 outputs_12단원 폴더에 png 로 저장됩니다. 열어서 눈으로 확인하세요.
# ★ matplotlib 이 없으면 `pip install matplotlib`.
import os

import matplotlib

matplotlib.use("Agg")  # 창을 띄우지 않고 파일로만 그리는 모드 (pyplot 보다 먼저)
import matplotlib.pyplot as plt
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


OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs_12단원")
os.makedirs(OUT, exist_ok=True)  # 그림 저장 폴더 만들기 (이미 있으면 그냥 넘어감)

# 한글 글꼴 설정 (안 하면 한글이 □□ 로 깨져요)
for font_name in ("Malgun Gothic", "AppleGothic", "NanumGothic"):
    if font_name in {f.name for f in font_manager.fontManager.ttflist}:
        plt.rcParams["font.family"] = font_name
        break
plt.rcParams["axes.unicode_minus"] = False

df = pd.read_csv(
    dp("20_cmapss_fd001_sample.csv")
)  # 사이클 표: 엔진 5대 1116줄 26열, 빈 칸 0개
ts_raw = pd.read_csv(
    dp("20_engine01_timestamp_sample.csv")
)  # 시각 표: 엔진 1 을 시각으로 적은 표 182줄 6열, 빈 칸 5개

# 표 생김새
#   사이클 표 df
#     unit_nr      엔진 번호(1~5). 엔진 5대가 한 표에 세로로 쌓여 있어요
#     time_cycles  작동 회차. '진짜 시각' 이 아니라 '몇 번째 가동이냐'
#     s_1 ~ s_21   센서 21개 (단위는 파일에 없어서 '기록된 숫자' 로만 봅니다)
#   시각 표 ts_raw
#     timestamp    측정 시각. 2024-03-01 00:00 ~ 03-08 23:00, 한 시간에 한 줄 (CSV 라서 '글자' 로 들어와요)
#     temp_out · temp_core · pressure · vibration · flow   센서 5개 (= 엔진 1 의 s_2 · s_4 · s_7 · s_11 · s_15)
#     192시간인데 182줄 → 빠진 시각이 있어요(4장).  빈 칸 5개는 pressure 2 · vibration 3
e1 = (
    df[df["unit_nr"] == 1].sort_values("time_cycles").reset_index(drop=True)
)  # 엔진 1 (192회차)


# #####################################################################
# 1장. 시계열 표 - 순서가 정보다, 대상별로 끊어 본다
# #####################################################################
# [설명]
#   시계열 = 시간 순서대로 쌓인 표. 줄을 섞으면 평균은 같아도 '올라가고 있다' 는 정보가 사라져요.
#   이 표에는 엔진 5대가 섞여 있어서, 엔진마다 끊어서(unit_nr 별로) 봐야 해요.
#   df.groupby("열").size() 는 그 열의 값마다 줄이 몇 개인지 세어 줍니다.

# [예제] 섞어도 평균은 같다 → 순서 정보만 사라진다
_s = pd.Series([80.1, 80.3, 80.6])
_mixed = _s.sample(frac=1, random_state=0)  # 무작위로 섞기 (seed 고정)
print("예시: 평균", round(_s.mean(), 2), round(_mixed.mean(), 2))  # 80.33 80.33
print("예시: 순서", _s.tolist(), _mixed.tolist())  # 원래는 계속 오름, 섞으면 아님

# ---------------------------------------------------------------------
# 문제 1. (초급) 엔진(unit_nr)마다 회차가 몇 줄인지 세어 cnt 로 만드세요.  (쓰는 줄: 1줄)
#   [힌트] df.groupby("unit_nr") 뒤에 .size()
#   [나와야 할 것] {1: 192, 2: 287, 3: 179, 4: 189, 5: 269}   (합 1116 = 전체 줄 수)
#
cnt = df["unit_nr"].value_counts().sort_index()  # ← 여기만 쓰세요
print(cnt.to_dict())
cnt = df.groupby("unit_nr").size()
print(cnt.to_dict())
# print(cnt.to_dict())
#
#   [정답 보기] cnt = df.groupby("unit_nr").size()


# #####################################################################
# 2장. 글자를 시각으로 - pd.to_datetime 과 .dt
# #####################################################################
# [설명]
#   CSV 에서 읽은 시각은 '글자(str)' 예요. 글자로 정렬하면 "2024-3-10" 이 "2024-3-2" 보다 앞에 와요.
#   pd.to_datetime(열) 로 바꾸면 진짜 시각(Timestamp)이 되고, .dt.day · .dt.hour 처럼 꺼낼 수 있어요.

# [예제] 글자 정렬 vs 시각 정렬
_d = pd.Series(["2024-3-10", "2024-3-2"])
print(
    "예시: 글자로 정렬", sorted(_d.tolist())
)  # ['2024-3-10', '2024-3-2']  ← 10일이 앞! (오류 없이 틀림)
print(
    "예시: 시각으로 정렬", pd.to_datetime(_d).sort_values().dt.day.tolist()
)  # [2, 10]
print(
    "예시: 지금 timestamp 첫 칸의 종류 →", type(ts_raw["timestamp"].iloc[0]).__name__
)  # str

# ---------------------------------------------------------------------
# 문제 2. (초급) ts_raw 의 timestamp 열을 시각으로 바꿔서 같은 열에 다시 넣으세요.  (쓰는 줄: 1줄)
#   [힌트] ts_raw["timestamp"] = pd.to_datetime(...)
#   [나와야 할 것] Timestamp 8      (종류가 바뀌었고, .dt.day 로 날짜가 8일치인 걸 셀 수 있어요)
#
# ts_raw["timestamp"] = pd.to_datetime(
#     ts_raw["timestamp"]
# ).sort_values()  # ← 여기만 쓰세요
# print(ts_raw["timestamp"].dt.day)
# print(type(ts_raw["timestamp"].iloc[0]).__name__, ts_raw["timestamp"].dt.day.nunique())
# print(type(ts_raw["timestamp"].iloc[0]).__name__, ts_raw["timestamp"].dt.day.nunique())
#
#   [정답 보기] ts_raw["timestamp"] = pd.to_datetime(ts_raw["timestamp"])


# #####################################################################
# 3장. 시간 인덱스와 resample - 하루 단위로 다시 묶기
# #####################################################################
# [설명]
#   set_index("timestamp") 로 시각을 행 이름표(인덱스)로 올리면
#     ts.loc["2024-03-02"]  처럼 날짜만 적어도 그날 줄이 다 골라져요.
#     ts.resample("D").mean()  은 '하루(D)' 칸으로 다시 묶어 평균을 내요. (시간당이면 "h")
#   groupby 와 다른 점: resample 은 달력 눈금으로 묶어서, 기록이 없는 날도 칸이 생겨요.
#   아래 준비 줄은 2장 정답과 같은 일을 따로 해 둔 거예요. (2장을 안 풀어도 3장부터 돌아가게)
ts = ts_raw.copy()
ts["timestamp"] = pd.to_datetime(ts["timestamp"])
ts = ts.set_index("timestamp")

# [예제] .loc 에 날짜 넣기
print(
    "예시: 3월 2일 줄 수", len(ts.loc["2024-03-02"])
)  # 20  ← 24시간인데 20줄! (4시간 빠짐)
print(
    "예시: 3월 1일 0~2시",
    ts.loc["2024-03-01 00:00":"2024-03-01 02:00", "temp_out"].tolist(),
)

# ---------------------------------------------------------------------
# 문제 3. (중급) temp_out 을 하루 단위로 묶은 평균을 소수 둘째 자리로 반올림해 day 로 만드세요.  (쓰는 줄: 1줄)
#   [힌트] ts["temp_out"] 뒤에 .resample("D")  .mean()  .round(2)
#   [나와야 할 것] 8 [641.07, 641.34, 641.56, 641.68, 641.84, 642.1, 642.2, 642.35]
#   [그림 확인] 3_시간당과_일별.png 들쭉날쭉한 시간당 선 위에, 일별 평균 점 8개가 계단처럼 꾸준히 올라가요.
#              시간당 선만 보면 흔들림에 묻혀서 '오르고 있다' 가 잘 안 보여요. → 묶어 보는 이유


day = (
    ts["temp_out"].resample("D").mean().round(2)
)  # groupby은 있는 값만 해결, resample은 시계열을 빈 날 없이 일정 간격으로 해결
print(len(day), day.tolist())
fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(
    ts.index, ts["temp_out"], lw=0.8, alpha=0.5, label="시간당"
)  # lw = 선 굵기, alpha = 투명도(1 = 불투명)
ax.plot(
    day.index + pd.Timedelta(hours=12), day, "o-", label="일별 평균"
)  # 점을 그날 한가운데(12시)에 맞춰 00시로 데이터가 밀리는 걸 방지
ax.set_title("temp_out 시간당과 일별 평균")
ax.legend()
fig.tight_layout()  # 그래프의 다양한 부분들을 이쁘게 정리 (여백정리)
fig.savefig(os.path.join(OUT, "3_시간당과_일별.png"))
plt.close("all")

# day = ts["temp_out"].resample("D").mean().round(2)
# fig, ax = plt.subplots(figsize= (8,4))
# ax.plot(ts.index, ts["temp_out"], lw = 0.8, alpha = 0.5, label = "시간당")
# ax.plot(day.index + pd.Timedelta(hours=12), day, "o-", label = "일별 평균" )
# ax.legend()
# fig.tight_layout()
# fig.savefig(os.path.join(OUT, "3_시간당과_일별.png"))
# plt.close("all")
#
#   [정답 보기] day = ts["temp_out"].resample("D").mean().round(2)


# #####################################################################
# 4장. 두 종류의 결측 - 줄이 없는 것과 칸이 빈 것
# #####################################################################
# [설명]
#   처음 시각 ~ 마지막 시각이 8일 x 24시간 = 192시간인데 줄은 182개. 10시간은 측정 자체가 없어요.
#   이런 '줄이 없는 결측' 은 isna() 가 못 찾아요. 셀 줄이 없으니까요.
#     pd.date_range(시작, 끝, freq="h") 로 '있어야 할 시각 명단' 을 만들고,
#     명단.difference(있는 시각) 로 '명단엔 있는데 표엔 없는' 시각만 골라요.
#   '칸이 빈 결측'(NaN) 은 07단원처럼 isna().sum() 으로 셉니다.  → 시계열에선 둘 다 세야 해요.
#   빈 칸을 dropna 로 지우면? 빈 칸은 0 이 되지만 그 줄이 사라져 '1시간 간격' 이 깨져요(아래 예제).
#     diff · rolling 은 윗줄을 보고 계산해서, 간격이 깨지면 에러 없이 다른 답을 내요.

# [예제 1] 작은 명단으로 구멍 찾기
_all = pd.date_range("2024-01-01 00:00", "2024-01-01 04:00", freq="h")  # 0~4시, 5개
_have = pd.to_datetime(["2024-01-01 00:00", "2024-01-01 01:00", "2024-01-01 04:00"])
print(
    "예시: 빠진 시각", _all.difference(_have).strftime("%H:%M").tolist()
)  # ['02:00', '03:00'] # strftime("%H:%M") 시간을 원하는 문자열로 돌려줌

# [예제 2] dropna 로 지우면 1시간 간격이 몇 개 남나  (간격 = 인덱스의 diff)
_one = pd.Timedelta("1h")
_dropped = ts.dropna()
print(
    "예시: 줄 수",
    len(ts),
    "->",
    len(_dropped),
    "/ 1시간 간격",
    int((pd.Series(ts.index).diff() == _one).sum()),
    "->",
    int((pd.Series(_dropped.index).diff() == _one).sum()),
)  # 182 -> 177 / 175 -> 166  ← 5줄 지웠는데 간격 9개가 깨짐

# ---------------------------------------------------------------------
# 문제 4. (중급) 명단 full 은 만들어 뒀어요. ts 에 없는 시각을 missing 으로, 열별 빈 칸 수를 nan 으로 만드세요.  (쓰는 줄: 2줄)
#   [힌트] 예제 1 의 _all → full,  _have → ts.index   /   nan 은 ts.isna() 뒤에 .sum()
#   [나와야 할 것] 192 10
#                ['03-01 10:00', '03-01 11:00', '03-02 01:00', '03-02 16:00', '03-02 17:00',
#                 '03-02 18:00', '03-04 05:00', '03-04 18:00', '03-06 00:00', '03-06 01:00']
#                {'temp_out': 0, 'temp_core': 0, 'pressure': 2, 'vibration': 3, 'flow': 0} 5
#                (3월 2일에 4개 → 3장 예제의 20줄과 맞아요.  리포트엔 "빈 칸 5개 + 없는 시각 10개" 둘 다 적어요)
#
full = pd.date_range(ts.index.min(), ts.index.max(), freq="h")  # ts.index는 숫자열
missing = full.difference(ts.index)  # 측정이 안된 시각을 나타냄
nan = ts.isna().sum()  # ← 여기 (칸이 빈 결측)
print(len(full), len(missing))
print(missing.strftime("%m-%d %H:%M").tolist())
print(nan.to_dict(), int(nan.sum()))
#
#   [정답 보기] missing = full.difference(ts.index)  /  nan = ts.isna().sum()


# #####################################################################
# 5장. 변화 추적 - diff 와 급변 구간
# #####################################################################
# [설명]
#   사이클 표(e1)로 돌아와요. 시계열은 '값' 보다 '직전과 얼마나 달라졌나' 가 중요할 때가 많아요.
#     s.shift(1)   한 칸 아래로 밀기 (직전 값)          s.diff()  = s - s.shift(1)  (직전과의 차이)
#     s.pct_change() * 100   직전 대비 몇 % 변했나      s.rolling(3).mean()  최근 3개 이동평균
#   첫 줄은 직전이 없어서 diff 가 NaN 이에요.
#   '급변' 기준선은 데이터로 정해요: 변화량 크기(절댓값)의 평균 + 2 x 표준편차.
#   이 기준선은 연습용으로 정한 선이에요. 그래서 "급변 N곳" 을 보고할 땐 기준선 값을 꼭 같이 적어요.

# [예제] shift · diff · pct_change 한눈에
_x = pd.Series([10.0, 12.0, 11.0, 15.0])
print("예시: shift ", _x.shift(1).tolist())  # [nan, 10.0, 12.0, 11.0]
print("예시: diff  ", _x.diff().tolist())  # [nan, 2.0, -1.0, 4.0]
print(
    "예시: pct % ", (_x.pct_change() * 100).round(1).tolist()
)  # [nan, 20.0, -8.3, 36.4]
print(
    "예시: rolling(3)", _x.rolling(3).mean().round(2).tolist()
)  # [nan, nan, 11.0, 12.67]

# ---------------------------------------------------------------------
# 문제 5. (고급) 엔진 1 의 s_11 에서 급변 회차를 찾으세요.  (쓰는 줄: 3줄)
#   ① d   = s_11 의 변화량(diff)
#   ② th  = d 절댓값의 평균 + 2 x d 절댓값의 표준편차
#   ③ big = d 절댓값이 th 보다 큰 줄의 time_cycles
#   [힌트] d.abs() 가 절댓값.  ③ 은 e1["time_cycles"][조건] 모양 (조건으로 줄 고르기)
#   [나와야 할 것] 0.3609 [12, 58, 61, 73, 92, 166]
#                전반부(1~96) 5 / 후반부(97~192) 1
#                ★ "뒤로 갈수록 급변이 늘 것" 이라는 예상과 반대예요. 하지만 6곳뿐이라 근거가 얇아요.
#                  기준선을 2 → 1 배로 낮추면 29곳, 3 배로 올리면 2곳. 13단원에서 191개를 다 쓰는 법을 배워요.
#
s = e1["s_11"]
d = s.diff()  # ← 여기 ①
th = d.abs().mean() + 2 * d.abs().std()  # ← 여기 ②
big = e1["time_cycles"][d.abs() > th]  # ← 여기 ③
print(round(th, 4), big.tolist())
print("전반부(1~96)", int((big <= 96).sum()), "/ 후반부(97~192)", int((big > 96).sum()))

#   [정답 보기] d = s.diff()  /  th = d.abs().mean() + 2 * d.abs().std()  /  big = e1["time_cycles"][d.abs() > th]
