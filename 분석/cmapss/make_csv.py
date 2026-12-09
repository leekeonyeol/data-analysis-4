# =====================================================================
#  NASA C-MAPSS 원본 txt -> 전처리 전 csv (컬럼 이름만 붙여 그대로 옮김)
# =====================================================================
# 입력: raw/CMAPSSData/{train,test,RUL}_FD00x.txt (raw/CMAPSSData.zip 을 푼 것)
# 출력: cmapss_train.csv, cmapss_test.csv, cmapss_test_rul.csv
# 원칙(형님 지시): 행 삭제·값 수정·정규화·라벨 추가 없음. 추가 컬럼은 출처 구분용 subset 하나뿐.
#   값은 문자열(dtype=str)로 읽어 그대로 쓴다 -> "100.00" 같은 원본 표기도 바뀌지 않는다.
#   원본 행 끝 공백 2칸은 sep=r"\s+" 라 빈 컬럼이 생기지 않는다(아래 assert로 26컬럼 확인).
# 실행: python make_csv.py
import os

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw", "CMAPSSData")
SUBSETS = ["FD001", "FD002", "FD003", "FD004"]
COLS = (["unit", "cycle"] + [f"op_setting_{i}" for i in range(1, 4)]
        + [f"sensor_{i}" for i in range(1, 22)])


def n_lines(path):
    with open(path, encoding="ascii") as f:
        return sum(1 for line in f if line.strip())


def read_runs(split):
    parts = []
    for s in SUBSETS:
        path = os.path.join(RAW, f"{split}_{s}.txt")
        df = pd.read_csv(path, sep=r"\s+", header=None, dtype=str)
        assert df.shape[1] == 26, (path, df.shape)
        assert len(df) == n_lines(path), path
        df.columns = COLS
        df.insert(0, "subset", s)
        parts.append(df)
    return pd.concat(parts, ignore_index=True)


train = read_runs("train")
test = read_runs("test")

rul_parts = []
for s in SUBSETS:
    path = os.path.join(RAW, f"RUL_{s}.txt")
    r = pd.read_csv(path, sep=r"\s+", header=None, dtype=str, names=["rul_true"])
    assert len(r) == n_lines(path), path
    r.insert(0, "unit", [str(i) for i in range(1, len(r) + 1)])  # unit = 파일 행 순서(1부터)
    r.insert(0, "subset", s)
    rul_parts.append(r)
rul = pd.concat(rul_parts, ignore_index=True)

# --- 자체 점검: 행 수 = 원본 줄 수, 결측 0, 모든 값이 숫자로 읽힘, RUL 행 수 = test 엔진 수 ---
for name, df, split in [("train", train, "train"), ("test", test, "test"), ("rul", rul, "RUL")]:
    assert len(df) == sum(n_lines(os.path.join(RAW, f"{split}_{s}.txt")) for s in SUBSETS), name
    assert df.isna().sum().sum() == 0, name
    for c in df.columns.drop("subset"):
        pd.to_numeric(df[c], errors="raise")
for s in SUBSETS:
    assert test.loc[test.subset == s, "unit"].nunique() == (rul.subset == s).sum(), s

train.to_csv(os.path.join(HERE, "cmapss_train.csv"), index=False)
test.to_csv(os.path.join(HERE, "cmapss_test.csv"), index=False)
rul.to_csv(os.path.join(HERE, "cmapss_test_rul.csv"), index=False)

# --- 보고용 요약 ---
for name, df in [("train", train), ("test", test)]:
    print(f"[{name}] 행 {len(df)} / 컬럼 {df.shape[1]}")
    for s in SUBSETS:
        d = df[df.subset == s]
        # 운전 조건 수 확인용(파일에는 안 씀): 고도·마하·TRA 를 각각 정수·소수 2자리·정수로 반올림
        ops = d[["op_setting_1", "op_setting_2", "op_setting_3"]].astype(float).round(
            {"op_setting_1": 0, "op_setting_2": 2, "op_setting_3": 0}) + 0.0
        print(f"  {s}: 엔진 {d.unit.nunique()}, 행 {len(d)}, "
              f"cycle {d.cycle.astype(int).min()}~{d.cycle.astype(int).max()}, "
              f"op_setting 반올림 조합 수 {len(ops.drop_duplicates())}")
print(f"[rul] 행 {len(rul)} / 컬럼 {rul.shape[1]}, "
      f"rul_true {rul.rul_true.astype(int).min()}~{rul.rul_true.astype(int).max()}")
print("assert 전부 통과")
