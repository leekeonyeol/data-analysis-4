# =====================================================================
#  CNC experiment_01 회귀 모델: S_CurrentFeedback(스핀들 부하) 예측 - A안/B안 (김따짐 비판 반영판)
# =====================================================================
# 데이터: ../cnc_experiment_01/data/experiment_01.csv (복사하지 않고 그대로 읽는다)
#   줄 순서 = 시간 순서로 본다(EDA와 같은 가정). 단위는 파일에 없다 -> 그림 축에 "단위 미상".
# 두 모델 (팀장 결정)
#   A안 "운전 조건 모델"(본 모델): X/Y/Z 위치·속도·가속도와 위치 추종오차, 이송, 가공 여부·방향.
#       스핀들 열은 하나도 안 들어간다(반응 3열은 빼고, S_SetVelocity·S_SetAcceleration은 근사 상수라 빠짐).
#       S_SetVelocity가 상수라 S_ActualVelocity 변동은 '부하로 처진 결과'뿐 -> 넣으면 이상이 예측에 흡수된다.
#   B안 "구동계 점검 모델"(참고): A안 + 스핀들 반응 3열. 속도 처짐과 전류가 서로 맞는지 보는 용도.
#       공정 부하 이상은 못 잡는다(부하가 속도 처짐으로 먼저 반영되면 예측도 같이 따라간다).
# 실행: PYTHONIOENCODING=utf-8 python model.py > model_output.txt   -> 콘솔 출력 + figs/*.png
# 방식: 레포 19~21단원(sklearn RandomForest·LinearRegression·mean_absolute_error·mean_squared_error),
#       그림은 ../cnc_experiment_01/eda.py 의 Agg·한글 폰트·공정 배경색 방식을 따른다.
import os

import matplotlib

matplotlib.use("Agg")  # 창을 띄우지 않고 파일로만 그리는 모드 (pyplot 보다 먼저)
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import TimeSeriesSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "cnc_experiment_01", "data", "experiment_01.csv")
OUT = os.path.join(HERE, "figs")
os.makedirs(OUT, exist_ok=True)
SEED = 42
SEEDS = [42, 0, 1, 2, 3]  # RF는 시드 5개 평균±편차로 낸다
N_TREES = 100
TARGET = "S_CurrentFeedback"
Q_MAIN = 99.5  # 잔차 이상 기준: CV 잔차 |잔차|의 99.5% 분위수
S_RESP = ["S_ActualVelocity", "S_ActualAcceleration", "S_PosErr"]  # 스핀들 반응 3열
LIN_DROP = ["X_PosErr", "Y_PosErr", "Z_PosErr"]  # = Actual - Set 위치 -> 선형종속이라 Ridge 입력에서 뺀다

for font_name in ("Malgun Gothic", "AppleGothic", "NanumGothic"):
    if font_name in {f.name for f in font_manager.fontManager.ttflist}:
        plt.rcParams["font.family"] = font_name
        break
plt.rcParams["axes.unicode_minus"] = False
pd.set_option("display.width", 220)
pd.set_option("display.max_columns", 30)
F4 = lambda v: "%.4f" % v


def title(s):
    print("\n" + "=" * 70 + "\n" + s + "\n" + "=" * 70)


def score(y_true, y_pred):
    """레포 21단원 방식: MAE, RMSE=sqrt(MSE), 그리고 R2"""
    return {"MAE": mean_absolute_error(y_true, y_pred),
            "RMSE": np.sqrt(mean_squared_error(y_true, y_pred)),
            "R2": r2_score(y_true, y_pred)}


df = pd.read_csv(DATA, encoding="utf-8-sig")
mp = df["Machining_Process"]
row = df.index.to_series()
assert len(df) == 1055, len(df)

# #####################################################################
title("1. 행 구분: 스핀들 상태·과도·Z 접근 (EDA eda.py 와 같은 정의)")
# #####################################################################
cut = mp.str.startswith("Layer")
cut_med = df.loc[cut, "S_ActualVelocity"].median()
sv = df["S_ActualVelocity"]
state = pd.Series(np.where(sv >= 0.95 * cut_med, "정속", np.where((sv - 4).abs() <= 0.01, "정지", "변속")), index=df.index)
chg = state == "변속"
trans = chg | (chg.shift(1, fill_value=False) & (state == "정속"))
z_app = pd.Series(False, index=df.index)
for p in mp[cut].unique():
    g = df.loc[mp == p, "Z_ActualPosition"]
    z_app[g[g > g.min()].index] = True
clean = cut & ~z_app & ~trans
print("스핀들 상태별 행 수:", state.value_counts().to_dict())
print("과도 행:", df.index[trans].tolist())
print("Z 접근 행 수: %d / 정상 가공 행 수: %d (EDA 950과 같아야 함)" % (z_app.sum(), clean.sum()))
assert clean.sum() == 950

# #####################################################################
title("2. 분할: 시간 순서")
# #####################################################################
# 스핀들 정지(Prep 등)·과도 행은 모델 범위에서 뺀다: 넣으면 "꺼짐 vs 켜짐"만 맞혀도 R2가 높게 나온다.
# end(행 1047~1054)는 마지막 행에서 감속이 시작돼 뺀다.
in_scope = (state == "정속") & ~trans
l3_start = df.index[mp == "Layer 3 Up"].min()
l2_start = df.index[mp == "Layer 2 Up"].min()
train_m = in_scope & (row < l3_start) & mp.isin(["Layer 1 Up", "Layer 1 Down", "Layer 2 Up", "Layer 2 Down", "Repositioning"])
test_m = in_scope & mp.isin(["Layer 3 Up", "Layer 3 Down"])
test_clean_m = test_m & clean
# 층 단위 검증: Layer1(+직후 Repositioning) -> Layer2. 최종 시험 Layer1+2 -> Layer3 은 5절.
l1_m = train_m & (row < l2_start)
l2_m = train_m & mp.isin(["Layer 2 Up", "Layer 2 Down"])
print("학습 행 수: %d (행 %d~%d)" % (train_m.sum(), row[train_m].min(), row[train_m].max()))
print("  공정별:", mp[train_m].value_counts(sort=False).to_dict())
print("시험 행 수(Layer3 전체): %d (행 %d~%d), 그중 정상 가공 %d / Z 접근 %d"
      % (test_m.sum(), row[test_m].min(), row[test_m].max(), test_clean_m.sum(), (test_m & z_app).sum()))
print("층 단위 검증 L1->L2: 학습 %d행(행 %d~%d) / 검증 %d행(행 %d~%d)"
      % (l1_m.sum(), row[l1_m].min(), row[l1_m].max(), l2_m.sum(), row[l2_m].min(), row[l2_m].max()))
print("뺀 행: 정지·변속·과도 %d, end %d" % ((~in_scope).sum(), (in_scope & (mp == "end")).sum()))
print("※ Layer3의 Z 최저 위치 %.4g는 학습(Layer1 %.4g, Layer2 %.4g)보다 낮다 -> Z 위치는 학습 범위 밖 값(외삽)"
      % tuple(df.loc[mp == p, "Z_ActualPosition"].min() for p in ["Layer 3 Up", "Layer 1 Up", "Layer 2 Up"]))

# #####################################################################
title("3. 입력 특성: A안 / B안")
# #####################################################################
ELEC = ("CurrentFeedback", "DCBusVoltage", "OutputCurrent", "OutputVoltage", "OutputPower")
X_all = pd.DataFrame(index=df.index)
for a in ["X", "Y", "Z"]:
    for k in ["Position", "Velocity", "Acceleration"]:
        X_all[f"{a}_Actual{k}"] = df[f"{a}_Actual{k}"]
        X_all[f"{a}_Set{k}"] = df[f"{a}_Set{k}"]
for k in ["Velocity", "Acceleration"]:
    X_all[f"S_Actual{k}"] = df[f"S_Actual{k}"]
    X_all[f"S_Set{k}"] = df[f"S_Set{k}"]
X_all["M_CURRENT_FEEDRATE"] = df["M_CURRENT_FEEDRATE"]
for a in ["X", "Y", "Z", "S"]:  # 파생: 위치 추종 오차(Actual-Set). 기계적 지연이라 전기 신호가 아니다
    X_all[f"{a}_PosErr"] = df[f"{a}_ActualPosition"] - df[f"{a}_SetPosition"]
X_all["is_cut"] = cut.astype(int)  # 층 번호는 넣지 않는다(시험 Layer3이 학습에 없는 값). 가공 여부·방향만.
X_all["is_up"] = mp.str.endswith("Up").astype(int)
assert not any(c.endswith(ELEC) for c in X_all.columns), "전기 신호가 입력에 섞임(누수)"

# 근사 상수 판정: 학습 구간 표준편차 < 1e-3. nunique()==1 로는 소수점 끝자리 잡음(예: 4 / 4.000000954)이 빠져나간다
CONST_SD = 1e-3
sd_tr = X_all.loc[train_m].std()
const_tr = sd_tr[sd_tr < CONST_SD].index.tolist()
print("근사 상수 판정(학습 표준편차 < %g)에 걸린 열:" % CONST_SD)
for c in const_tr:
    print("   %-22s 표준편차 %.3g, 값 종류 %d개: %s" % (c, sd_tr[c], X_all.loc[train_m, c].nunique(),
                                              X_all.loc[train_m, c].value_counts().head(5).to_dict()))
print("그중 값이 2종 이상이라 예전 nunique()==1 판정을 빠져나갔던 열:",
      [c for c in const_tr if X_all.loc[train_m, c].nunique() > 1])
FEATS_B = [c for c in X_all.columns if c not in const_tr]
FEATS_A = [c for c in FEATS_B if c not in S_RESP]
PLANS = {"A": FEATS_A, "B": FEATS_B}
print("뺀 열: 전기 신호 전부(누수) / S_Actual·SetPosition(회전각 누적 = 시간 대용) / M_sequence_number(줄 번호)")
print("       M_CURRENT_PROGRAM_NUMBER·S_SystemInertia(상수) / 층 번호(시험 값이 학습에 없음)")
print("학습 구간에서 (근사) 상수라 뺀 열:", const_tr)
print("A안 입력 %d개(RF):" % len(FEATS_A), FEATS_A)
print("B안 입력 %d개(RF): A안 + %s" % (len(FEATS_B), S_RESP))
print("Ridge 입력: 각 안에서 %s 를 뺀다 (Actual-Set 위치와 선형종속)" % LIN_DROP)
y_all = df[TARGET]
y_tr = y_all[train_m]
y_te = y_all[test_m]
print("목표 %s: 학습 평균 %.4f, 표준편차 %.4f / 시험 평균 %.4f, 표준편차 %.4f"
      % (TARGET, y_tr.mean(), y_tr.std(), y_te.mean(), y_te.std()))


class GroupMean:
    """공정별 평균 기준선 (가공 여부 x 방향). sklearn 모델처럼 fit/predict만 흉내"""

    def fit(self, X, y):
        self.m = y.groupby(X["is_cut"].astype(str) + "_" + X["is_up"].astype(str)).mean()
        self.all = y.mean()
        return self

    def predict(self, X):
        return (X["is_cut"].astype(str) + "_" + X["is_up"].astype(str)).map(self.m).fillna(self.all).to_numpy()


class Lag1:
    """직전 값 기준선: 바로 앞 행(파일 순서)의 실제 전류를 그대로 예측값으로. 학습할 것이 없다"""

    def fit(self, X, y):
        return self

    def predict(self, X):
        return y_all.shift(1).loc[X.index].to_numpy()


rf = lambda d, leaf, s=SEED: (lambda: RandomForestRegressor(n_estimators=N_TREES, max_depth=d, min_samples_leaf=leaf,
                                                            random_state=s, n_jobs=-1))
ridge = lambda alpha: (lambda: make_pipeline(StandardScaler(), Ridge(alpha=alpha)))  # 스케일러는 각 학습 겹 안에서만 fit
lin_cols = lambda feats: [c for c in feats if c not in LIN_DROP]
tss = TimeSeriesSplit(n_splits=5)
FOLDS = ["%d겹(검증 %d~%d)" % (i + 1, y_tr.index[va].min(), y_tr.index[va].max()) for i, (_, va) in enumerate(tss.split(y_tr))]


def cv(make, cols):
    """학습 구간 TimeSeriesSplit 5겹. 겹별 검증 점수 + 그 겹 학습 MAE(과적합 격차용) + 검증 예측(OOF)"""
    Xc, rows, oof = X_all.loc[train_m, cols], [], pd.Series(np.nan, index=y_tr.index)
    for tr_i, va_i in tss.split(Xc):
        m = make().fit(Xc.iloc[tr_i], y_tr.iloc[tr_i])
        p = m.predict(Xc.iloc[va_i])
        oof.iloc[va_i] = p
        rows.append({**score(y_tr.iloc[va_i], p), "학습MAE": mean_absolute_error(y_tr.iloc[tr_i], m.predict(Xc.iloc[tr_i]))})
    return pd.DataFrame(rows, index=FOLDS), oof


def holdout(make, cols, trm, tem):
    m = make().fit(X_all.loc[trm, cols], y_all[trm])
    return m, pd.Series(m.predict(X_all.loc[tem, cols]), index=y_all[tem].index)


def one_se(tab, simple_cols, asc):
    """1-SE 규칙: CV MAE가 (최저 + 최저 모델의 겹 표준오차) 안인 설정 중 가장 단순한 것"""
    best = tab["CV_MAE"].idxmin()
    lim = tab.loc[best, "CV_MAE"] + tab.loc[best, "CV_MAE편차"] / np.sqrt(tss.n_splits)
    return tab[tab["CV_MAE"] <= lim].sort_values(simple_cols, ascending=asc).index[0], lim


# #####################################################################
title("4. 학습 구간 CV로 설정 고르기 (시험 구간은 안 씀)")
# #####################################################################
CHOSEN = {}
for plan, feats in PLANS.items():
    print("\n----- %s안 -----" % plan)
    g = []
    for d in [3, 5, 8, None]:
        for leaf in [1, 5, 20, 50]:
            r, _ = cv(rf(d, leaf), feats)
            g.append({"max_depth": -1 if d is None else d, "min_samples_leaf": leaf, "CV_MAE": r["MAE"].mean(),
                      "CV_MAE편차": r["MAE"].std(), "학습MAE": r["학습MAE"].mean(), "격차(CV-학습)": r["MAE"].mean() - r["학습MAE"].mean()})
    g = pd.DataFrame(g)
    # 단순함: leaf 클수록, depth 작을수록 (None=-1 은 가장 복잡하므로 정렬용으로 99로 바꿈)
    g["_d"] = g["max_depth"].replace(-1, 99)
    pick, lim = one_se(g, ["min_samples_leaf", "_d"], [False, True])
    print("RF 그리드 (seed=%d, 나무 %d, max_depth -1 = 제한 없음):" % (SEED, N_TREES))
    print(g.drop(columns="_d").sort_values("CV_MAE").to_string(index=False, float_format=F4))
    d_ = None if g.loc[pick, "max_depth"] == -1 else int(g.loc[pick, "max_depth"])
    leaf_ = int(g.loc[pick, "min_samples_leaf"])
    print("RF 선택(1-SE, 기준 CV_MAE <= %.4f 중 leaf 최대·depth 최소): max_depth=%s, min_samples_leaf=%d" % (lim, d_, leaf_))

    rg = []
    for alpha in [0.1, 1, 10, 100, 1000]:
        r, _ = cv(ridge(alpha), lin_cols(feats))
        rg.append({"alpha": alpha, "CV_MAE": r["MAE"].mean(), "CV_MAE편차": r["MAE"].std(), "CV_MAE최대겹": r["MAE"].max()})
    rg = pd.DataFrame(rg)
    rpick, rlim = one_se(rg, ["alpha"], [False])
    print("Ridge 그리드:")
    print(rg.to_string(index=False, float_format=F4))
    print("Ridge 선택(1-SE, alpha 최대): alpha=%g" % rg.loc[rpick, "alpha"])
    CHOSEN[plan] = {"rf": (d_, leaf_), "alpha": rg.loc[rpick, "alpha"]}

# #####################################################################
title("5. 모델별 CV·층 단위 검증 (L1->L2) - RF는 시드 5개 평균±편차")
# #####################################################################
BASE = {
    "기준선: 학습 평균": (lambda: DummyRegressor(strategy="mean"), ["is_cut"]),
    "기준선: 공정별 평균": (GroupMean, ["is_cut", "is_up"]),
    "기준선: 직전 값(lag-1)": (Lag1, ["is_cut"]),
    "기준선: S속도 단변량 선형": (LinearRegression, ["S_ActualVelocity"]),
}
OOF, VAL, FOLD = {}, {}, {}  # FOLD = 겹별 검증 MAE (RF는 시드 5개 평균)
rows = []
for name, (make, cols) in BASE.items():
    r, OOF[name] = cv(make, cols)
    FOLD[name] = r["MAE"]
    _, VAL[name] = holdout(make, cols, l1_m, l2_m)
    rows.append({"모델": name, "CV_MAE": r["MAE"].mean(), "CV_MAE겹편차": r["MAE"].std(), "CV_R2": r["R2"].mean(),
                 "시드편차": np.nan, "L1→L2_MAE": mean_absolute_error(y_all[l2_m], VAL[name]), "L1→L2_R2": r2_score(y_all[l2_m], VAL[name])})
for plan, feats in PLANS.items():
    a = CHOSEN[plan]["alpha"]
    name = f"{plan}안 Ridge(alpha={a:g})"
    r, OOF[name] = cv(ridge(a), lin_cols(feats))
    FOLD[name] = r["MAE"]
    _, VAL[name] = holdout(ridge(a), lin_cols(feats), l1_m, l2_m)
    rows.append({"모델": name, "CV_MAE": r["MAE"].mean(), "CV_MAE겹편차": r["MAE"].std(), "CV_R2": r["R2"].mean(), "시드편차": np.nan,
                 "L1→L2_MAE": mean_absolute_error(y_all[l2_m], VAL[name]), "L1→L2_R2": r2_score(y_all[l2_m], VAL[name])})
    d_, leaf_ = CHOSEN[plan]["rf"]
    name = f"{plan}안 RF(depth={d_}, leaf={leaf_})"
    per, oofs, vals, folds_ = [], [], [], []
    for s in SEEDS:
        r, o = cv(rf(d_, leaf_, s), feats)
        _, v = holdout(rf(d_, leaf_, s), feats, l1_m, l2_m)
        oofs.append(o)
        vals.append(v)
        folds_.append(r["MAE"])
        per.append({"CV_MAE": r["MAE"].mean(), "겹편차": r["MAE"].std(), "CV_R2": r["R2"].mean(),
                    "L1→L2_MAE": mean_absolute_error(y_all[l2_m], v), "L1→L2_R2": r2_score(y_all[l2_m], v)})
    per = pd.DataFrame(per)
    FOLD[name] = pd.concat(folds_, axis=1).mean(axis=1)
    OOF[name] = pd.concat(oofs, axis=1).mean(axis=1)  # 잔차 기준용: 시드 5개 평균 예측
    VAL[name] = pd.concat(vals, axis=1).mean(axis=1)
    rows.append({"모델": name, "CV_MAE": per["CV_MAE"].mean(), "CV_MAE겹편차": per["겹편차"].mean(), "CV_R2": per["CV_R2"].mean(),
                 "시드편차": per["CV_MAE"].std(), "L1→L2_MAE": per["L1→L2_MAE"].mean(), "L1→L2_R2": per["L1→L2_R2"].mean(),
                 "L1→L2_MAE시드편차": per["L1→L2_MAE"].std()})
val_tab = pd.DataFrame(rows).set_index("모델")
print(val_tab.to_string(float_format=F4))
print("※ CV_MAE겹편차 = 5겹 사이 편차, 시드편차 = RF 시드 5개 사이 CV_MAE 편차")
print("\n겹별 검증 MAE:")
print(pd.DataFrame({k: v.to_numpy() for k, v in FOLD.items()}, index=FOLDS).T.to_string(float_format=F4))

# 모델 고르기 규칙
#  1) 안정성: 어느 한 겹이라도 MAE가 학습 평균 기준선의 같은 겹 MAE의 2배를 넘으면 '불안정'으로 뺀다.
#     (Ridge는 학습에 없던 Z 이동 행에서 외삽이 폭주한다 - 그 겹 편차는 '잡음'이 아니라 결함이라 편차 비교에 쓰면 안 된다)
#  2) 남은 Ridge·RF의 겹별 차이(쌍대)의 평균이 그 표준오차(편차/√5)보다 크지 않으면 단순한 Ridge.
base_fold = FOLD["기준선: 학습 평균"]
stable = lambda n: bool((FOLD[n] <= 2 * base_fold).all())


def paired(a, b):
    """겹별 차이 (a - b)의 평균과 표준오차. 양수면 b가 더 좋다"""
    d = FOLD[a] - FOLD[b]
    return d.mean(), d.std() / np.sqrt(len(d))


print("\n모델 고르기: 1) 어느 겹이든 MAE > 2 x 학습 평균 기준선(같은 겹)이면 불안정으로 제외 "
      "2) 남은 Ridge·RF 겹별 차이 평균이 표준오차 이하면 단순한 Ridge "
      "3) 그 모델도 가장 단순한 기준선(A안 학습 평균 / B안 S속도 단변량)보다 표준오차 넘게 낫지 않으면 기준선을 최종 선택")
MODEL, SEL = {}, {}  # MODEL = 학습형 후보 중 선택(중요도·그림용), SEL = 최종 선택(잔차 분석용, 기준선일 수 있음)
SIMPLE = {"A": "기준선: 학습 평균", "B": "기준선: S속도 단변량 선형"}
for plan in PLANS:
    rn = [i for i in val_tab.index if i.startswith(plan + "안 Ridge")][0]
    fn = [i for i in val_tab.index if i.startswith(plan + "안 RF")][0]
    print("  %s안 안정성: %s %s / %s %s" % (plan, rn, "안정" if stable(rn) else "불안정(제외)", fn, "안정" if stable(fn) else "불안정(제외)"))
    cands = [n for n in (rn, fn) if stable(n)]
    if len(cands) == 2:
        m_, se_ = paired(rn, fn)
        MODEL[plan] = fn if m_ > se_ else rn
        print("  %s안: Ridge-RF 겹별 차 평균 %.4f, 표준오차 %.4f -> %s" % (plan, m_, se_, MODEL[plan]))
    else:
        MODEL[plan] = cands[0] if cands else fn
        print("  %s안: 학습형 후보 %s" % (plan, MODEL[plan]))
print("\n학습형 후보 vs 기준선 (겹별 쌍대 차 = 기준선 MAE - 모델 MAE, 양수면 모델이 좋음):")
for plan in PLANS:
    refs = ["기준선: 학습 평균", "기준선: 공정별 평균", "기준선: 직전 값(lag-1)"] + (["기준선: S속도 단변량 선형"] if plan == "B" else [])
    for b in refs:
        m_, se_ = paired(b, MODEL[plan])
        print("  %s vs %s: CV 차 %.4f ± 표준오차 %.4f (%s) / L1→L2 MAE %.4f vs %.4f"
              % (MODEL[plan], b, m_, se_, "모델이 나음" if m_ > se_ else ("기준선이 나음" if m_ < -se_ else "차이 없음(표준오차 안)"),
                 val_tab.loc[MODEL[plan], "L1→L2_MAE"], val_tab.loc[b, "L1→L2_MAE"]))
    m_, se_ = paired(SIMPLE[plan], MODEL[plan])
    SEL[plan] = MODEL[plan] if m_ > se_ else SIMPLE[plan]
    print("  => %s안 최종 선택: %s" % (plan, SEL[plan]))

# #####################################################################
title("6. 시험(Layer1+2 -> Layer3) - A안·B안 각각 한 번만 연다")
# #####################################################################
PRED = {}
test_rows = []


def test_score(name, p):
    for part, m in [("시험 전체", test_m), ("시험 정상 가공", test_clean_m)]:
        idx = y_te.index[m[y_te.index]]
        test_rows.append({"모델": name, "구간": part, "n": len(idx), **score(y_te[idx], p[idx])})


for name, (make, cols) in BASE.items():
    _, PRED[name] = holdout(make, cols, train_m, test_m)
    test_score(name, PRED[name])
FIT_TR = {}
for plan, feats in PLANS.items():  # 이 반복이 각 안의 시험 구간을 여는 단 한 번
    a = CHOSEN[plan]["alpha"]
    name = f"{plan}안 Ridge(alpha={a:g})"
    m, PRED[name] = holdout(ridge(a), lin_cols(feats), train_m, test_m)
    FIT_TR[name] = mean_absolute_error(y_tr, m.predict(X_all.loc[train_m, lin_cols(feats)]))
    test_score(name, PRED[name])
    d_, leaf_ = CHOSEN[plan]["rf"]
    name = f"{plan}안 RF(depth={d_}, leaf={leaf_})"
    ps, tr_mae, seed_rows = [], [], []
    for s in SEEDS:
        m, p = holdout(rf(d_, leaf_, s), feats, train_m, test_m)
        ps.append(p)
        tr_mae.append(mean_absolute_error(y_tr, m.predict(X_all.loc[train_m, feats])))
        seed_rows.append({"시드": s, **score(y_te, p), **{"정상가공_" + k: v for k, v in score(y_te[test_clean_m[y_te.index]], p[test_clean_m[y_te.index]]).items()}})
    PRED[name] = pd.concat(ps, axis=1).mean(axis=1)
    FIT_TR[name] = np.mean(tr_mae)
    sr = pd.DataFrame(seed_rows)
    print("%s 시드별 시험 점수 -> 평균±편차: MAE %.4f±%.4f, R2 %.4f±%.4f / 정상 가공 MAE %.4f±%.4f, R2 %.4f±%.4f"
          % (name, sr["MAE"].mean(), sr["MAE"].std(), sr["R2"].mean(), sr["R2"].std(),
             sr["정상가공_MAE"].mean(), sr["정상가공_MAE"].std(), sr["정상가공_R2"].mean(), sr["정상가공_R2"].std()))
    test_score(name + " [시드5 평균예측]", PRED[name])
res_tab = pd.DataFrame(test_rows)
print(res_tab.to_string(index=False, float_format=F4))
print("\n학습 구간 자체 MAE(과적합 확인): " + ", ".join("%s %.4f" % (k, v) for k, v in FIT_TR.items()))

# #####################################################################
title("7. 순열 중요도 (L1->L2 검증에서 계산, 시험 구간은 안 씀) + Ridge 표준화 계수")
# #####################################################################
PIMP = {}
for plan, feats in PLANS.items():
    s = MODEL[plan]
    if "RF" in s:
        make, cols = rf(*CHOSEN[plan]["rf"]), feats
    else:
        make, cols = ridge(CHOSEN[plan]["alpha"]), lin_cols(feats)
    m = make().fit(X_all.loc[l1_m, cols], y_all[l1_m])
    pi = permutation_importance(m, X_all.loc[l2_m, cols], y_all[l2_m], scoring="neg_mean_absolute_error",
                                n_repeats=10, random_state=SEED)
    PIMP[plan] = pd.DataFrame({"MAE증가_평균": pi.importances_mean, "편차": pi.importances_std}, index=cols).sort_values("MAE증가_평균", ascending=False)
    print("\n%s안 (%s) 순열 중요도 = 그 열을 섞었을 때 L2 검증 MAE가 늘어난 양 (상위 10):" % (plan, s))
    print(PIMP[plan].head(10).to_string(float_format=F4))
    rm = make_pipeline(StandardScaler(), Ridge(alpha=CHOSEN[plan]["alpha"])).fit(X_all.loc[train_m, lin_cols(feats)], y_tr)
    co = pd.Series(rm[-1].coef_, index=lin_cols(feats))
    print("%s안 Ridge 표준화 계수 |값| 상위 8 (학습 Layer1+2 전체로 fit):" % plan)
    print(co.reindex(co.abs().sort_values(ascending=False).index).head(8).to_string(float_format=F4))

# #####################################################################
title("8. 잔차 분석 (선택 모델) - 분포 차이·자기상관·드리프트·이상 기준")
# #####################################################################


def runs_over(r, th):
    """|잔차| > th 인 행이 연속(행 번호 +1)으로 이어지는 구간 목록 [(시작, 끝, 길이)]"""
    hit = r.index[r.abs() > th].to_series()
    if hit.empty:
        return []
    return [(int(g.min()), int(g.max()), len(g)) for _, g in hit.groupby(hit.diff().ne(1).cumsum())]


RES, TH, ALARM = {}, {}, {}
for plan in PLANS:
    s = SEL[plan]
    cvr = (y_tr - OOF[s]).dropna()
    ter = y_te - PRED[s]
    RES[plan] = ter
    print("\n----- %s안: %s -----" % (plan, s))
    print("분포: CV 잔차 n=%d 평균 %.4f 표준편차 %.4f / 시험 잔차 n=%d 평균 %.4f 표준편차 %.4f (비 %.3f)"
          % (len(cvr), cvr.mean(), cvr.std(), len(ter), ter.mean(), ter.std(), ter.std() / cvr.std()))
    print("|잔차| 분위수:")
    print(pd.DataFrame({q: [cvr.abs().quantile(q / 100), ter.abs().quantile(q / 100)] for q in [50, 90, 95, 99, 99.5]},
                       index=["CV", "시험"]).to_string(float_format=F4))
    acf = pd.DataFrame({f"lag{k}": [cvr.autocorr(k), ter.autocorr(k)] for k in range(1, 6)}, index=["CV", "시험"])
    print("잔차 자기상관(ACF):")
    print(acf.to_string(float_format=F4))
    # 드리프트: 층별 목표 평균과 층별·겹별 잔차 평균. 자기상관을 고려한 유효 표본 n_eff = n(1-ρ1)/(1+ρ1)
    rho = ter.autocorr(1)
    n_eff = len(ter) * (1 - rho) / (1 + rho)
    print("드리프트 확인: 시험 잔차 평균 %.4f, 표준오차(n=%d) %.4f, 유효표본 %.1f 기준 표준오차 %.4f"
          % (ter.mean(), len(ter), ter.std() / np.sqrt(len(ter)), n_eff, ter.std() / np.sqrt(n_eff)))
    print("  ※ 유효표본은 AR(1)(lag1만) 가정이다. lag1이 음수라 n보다 커지고, lag3이 강해서 이 보정이 안 맞을 수 있다 -> 두 표준오차를 같이 본다")
    print("  목표 평균 층별(정속 범위):", {k: round(float(y_all[in_scope & mp.str.startswith(k)].mean()), 4) for k in ["Layer 1", "Layer 2", "Layer 3"]})
    print("  시험 잔차 평균 공정별:", ter.groupby(mp[ter.index]).mean().round(4).to_dict())
    print("  CV 잔차 평균 겹별:", {f: round(float(cvr[y_tr.index[va]].mean()), 4) for f, (_, va) in zip(FOLDS, tss.split(y_tr)) if y_tr.index[va][0] in cvr.index})

    # 이상 기준: CV |잔차| 99.5% 분위수 + 연속 k행. k는 'CV(정상 가정 구간)에서 경보 0건이 되는 가장 작은 k'
    print("이상 기준표 (k = CV에서 경보가 0건이 되는 최소 연속 행 수):")
    tab = []
    for q in [95, 99, Q_MAIN]:
        th = cvr.abs().quantile(q / 100)
        cv_runs, te_runs = runs_over(cvr, th), runs_over(ter, th)
        k = max([L for *_, L in cv_runs], default=0) + 1
        tab.append({"분위수": q, "기준|잔차|": th, "CV 초과행": sum(L for *_, L in cv_runs), "CV 최장연속": k - 1, "k": k,
                    "시험 초과행": sum(L for *_, L in te_runs), "시험 경보(연속>=k)": [x for x in te_runs if x[2] >= k]})
        if q == Q_MAIN:
            TH[plan], ALARM[plan] = th, [x for x in te_runs if x[2] >= k]
            singles = ter.index[ter.abs() > th].tolist()
    print(pd.DataFrame(tab).to_string(index=False, float_format=F4))
    print("본 기준(%.1f%%): |잔차| > %.4f, 시험 경보 %d건, 단발 초과 행 %s" % (Q_MAIN, TH[plan], len(ALARM[plan]), singles))
    show = sorted(set(singles) | {r for a_, b_, _ in ALARM[plan] for r in range(a_, b_ + 1)})
    for r in show:
        ctx = range(max(r - 2, row[test_m].min()), min(r + 2, row[test_m].max()) + 1)
        t = pd.DataFrame({"공정": mp[ctx], "Z접근": z_app[ctx], "S_ActualVelocity": df.loc[ctx, "S_ActualVelocity"],
                          "Z_ActualPosition": df.loc[ctx, "Z_ActualPosition"], "실제전류": y_all[ctx], "예측": PRED[s][ctx],
                          "잔차": ter[ctx], "초과": ter[ctx].abs() > TH[plan]})
        print("\n  걸린 행 %d (Z 접근: %s) 앞뒤 2행 원신호:" % (r, bool(z_app[r])))
        print(t.to_string(float_format=F4))

# #####################################################################
title("9. 보고서 보강 (모델·선택은 그대로, 추가 확인만)")
# #####################################################################
yy = y_all[in_scope]  # 정속 범위 (학습+시험+end 일부)
ma3 = y_all.rolling(3).mean()  # 3행 이동평균 (현재 + 앞 2행)


def slope_se(x, y):
    """단변량 최소제곱 기울기와 표준오차 (행이 독립이라는 가정)"""
    x, y = np.asarray(x, float), np.asarray(y, float)
    b, a = np.polyfit(x, y, 1)
    r = y - (a + b * x)
    return b, np.sqrt((r @ r) / (len(x) - 2) / ((x - x.mean()) ** 2).sum()), len(x)


def nw_se(r, L):
    """Newey-West 표준오차 (Bartlett 가중, lag L까지)"""
    e = (r - r.mean()).to_numpy()
    n = len(e)
    v = e @ e / n + 2 * sum((1 - k / (L + 1)) * (e[k:] @ e[:-k]) / n for k in range(1, L + 1))
    return np.sqrt(v / n)


def block_se(r, b):
    """연속 b행 블록 평균들의 표준편차 / sqrt(블록 수) (끝에 남는 행은 버림)"""
    m = r.to_numpy()[: len(r) // b * b].reshape(-1, b).mean(axis=1)
    return m.std(ddof=1) / np.sqrt(len(m)), len(m)


print("[9-1] 정상 가공 행 vs Repositioning 행 S 전류 (정속 범위)")
g_cut, g_rep = in_scope & clean, in_scope & (mp == "Repositioning")
d = y_all[g_cut].mean() - y_all[g_rep].mean()
sd1, sd3 = y_all[g_cut].std(), ma3[g_cut].std()
print("  정상 가공 n=%d 평균 %.4f / Repositioning n=%d 평균 %.4f / 차 %.4f" % (g_cut.sum(), y_all[g_cut].mean(), g_rep.sum(), y_all[g_rep].mean(), d))
print("  정상 가공 행 단위 표준편차 %.4f (차/표준편차 = %.3f) / 3행 이동평균 후 표준편차 %.4f (차/표준편차 = %.3f)" % (sd1, d / sd1, sd3, d / sd3))
print("  3행 이동평균 평균 차: 정상 가공 %.4f vs Repositioning %.4f" % (ma3[g_cut].mean(), ma3[g_rep].mean()))

print("\n[9-2] S_ActualVelocity -> S 전류 단변량 기울기 (정속 범위, 표준오차는 행 독립 가정)")
sl = []
for nm, m in [("정상 가공", g_cut), ("Repositioning", g_rep), ("Repositioning + Z 접근", in_scope & ((mp == "Repositioning") | z_app)),
              ("학습 구간 전체(B안 단변량과 같은 범위)", train_m)]:
    b, se, n = slope_se(df.loc[m, "S_ActualVelocity"], y_all[m])
    sl.append({"구간": nm, "n": n, "기울기(전류/속도 1)": b, "표준오차": se, "속도 0.1당 전류": b * 0.1,
               "속도 값 종류": df.loc[m, "S_ActualVelocity"].nunique()})
print(pd.DataFrame(sl).to_string(index=False, float_format=F4))

print("\n[9-3] B안(S속도 단변량) 시험 잔차 평균과 자기상관 반영 표준오차")
rb = RES["B"]
se_rows = []
for nm, r in [("Layer3 Up", rb[mp[rb.index] == "Layer 3 Up"]), ("Layer3 Down", rb[mp[rb.index] == "Layer 3 Down"]), ("시험 전체", rb)]:
    assert (np.diff(r.index) == 1).all()  # 블록 평균은 연속 행이어야 한다
    row_ = {"구간": nm, "n": len(r), "잔차 평균": r.mean(), "단순 SE": r.std() / np.sqrt(len(r))}
    for L in (3, 6):
        row_[f"NW SE(lag{L})"] = nw_se(r, L)
    for b in (3, 6):
        row_[f"블록{b} SE"], _ = block_se(r, b)
    row_["평균/최대SE"] = r.mean() / max(v for k, v in row_.items() if "SE" in k)
    se_rows.append(row_)
print(pd.DataFrame(se_rows).to_string(index=False, float_format=F4))

print("\n[9-4] 속도 기록 단위 영향")
uni = LinearRegression().fit(X_all.loc[train_m, ["S_ActualVelocity"]], y_tr)
step = abs(uni.coef_[0]) * 0.1
up_mean = rb[mp[rb.index] == "Layer 3 Up"].mean()
print("  B안 단변량: 속도 0.1(기록 한 칸)당 예측 차 %.4f / Layer3 Up 잔차 평균 %.4f = 한 칸의 %.3f배 (약 1/%.1f)"
      % (step, up_mean, up_mean / step, step / up_mean))
vd = pd.DataFrame({nm: df.loc[m, "S_ActualVelocity"].value_counts(normalize=True)
                   for nm, m in [("학습", train_m), ("시험", test_m), ("Layer3 Up", test_m & (mp == "Layer 3 Up")),
                                 ("Layer3 Down", test_m & (mp == "Layer 3 Down"))]}).fillna(0).sort_index()
print("  S_ActualVelocity 값 비율:")
print(vd.to_string(float_format=lambda v: "%.3f" % v))
print("  구간별 평균 속도:", {nm: round(float(df.loc[m, "S_ActualVelocity"].mean()), 4) for nm, m in
                       [("학습", train_m), ("Layer3 Up", test_m & (mp == "Layer 3 Up")), ("Layer3 Down", test_m & (mp == "Layer 3 Down"))]})

print("\n[9-5] 3행 이동평균(현재 + 앞 2행) 목표·입력으로 A안 맛보기 - 같은 분할, 한 번만")
# 정속 범위 안에서만 이동평균 (과도 행이 창에 안 섞이게). 앞쪽 2행은 NaN이라 뺀다. 앞 행만 쓰니 미래 정보는 안 들어간다.
sm_X = X_all.loc[in_scope, FEATS_A].rolling(3).mean()
sm_y = y_all[in_scope].rolling(3).mean()
ok = sm_y.notna() & sm_X.notna().all(axis=1)
tr_s = ok & train_m[ok.index]
te_s = ok & test_m[ok.index]
Xs_tr, ys_tr, Xs_te, ys_te = sm_X[tr_s], sm_y[tr_s], sm_X[te_s], sm_y[te_s]
d_, leaf_ = CHOSEN["A"]["rf"]
sm_rows, sm_fold = [], {}
for nm, make in [("기준선: 학습 평균", lambda: DummyRegressor(strategy="mean")), (f"A안 RF(depth={d_}, leaf={leaf_})", rf(d_, leaf_))]:
    f_ = []
    for tr_i, va_i in tss.split(Xs_tr):
        m = make().fit(Xs_tr.iloc[tr_i], ys_tr.iloc[tr_i])
        f_.append(mean_absolute_error(ys_tr.iloc[va_i], m.predict(Xs_tr.iloc[va_i])))
    sm_fold[nm] = np.array(f_)
    m = make().fit(Xs_tr, ys_tr)
    sm_rows.append({"모델": nm, "CV_MAE": np.mean(f_), "CV_MAE겹편차": np.std(f_, ddof=1), **score(ys_te, m.predict(Xs_te))})
print("  학습 %d행 / 시험 %d행, 이동평균 목표의 표준편차: 학습 %.4f, 시험 %.4f" % (len(ys_tr), len(ys_te), ys_tr.std(), ys_te.std()))
print(pd.DataFrame(sm_rows).rename(columns={"MAE": "시험MAE", "RMSE": "시험RMSE", "R2": "시험R2"}).to_string(index=False, float_format=F4))
dd = sm_fold["기준선: 학습 평균"] - sm_fold[f"A안 RF(depth={d_}, leaf={leaf_})"]
print("  겹별 쌍대 차(기준선 - RF): %.4f ± 표준오차 %.4f / 겹별: %s" % (dd.mean(), dd.std(ddof=1) / np.sqrt(len(dd)), np.round(dd, 4).tolist()))
print("  ※ 이동평균 목표라 MAE는 §5·§6 숫자와 단위는 같지만 직접 비교하면 안 된다(흔들림이 줄어든 목표)")

# #####################################################################
# 그림 (A안 / B안 구분)
# #####################################################################
cmap = {"Repositioning": "#17becf", "Layer 1 Up": "#2ca02c", "Layer 1 Down": "#98df8a", "Layer 2 Up": "#9467bd",
        "Layer 2 Down": "#c5b0d5", "Layer 3 Up": "#8c564b", "Layer 3 Down": "#c49c94"}
BG_ALPHA = 0.3
XLAB = "행 번호 (파일 순서, 시간 간격 미상)"
seg_id = mp.ne(mp.shift()).cumsum()
PLAN_NAME = {"A": "A안 운전 조건 모델(본)", "B": "B안 구동계 점검 모델(참고, 공정 부하 이상은 못 잡음)"}


def shade(ax, rows_, legend=True):
    """rows_ 안의 공정 구간을 배경색으로 칠하기 (eda.py 의 shade 와 같은 방식)"""
    s = df.loc[rows_].assign(seg=seg_id[rows_], r=rows_).groupby("seg").agg(p=("Machining_Process", "first"), a=("r", "min"), b=("r", "max"))
    for _, r in s.iterrows():
        ax.axvspan(r["a"] - 0.5, r["b"] + 0.5, color=cmap.get(r["p"], "#cccccc"), alpha=BG_ALPHA, lw=0, zorder=0)
    if not legend:
        return
    present = [p for p in cmap if p in set(s["p"])]
    hs = [plt.Rectangle((0, 0), 1, 1, color=cmap[p], alpha=BG_ALPHA) for p in present]
    leg = ax.get_legend()
    if leg is not None:
        ax.add_artist(leg).set_clip_on(False)  # add_artist 는 축 안으로 잘라내서 끈다
    ax.legend(hs, present, title="배경 = 공정 구간", loc="upper left", bbox_to_anchor=(1.01, 0.45), fontsize=8, title_fontsize=8)


all_rows = row[train_m | test_m]
yl = y_all[all_rows]

# 1) 실제 vs 예측 (시간축): 학습 = CV 검증 예측(점선), 시험 = 최종 예측(실선)
fig, axs = plt.subplots(2, 1, figsize=(14, 8), sharex=True)
for ax, plan in zip(axs, PLANS):
    s = MODEL[plan]
    ax.plot(all_rows, yl, color="k", lw=0.7, label="실제")
    ax.plot(OOF[s].index, OOF[s], color="tab:red", lw=0.8, ls="--", alpha=0.5, label="빨강 = 학습형 후보 " + s.replace(plan + "안 ", "") + " (학습 CV 검증 예측)")
    ax.plot(PRED[s].index, PRED[s], color="tab:red", lw=0.8, alpha=0.5, label="빨강 = 학습형 후보 (시험 예측)")
    ax.plot(PRED[SIMPLE[plan]].index, PRED[SIMPLE[plan]], color="dimgray", lw=1.2, alpha=0.85, zorder=5,
            label="회색 = " + ("최종 선택 " if SEL[plan] == SIMPLE[plan] else "단순 기준선 ") + SIMPLE[plan] + " (시험 예측)")
    ax.axvline(l3_start - 0.5, color="k", ls=":", lw=1)
    ax.set_ylim(yl.min() - 3, yl.max() + 3)
    ax.set_ylabel("S_CurrentFeedback (단위 미상)")
    ax.set_title(f"{PLAN_NAME[plan]} (최종 선택: {SEL[plan]})")
    ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1), fontsize=8)
    shade(ax, all_rows)
for ax in axs:
    ax.text(l3_start, ax.get_ylim()[1], "← 학습 | 시험 →", va="top", ha="center", fontsize=9, bbox=dict(fc="white", lw=0))
axs[-1].set_xlabel(XLAB)
fig.suptitle("실제 vs 예측 스핀들 전류 (정속 행만, 학습 Layer1·2 / 시험 Layer3)")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "01_실제_vs_예측_시간축.png"), dpi=120, bbox_inches="tight")
plt.close(fig)

# 2) 시험 구간 잔차 (시간축, 공정 배경, 분위수 기준, 연속 경보)
fig, axs = plt.subplots(2, 1, figsize=(14, 8), sharex=True)
for ax, plan in zip(axs, PLANS):
    r = RES[plan]
    hit = r.abs() > TH[plan]
    ax.plot(r.index, r, color="k", lw=0.7, label="잔차 = 실제 - 예측")
    ax.scatter(r.index[hit], r[hit], color="red", s=18, zorder=3, label=f"단발 초과 ({hit.sum()}행)")
    for a_, b_, _ in ALARM[plan]:
        ax.axvspan(a_ - 0.5, b_ + 0.5, color="red", alpha=0.3, zorder=1)
    for t in (TH[plan], -TH[plan]):
        ax.axhline(t, color="red", ls="--", lw=1)
    ax.axhline(0, color="gray", lw=0.6)
    ax.set_ylabel("잔차 (단위 미상)")
    ax.set_title(f"{PLAN_NAME[plan]}, {SEL[plan]}\n기준 |잔차| > {TH[plan]:.2f} (CV {Q_MAIN}% 분위수), 연속 경보 {len(ALARM[plan])}건")
    ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1), fontsize=8)
    shade(ax, row[test_m])
axs[-1].set_xlabel(XLAB)
fig.suptitle("시험 구간(Layer3) 잔차")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "02_시험_잔차_시간축.png"), dpi=120, bbox_inches="tight")
plt.close(fig)

# 3) 순열 중요도 (L1->L2)
fig, axs = plt.subplots(1, 2, figsize=(14, 6))
for ax, plan in zip(axs, PLANS):
    t = PIMP[plan].head(12)[::-1]
    ax.barh(t.index, t["MAE증가_평균"], xerr=t["편차"], color="tab:red" if plan == "A" else "tab:blue")
    ax.axvline(0, color="k", lw=0.6)
    ax.set_title(f"{plan}안 순열 중요도 ({MODEL[plan].replace(plan + '안 ', '')}, 상위 12)", fontsize=10)
    ax.set_xlabel("열을 섞었을 때 L2 검증 MAE 증가 (단위 미상)")
fig.suptitle("순열 중요도: Layer1로 학습, Layer2로 계산 (막대 = 10회 평균, 선 = 편차)")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "03_특성중요도.png"), dpi=120, bbox_inches="tight")
plt.close(fig)

# 4) 시험 구간 실제 vs 예측 산점도 (A / B)
fig, axs = plt.subplots(1, 2, figsize=(11, 5), sharex=True, sharey=True)
lim = [y_te.min() - 1, y_te.max() + 1]
for ax, plan in zip(axs, PLANS):
    s = SEL[plan]
    p = PRED[s]
    zz = z_app[y_te.index]
    ax.scatter(y_te[~zz], p[~zz], s=8, alpha=0.6, label="정상 가공 행")
    ax.scatter(y_te[zz], p[zz], s=12, color="orange", label="Z 접근 행")
    ax.plot(lim, lim, "k--", lw=1, label="y = x (완벽 예측)")
    r2 = res_tab.query("모델.str.startswith(@s) and 구간 == '시험 전체'", engine="python")["R2"].iloc[0]
    ax.set_title(f"{plan}안 {s.replace(plan + '안 ', '')}\n시험 R² = {r2:.3f}", fontsize=10)
    ax.set_xlabel("실제 S_CurrentFeedback (단위 미상)")
    ax.legend(fontsize=8)
axs[0].set_ylabel("예측 S_CurrentFeedback (단위 미상)")
fig.suptitle("시험 구간(Layer3) 실제 vs 예측")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "04_시험_실제_vs_예측_산점도.png"), dpi=120, bbox_inches="tight")
plt.close(fig)
print("\n그림 저장:", OUT)
