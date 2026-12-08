"""CNC 실험 25개 비교 탐색 분석(EDA).

실행: python compare.py   (이 파일이 있는 폴더 기준으로 data/ 를 읽고 figs/, experiment_summary.csv 를 만든다)
이 폴더에는 라벨(공구 마모·불량) 파일이 없다. 실험 간 비교만 한다. 모델링 없음.
"""
import os
import hashlib
import itertools

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")
OUT = os.path.join(BASE, "figs")
os.makedirs(OUT, exist_ok=True)

# 한글 글꼴 설정 (안 하면 한글이 □□ 로 깨져요)
for font_name in ("Malgun Gothic", "AppleGothic", "NanumGothic"):
    if font_name in {f.name for f in font_manager.fontManager.ttflist}:
        plt.rcParams["font.family"] = font_name
        break
plt.rcParams["axes.unicode_minus"] = False

EXPS = list(range(1, 26))
BASE_EXPS = list(range(1, 19))  # 19~25는 복사·파생본 ([3]에서 확인)
AXES = ["X", "Y", "Z", "S"]
# 요약표에 넣을 주요 신호 (Z축 전기 신호는 전부 0이라 뺌 — 1단계에서 확인)
KEY_SIGNALS = ["X_CurrentFeedback", "Y_CurrentFeedback", "S_CurrentFeedback",
               "X_OutputPower", "Y_OutputPower", "S_OutputPower", "S_ActualVelocity"]
ELEC_WORDS = ("CurrentFeedback", "DCBusVoltage", "OutputCurrent", "OutputVoltage", "OutputPower")
ROBUST_Z_CUT = 3.5   # Iglewicz & Hoaglin 수정 z-점수 기준
N_PERM = 5000        # 순열 검정 반복 수
STABLE_RHO = 0.5     # "함께 움직인다" 판정: |rho| >= 0.5, 부호 같음, p < 0.05 인 버전이 2개 이상
KO_NAME = {"layer_rows": "가공구간 행 수", "total_rows": "전체 행 수",
           "X_CurrentFeedback": "X 전류피드백", "Y_CurrentFeedback": "Y 전류피드백", "S_CurrentFeedback": "S 전류피드백",
           "X_OutputPower": "X 출력전력", "Y_OutputPower": "Y 출력전력", "S_OutputPower": "S 출력전력",
           "S_ActualVelocity": "S 실제속도", "X_ActualVelocity": "X 실제속도", "Y_ActualVelocity": "Y 실제속도",
           "X_poserr_layer": "X 추종오차", "Y_poserr_layer": "Y 추종오차", "Z_poserr_layer": "Z 추종오차",
           "S_poserr_layer": "S 추종오차"}
COLORS = {3: "tab:blue", 6: "tab:orange", 12: "tab:green", 15: "tab:purple", 20: "tab:red"}


def read_all():
    dfs = {}
    for i in EXPS:
        path = os.path.join(DATA, f"experiment_{i:02d}.csv")
        dfs[i] = pd.read_csv(path)
    return dfs


def md5(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def is_layer(df):
    return df["Machining_Process"].str.startswith("Layer")


def feed_mode(df, layer_only):
    # 50은 모든 공정에 섞여 나오는 값([2-1] 표)이라 빼고 최빈값과 그 점유율(50 제외 행 중)을 구한다
    d = df[is_layer(df)] if layer_only else df
    vc = d.loc[d["M_CURRENT_FEEDRATE"] != 50, "M_CURRENT_FEEDRATE"].value_counts(normalize=True)
    return (int(vc.index[0]), round(vc.iloc[0], 3)) if len(vc) else (50, 1.0)


def z_low_levels(df):
    # Z가 40 아래(가공 깊이)에서 머문 높이 종류 수 (소수 1자리, 20행 이상) — 깎은 층 수의 대략적 흔적
    # 정수 반올림은 31.5·32.5를 둘 다 32로 합쳐(짝수 반올림) 층 수를 줄이므로 쓰지 않는다
    z = df["Z_ActualPosition"]
    vc = z[z < 40].round(1).value_counts()
    return int((vc >= 20).sum())


# ---------------------------------------------------------------- 1. 기본 점검
def step1_basic(dfs):
    print("=" * 70)
    print("[1] 기본 점검")
    total = sum(len(d) for d in dfs.values())
    print(f"  파일 25개, 데이터 행 합계 {total} (헤더 제외)")
    cols = list(dfs[1].columns)
    assert all(list(d.columns) == cols for d in dfs.values()), "헤더가 다른 파일이 있음"
    print(f"  열 {len(cols)}개, 25개 파일 헤더 동일")
    allrows = pd.concat(dfs.values())
    print(f"  결측 셀 합계: {int(allrows.isna().sum().sum())}")
    base = pd.concat([dfs[i] for i in range(1, 19)])
    print("  축별 DCBusVoltage 평균 (exp01~18 전체 행, 단위 미상): "
          + ", ".join(f"{a} {base[f'{a}_DCBusVoltage'].mean():.4f}" for a in ["X", "Y", "Z", "S"]))
    print("  축별 DCBusVoltage 평균 (25개 전체 행, 복사·파생본 포함, 참고용): "
          + ", ".join(f"{a} {allrows[f'{a}_DCBusVoltage'].mean():.4f}" for a in ["X", "Y", "Z", "S"]))
    zero_cols = [c for c in allrows.select_dtypes("number").columns if (allrows[c] == 0).all()]
    print(f"  25개 전체에서 값이 전부 0인 열: {zero_cols}")
    print("  Machining_Process 라벨 빈도(원본 그대로):")
    print(allrows["Machining_Process"].value_counts().to_string().replace("\n", "\n    "))
    return total


# ---------------------------------------------------------------- 2. 실험별 요약표
def step2_summary(dfs):
    print("=" * 70)
    print("[2] 실험별 요약표 (신호 통계는 실험 전체 행 기준, main_feedrate는 Layer 구간 기준)")
    rows = []
    for i, d in dfs.items():
        proc = d["Machining_Process"].replace("end", "End").value_counts(normalize=True)  # end/End 통일
        mf, share = feed_mode(d, layer_only=True)
        mf_all, _ = feed_mode(d, layer_only=False)
        r = {"exp": i, "rows": len(d), "missing_cells": int(d.isna().sum().sum()),
             "main_feedrate": mf, "main_feedrate_share": share, "main_feedrate_allrows": mf_all,
             "feedrates": "/".join(str(v) for v in sorted(d["M_CURRENT_FEEDRATE"].unique())),
             "program_numbers": "/".join(str(v) for v in sorted(d["M_CURRENT_PROGRAM_NUMBER"].unique())),
             "system_inertia": "/".join(str(v) for v in sorted(d["S_SystemInertia"].unique())),
             "n_process": d["Machining_Process"].nunique(),
             "has_layer3_down": "Layer 3 Down" in set(d["Machining_Process"]),
             "seq_max": int(d["M_sequence_number"].max()), "seq_last": int(d["M_sequence_number"].iloc[-1]),
             "z_low_levels": z_low_levels(d),
             "layer_ratio": round(is_layer(d).mean(), 3),
             "process_mix": "; ".join(f"{k}={v:.2f}" for k, v in proc.items())}
        for s in KEY_SIGNALS:
            r[f"{s}_mean"] = d[s].mean()
            r[f"{s}_std"] = d[s].std()
            r[f"{s}_max"] = d[s].max()
        L = d[is_layer(d)]
        for a in AXES:
            err = (d[f"{a}_SetPosition"] - d[f"{a}_ActualPosition"]).abs()
            r[f"{a}_poserr_absmean"] = err.mean()
            r[f"{a}_poserr_absmax"] = err.max()
            r[f"{a}_poserr_layer_absmean"] = (L[f"{a}_SetPosition"] - L[f"{a}_ActualPosition"]).abs().mean()
        rows.append(r)
    summ = pd.DataFrame(rows).set_index("exp")
    show = ["rows", "main_feedrate", "main_feedrate_share", "main_feedrate_allrows", "feedrates", "program_numbers",
            "system_inertia", "n_process", "layer_ratio", "S_OutputPower_mean", "S_CurrentFeedback_mean",
            "X_poserr_layer_absmean"]
    print(summ[show].round(4).to_string())

    print("\n  [2-1] 공정별 FEEDRATE=50 비율 (exp01~18, end->End 통일)")
    allb = pd.concat([dfs[i].assign(exp=i) for i in BASE_EXPS])
    allb["Machining_Process"] = allb["Machining_Process"].replace("end", "End")
    t = allb.groupby("Machining_Process").agg(rows=("M_CURRENT_FEEDRATE", "size"),
                                               feed50_ratio=("M_CURRENT_FEEDRATE", lambda s: (s == 50).mean()))
    print(t.round(3).to_string())

    print("\n  [2-2] 50 말고 FEEDRATE가 여러 값 섞인 실험: 전체 행 기준 vs Layer 구간 기준 최빈값")
    for i in EXPS:
        d = dfs[i]
        non50 = d.loc[d["M_CURRENT_FEEDRATE"] != 50, "M_CURRENT_FEEDRATE"]
        if non50.nunique() > 1:
            L = d[is_layer(d)]
            lv = L.loc[L["M_CURRENT_FEEDRATE"] != 50, "M_CURRENT_FEEDRATE"].value_counts().to_dict()
            changed = "그룹 바뀜" if summ.loc[i, "main_feedrate"] != summ.loc[i, "main_feedrate_allrows"] else "그룹 유지"
            print(f"    exp{i:02d}: 전체 {non50.value_counts().to_dict()} -> {summ.loc[i, 'main_feedrate_allrows']} / "
                  f"Layer {lv} -> {summ.loc[i, 'main_feedrate']} (점유율 {summ.loc[i, 'main_feedrate_share']}) [{changed}]")
    return summ


# ---------------------------------------------------------------- 3. 중복·유사 실험
def step3_duplicates(dfs):
    print("=" * 70)
    print("[3] 중복·유사 실험 판정")
    hashes = {i: md5(os.path.join(DATA, f"experiment_{i:02d}.csv")) for i in EXPS}
    exact = [(a, b) for a, b in itertools.combinations(EXPS, 2) if hashes[a] == hashes[b]]
    print(f"  (a) md5 완전 중복 쌍: {exact}")

    elec = [c for c in dfs[1].columns if c.endswith(ELEC_WORDS)]
    meta = ["S_SystemInertia", "M_CURRENT_PROGRAM_NUMBER", "M_sequence_number", "M_CURRENT_FEEDRATE", "Machining_Process"]
    print(f"  (b) 행 수가 같은 쌍(완전 중복 제외)의 열별 비교 — 전기 신호 {len(elec)}열 + 메타 {len(meta)}열 + 모션 나머지")
    near = []
    for a, b in itertools.combinations(EXPS, 2):
        # 완전 중복 파일(쌍의 뒤쪽)은 원본과 결과가 같아 생략
        if (a, b) in exact or b in {y for _, y in exact} or len(dfs[a]) != len(dfs[b]):
            continue
        x, y = dfs[a], dfs[b]
        same = [c for c in x.columns if (x[c] == y[c]).all()]
        diff = [c for c in x.columns if c not in same]
        n_elec_same = sum(c in same for c in elec)
        print(f"   exp{a:02d} vs exp{b:02d}: 같은 열 {len(same)}/48 (전기 {n_elec_same}/{len(elec)}), "
              f"다른 열 {len(diff)}개, 다른 행 {int((x != y).any(axis=1).sum())}/{len(x)}")
        print(f"      다른 열: {diff}")
        for c in ["X_ActualPosition", "Y_ActualPosition", "Z_ActualPosition", "S_ActualPosition", "S_ActualVelocity"]:
            dd = (x[c] - y[c]).abs()
            print(f"      {c}: |차이| 평균 {dd.mean():.2f}, 최대 {dd.max():.2f}, "
                  f"상관계수 {np.corrcoef(x[c], y[c])[0, 1]:.3f}  (exp{a:02d} 평균 {x[c].mean():.2f} / exp{b:02d} 평균 {y[c].mean():.2f})")
        near.append((a, b, len(same), n_elec_same, diff))

    # (c) 파생본 구조 확인: 뒤쪽 실험의 다른 열 = (앞쪽 실험 + 다른 실험 앞 N행) / 2 인지 01~18 전부 대입해 본다
    print("  (c) 파생 구조 확인: 다른 열이 '(원본 + 01~18 중 한 실험의 앞 N행) / 2' 와 일치하는지 (허용오차 1e-6)")
    seen = set()
    for a, b, _, _, diff in near:
        if b in seen or a > 18:
            continue
        x, y = dfs[a], dfs[b]
        n = len(x)
        for o in BASE_EXPS:
            if o == a or len(dfs[o]) < n:
                continue
            z = dfs[o].iloc[:n].reset_index(drop=True)
            ok = [c for c in diff if np.allclose(y[c].values, (x[c].values + z[c].values) / 2, atol=1e-6)]
            if len(ok) == len(diff):
                print(f"   exp{b:02d} = exp{a:02d}의 전기·메타 열 그대로 + 모션 {len(diff)}열은 (exp{a:02d} + exp{o:02d} 앞 {n}행)/2 -> {len(ok)}/{len(diff)}열 일치")
                seen.add(b)
                break
        else:
            print(f"   exp{b:02d}: 평균 구조 일치하는 실험 없음")
    return exact, near


# ---------------------------------------------------------------- 3-2. 중단 판정 교차 확인
def step3b_completion(dfs, summ):
    print("=" * 70)
    print("[3-2] 중단 판정 교차 확인 (exp01~18)")
    print("  근거 4가지: Layer 3 Down 라벨 / M_sequence_number 최대·마지막 / Z 저점 높이 종류 수 / PROGRAM_NUMBER")
    s = summ.loc[BASE_EXPS]
    runs = {i: int((dfs[i]["Machining_Process"] != dfs[i]["Machining_Process"].shift()).sum()) for i in BASE_EXPS}
    resets = {i: int((dfs[i]["M_sequence_number"].diff() < -50).sum()) for i in BASE_EXPS}
    seq_ref = s.loc[s["has_layer3_down"], "seq_max"].min()
    tier = {}
    for i in BASE_EXPS:
        if s.loc[i, "program_numbers"] != "1":
            tier[i] = "확인 필요"
        elif not s.loc[i, "has_layer3_down"] and s.loc[i, "seq_max"] < seq_ref:
            tier[i] = "중단 의심"
        elif not s.loc[i, "has_layer3_down"]:
            tier[i] = "확인 필요"
        else:
            tier[i] = "완결"
    t = s[["rows", "n_process", "has_layer3_down", "seq_max", "seq_last", "z_low_levels", "program_numbers",
           "main_feedrate"]].copy()
    t["label_runs"] = pd.Series(runs)
    t["seq_drops_gt50"] = pd.Series(resets)
    t["tier"] = pd.Series(tier)
    print(t.to_string())
    print(f"  판정 규칙: PROGRAM_NUMBER가 1 하나가 아니면 '확인 필요'. Layer 3 Down이 없고 seq_max < {seq_ref}"
          f"(Layer 3 Down 있는 실험의 seq_max 최솟값)이면 '중단 의심'. 나머지는 '완결'")
    print("  주의: label_runs = 라벨 종류 수라서 라벨은 연속 구간이다. 반면 sequence 번호는 행 순서대로 늘지 않는다"
          "(seq_drops_gt50 참고). 그래서 seq_last는 근거로 쓰지 않고 seq_max만 쓴다")
    # 04 라벨 누락 가설: 라벨만 빠졌다면 Layer 2·3에 해당하는 큰 sequence 번호나 여러 Z 높이가 보여야 한다
    print(f"  exp04 라벨 누락 가설 확인: seq_max {s.loc[4, 'seq_max']} (exp05 {s.loc[5, 'seq_max']}, 완결 최소 {seq_ref}), "
          f"Z 저점 높이 {s.loc[4, 'z_low_levels']}종 (exp01 {s.loc[1, 'z_low_levels']}종)")
    groups = {k: [i for i in BASE_EXPS if tier[i] == k] for k in ["완결", "중단 의심", "확인 필요"]}
    for k, v in groups.items():
        print(f"    {k}: {v}")
    return tier, groups


# ---------------------------------------------------------------- 4. 조건별 묶음 비교
def per_experiment(dfs, summ):
    sig = KEY_SIGNALS + ["X_ActualVelocity", "Y_ActualVelocity"]
    per = []
    for i in BASE_EXPS:
        d = dfs[i][is_layer(dfs[i])]
        r = {"exp": i, "main_feedrate": summ.loc[i, "main_feedrate"], "layer_rows": len(d),
             "total_rows": summ.loc[i, "rows"]}
        for s in sig:
            r[s] = d[s].mean()
        for a in AXES:
            r[f"{a}_poserr_layer"] = summ.loc[i, f"{a}_poserr_layer_absmean"]
        per.append(r)
    return pd.DataFrame(per).set_index("exp")


def corr_test(feed, vals, seed=0):
    rx, ry = feed.rank().values, vals.rank().values
    if np.std(ry) == 0:
        return np.nan, np.nan, np.nan, np.nan
    rho = np.corrcoef(rx, ry)[0, 1]
    rng = np.random.default_rng(seed)
    perm = np.array([np.corrcoef(rng.permutation(rx), ry)[0, 1] for _ in range(N_PERM)])
    p = (np.sum(np.abs(perm) >= abs(rho) - 1e-12) + 1) / (N_PERM + 1)
    loo = [feed.drop(i).corr(vals.drop(i), method="spearman") for i in feed.index]
    return rho, p, np.nanmin(loo), np.nanmax(loo)


def step4_groups(per, groups):
    print("=" * 70)
    print("[4] 실험 조건(main_feedrate, Layer 기준)으로 묶은 신호 차이")
    print("  단위: 실험 1개 = 표본 1개. 신호·추종오차는 각 실험 Layer* 구간 평균")
    versions = {
        "A 18개 전체": BASE_EXPS,
        "B 중단의심 제외": [i for i in BASE_EXPS if i not in groups["중단 의심"]],
        "C B에서 02까지 제외": groups["완결"],
    }
    metrics = [c for c in per.columns if c != "main_feedrate"]
    for name, idx in versions.items():
        g = per.loc[idx].groupby("main_feedrate")
        print(f"\n  ({name}, n={len(idx)}) 그룹별 실험 번호:")
        for k, v in g.groups.items():
            print(f"    feedrate {k}: n={len(v)} -> {list(v)}")
        print(f"  ({name}) 그룹별 평균 (5개 그룹 모두, 실험 평균들의 평균):")
        tab = g[metrics].mean().T
        tab.loc["n_exp"] = g.size()
        print(tab.round(4).to_string())
    print(f"\n  그룹 내 표준편차 (A 기준, n=1 그룹은 NaN):")
    print(per.groupby("main_feedrate")[metrics].std().round(4).T.to_string())

    print(f"\n  main_feedrate와의 스피어만 상관: 3개 버전 나란히 (순열 {N_PERM}회 양측 p, leave-one-out 최소~최대)")
    print(f"  다중비교: 버전마다 지표 {len(metrics)}개, 전체 {len(metrics) * len(versions)}회 검정 -> "
          f"Bonferroni 기준 p < {0.05 / len(metrics):.4f} (버전 내)")
    rows = []
    for m in metrics:
        r = {"지표": m}
        for name, idx in versions.items():
            k = name[0]
            rho, p, lo, hi = corr_test(per.loc[idx, "main_feedrate"], per.loc[idx, m])
            r[f"{k}_rho"], r[f"{k}_p"], r[f"{k}_loo"] = round(rho, 3), round(p, 4), f"{lo:.2f}~{hi:.2f}"
        rp = [(r[f"{k}_rho"], r[f"{k}_p"]) for k in "ABC"]
        pos = sum(x >= STABLE_RHO and q < 0.05 for x, q in rp)
        neg = sum(x <= -STABLE_RHO and q < 0.05 for x, q in rp)
        r["Bonf통과"] = sum(q < 0.05 / len(metrics) for _, q in rp)
        r["판정"] = "함께 움직임(+)" if pos >= 2 else ("함께 움직임(-)" if neg >= 2 else "불안정")
        rows.append(r)
    res = pd.DataFrame(rows).set_index("지표")
    pd.set_option("display.width", 250)
    print(res.to_string())
    print(f"  판정 규칙: 3개 버전 중 2개 이상에서 |rho| >= {STABLE_RHO}, 부호 같음, 순열 p < 0.05 이면 '함께 움직임'."
          f" Bonf통과 = Bonferroni(p < {0.05 / len(metrics):.4f})를 넘은 버전 수(0~3)")
    return res


# ---------------------------------------------------------------- 5. 이상 실험 후보
def robust_z(s):
    med = s.median()
    mad = (s - med).abs().median()
    if mad == 0:
        return pd.Series(np.nan, index=s.index)
    return 0.6745 * (s - med) / mad


def step5_outliers(per, groups):
    print("=" * 70)
    print("[5] 이상 실험 후보 (feedrate 그룹 효과를 뺀 잔차 기준)")
    feat = per.drop(columns=["main_feedrate"])
    print(f"  특성 {feat.shape[1]}개: {list(feat.columns)}")
    ref = groups["완결"]
    gsize = per.loc[ref].groupby("main_feedrate").size()
    ok_groups = [k for k, n in gsize.items() if n >= 3]
    print(f"  기준 집합 = '완결' 실험 {ref}")
    print(f"  잔차 = 값 − (같은 feedrate의 완결 실험 중앙값). 완결 실험이 3개 이상인 그룹 {ok_groups}만 판정"
          f" (그룹별 완결 수 {gsize.to_dict()})")
    print(f"  수정 z = 0.6745*(잔차 − 기준 잔차 중앙값)/기준 잔차 MAD, |z| > {ROBUST_Z_CUT} 이면 후보."
          f" 중단 의심·확인 필요 실험도 같은 기준값으로 계산해 따로 표시")
    med = per.loc[ref].groupby("main_feedrate")[feat.columns].median()
    judge = [i for i in BASE_EXPS if per.loc[i, "main_feedrate"] in ok_groups]
    resid = pd.DataFrame({i: feat.loc[i] - med.loc[per.loc[i, "main_feedrate"]] for i in judge}).T
    ref_j = [i for i in ref if i in judge]
    rmed = resid.loc[ref_j].median()
    rmad = (resid.loc[ref_j] - rmed).abs().median()
    z = 0.6745 * (resid - rmed) / rmad.replace(0, np.nan)
    z_full = pd.DataFrame(np.nan, index=BASE_EXPS, columns=feat.columns)
    z_full.loc[judge] = z.values
    found = []
    for i in judge:
        for c, v in z.loc[i][z.loc[i].abs() > ROBUST_Z_CUT].items():
            kind = next(k for k, v2 in groups.items() if i in v2)
            found.append((kind, i, int(per.loc[i, "main_feedrate"]), c, round(v, 2), round(feat.loc[i, c], 5),
                          round(med.loc[per.loc[i, "main_feedrate"], c], 5)))
    out = pd.DataFrame(found, columns=["구분", "exp", "feedrate", "특성", "잔차z", "값", "그룹 완결 중앙값"])
    print(out.sort_values(["구분", "exp"]).to_string(index=False) if len(out) else "  후보 없음")
    print(f"  판정 불가(같은 feedrate 완결 실험 3개 미만): {[i for i in BASE_EXPS if i not in judge]}")
    print("  실험별 |잔차z|>기준 특성 개수:")
    print((z_full.abs() > ROBUST_Z_CUT).sum(axis=1)[judge].to_string())
    return z_full, out


# ---------------------------------------------------------------- 6. 그래프
def step6_figs(dfs, summ, per, z_full, exact, groups):
    print("=" * 70)
    print("[6] 그래프 저장")
    copies = {b for _, b in exact}
    derived = {19, 20, 21, 22, 23}

    # 1) 실험별 행 수
    fig, ax = plt.subplots(figsize=(12, 5))
    c = [COLORS.get(summ.loc[i, "main_feedrate"], "gray") for i in EXPS]
    bars = ax.bar([f"{i:02d}" for i in EXPS], summ["rows"], color=c)
    for i, b in zip(EXPS, bars):
        tag = "완전중복" if i in copies else ("파생" if i in derived else "")
        if tag:
            b.set_hatch("//")
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 20, tag, ha="center", fontsize=8)
    for k, col in COLORS.items():
        ax.bar(0, 0, color=col, label=f"feedrate {k}")
    ax.legend(title="main_feedrate\n(Layer 기준, 단위 미상)", loc="upper left", bbox_to_anchor=(1.01, 1))
    ax.set_title("실험별 데이터 행 수와 주 이송속도 (빗금 = 다른 실험의 복사·파생본)")
    ax.set_xlabel("실험 번호")
    ax.set_ylabel("행 수 (개)")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "01_rows_by_experiment.png"), dpi=120)
    plt.close(fig)

    # 2) 공정 구성 비율
    order = ["Starting", "Prep", "Layer 1 Up", "Layer 1 Down", "Repositioning", "Layer 2 Up",
             "Layer 2 Down", "Layer 3 Up", "Layer 3 Down", "End"]
    mix = pd.DataFrame({i: dfs[i]["Machining_Process"].replace("end", "End").value_counts(normalize=True)
                        for i in EXPS}).T.reindex(columns=order).fillna(0)
    fig, ax = plt.subplots(figsize=(12, 5))
    mix.index = [f"{i:02d}" for i in mix.index]
    mix.plot(kind="bar", stacked=True, ax=ax, colormap="tab20", width=0.85)
    ax.set_title("실험별 공정(Machining_Process) 구성 비율")
    ax.set_xlabel("실험 번호")
    ax.set_ylabel("행 비율 (0~1)")
    h, lb = ax.get_legend_handles_labels()
    lb = ["End (01의 'end' 포함)" if x == "End" else x for x in lb]
    ax.legend(h[::-1], lb[::-1], bbox_to_anchor=(1.01, 1), loc="upper left", fontsize=9)  # 위에 쌓인 공정이 범례 위로
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "02_process_mix.png"), dpi=120)
    plt.close(fig)

    # 3) feedrate 그룹별 신호 — 중단 의심은 빈 마커, 확인 필요(02)는 네모
    sigs = ["total_rows", "S_OutputPower", "S_CurrentFeedback", "X_OutputPower"]
    labels = ["실험 행 수 (개)", "S_OutputPower Layer 구간 평균 (단위 미상)",
              "S_CurrentFeedback Layer 구간 평균 (단위 미상)", "X_OutputPower Layer 구간 평균 (단위 미상)"]
    # 겹침 방지(그림 전용, 수치 무관): x는 feedrate 범주 위치(3칸 간격), 그룹 안에서는 y값 순으로 0.4씩 벌리고
    # 번호는 위·아래 번갈아 붙인다
    pos = {k: 3 * n for n, k in enumerate(sorted(COLORS))}
    fig, axs = plt.subplots(2, 2, figsize=(12, 9))
    for ax, s, lab in zip(axs.ravel(), sigs, labels):
        xs, side = {}, {}
        for k, idx in per.groupby("main_feedrate").groups.items():
            for j, i in enumerate(per.loc[idx, s].sort_values().index):
                xs[i] = pos[k] + (j - (len(idx) - 1) / 2) * 0.4
                side[i] = 1 if j % 2 else -1
        for i in per.index:
            col = COLORS[per.loc[i, "main_feedrate"]]
            x, y = xs[i], per.loc[i, s]
            if i in groups["중단 의심"]:
                ax.scatter(x, y, facecolors="none", edgecolors=col, s=50, linewidths=1.6, zorder=4)
            elif i in groups["확인 필요"]:
                ax.scatter(x, y, marker="s", color=col, edgecolors="black", s=50, zorder=3)
            else:
                ax.scatter(x, y, color=col, s=40, zorder=2)
            ax.annotate(f"{i:02d}", (x, y), fontsize=8, xytext=(0, 6 * side[i]), textcoords="offset points",
                        ha="center", va="bottom" if side[i] > 0 else "top")
        ax.set_xlabel("main_feedrate (Layer 기준, 단위 미상, 범주 간격 — 비례 아님)")
        ax.set_ylabel(lab, labelpad=10, fontsize=9)
        ax.set_xticks([pos[k] for k in sorted(COLORS)])
        ax.set_xticklabels([str(k) for k in sorted(COLORS)])
        ax.set_xlim(-1.8, 13.8)
        ax.margins(y=0.12)
    handles = [Line2D([], [], marker="o", ls="", color="gray", label="완결"),
               Line2D([], [], marker="o", ls="", markerfacecolor="none", color="gray", label="중단 의심 (04·05·07·16)"),
               Line2D([], [], marker="s", ls="", color="gray", markeredgecolor="black", label="확인 필요 (02, PROGRAM 0/1/4)")]
    fig.legend(handles=handles, loc="upper right", fontsize=9)
    fig.suptitle("주 이송속도별 실험 비교 (exp01~18, 점 1개 = 실험 1개)")
    fig.subplots_adjust(left=0.09, right=0.98, bottom=0.07, top=0.88, wspace=0.4, hspace=0.3)
    fig.savefig(os.path.join(OUT, "03_feedrate_groups.png"), dpi=120)
    plt.close(fig)

    # 4) 유사 쌍: 전기 신호는 같고 모션만 다름
    fig, axs = plt.subplots(2, 1, figsize=(12, 7), sharex=True)
    for i, col in [(7, "black"), (19, "tab:red"), (22, "tab:blue")]:
        axs[0].plot(dfs[i]["X_ActualPosition"].values, color=col, lw=1, label=f"exp{i:02d}")
        axs[1].plot(dfs[i]["S_CurrentFeedback"].values, color=col, lw=1, label=f"exp{i:02d}",
                    ls="-" if i == 7 else "--")
    axs[0].set_title("exp07·19·22: X축 위치는 서로 다름")
    axs[0].set_ylabel("X_ActualPosition (단위 미상)")
    axs[1].set_title("exp07·19·22: S축 전류 피드백은 세 실험이 완전히 같음 (선이 겹침)")
    axs[1].set_ylabel("S_CurrentFeedback (단위 미상)")
    axs[1].set_xlabel("행 순서 (시간 간격 미상)")
    for ax in axs:
        ax.legend(loc="upper right")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "04_near_duplicate_07_19_22.png"), dpi=120)
    plt.close(fig)

    # 5) 잔차 z 히트맵 (회색 = 판정 불가)
    zz = z_full.astype(float)
    fig, ax = plt.subplots(figsize=(12, 7))
    cmap = plt.get_cmap("coolwarm").copy()
    cmap.set_bad((0, 0, 0, 0))  # 판정 불가 칸은 투명 -> 아래 진회색 빗금이 보이게
    ax.add_patch(Rectangle((-0.5, -0.5), zz.shape[0], zz.shape[1], facecolor="#9E9E9E", hatch="//",
                           edgecolor="white", lw=0, zorder=0))
    im = ax.imshow(np.ma.masked_invalid(zz.T.values.clip(-10, 10)), cmap=cmap, vmin=-10, vmax=10, aspect="auto")
    tag = {i: ("†" if i in groups["중단 의심"] else ("‡" if i in groups["확인 필요"] else "")) for i in zz.index}
    ax.set_xticks(range(len(zz.index)))
    ax.set_xticklabels([f"{i:02d}{tag[i]}" for i in zz.index])
    ax.set_yticks(range(len(zz.columns)))
    ax.set_yticklabels([f"{KO_NAME.get(c, c)} ({c})" for c in zz.columns], fontsize=8)
    for (r, cc), v in np.ndenumerate(zz.T.values):
        if abs(v) > ROBUST_Z_CUT:
            ax.text(cc, r, f"{v:.0f}", ha="center", va="center", fontsize=8,
                    color="white" if abs(v) >= 7 else "black")
    ax.legend(handles=[Patch(facecolor="#9E9E9E", hatch="//", edgecolor="white", label="판정 불가")],
              loc="upper left", bbox_to_anchor=(0, -0.08), fontsize=9)
    fig.colorbar(im, ax=ax, label="잔차 수정 z-점수 (±10에서 자름, 무단위)")
    ax.set_title(f"feedrate 그룹 보정 잔차의 수정 z (기준 = 완결 실험, 숫자 = |z|>{ROBUST_Z_CUT}, 진회색 빗금 = 판정 불가)")
    ax.set_xlabel("실험 번호 (†중단 의심, ‡확인 필요)")
    ax.set_ylabel("특성 (Layer 구간 평균 / 행 수)")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "05_outlier_zscore.png"), dpi=120)
    plt.close(fig)

    for f in sorted(os.listdir(OUT)):
        print("  ", os.path.join(OUT, f))


def main():
    dfs = read_all()
    total = step1_basic(dfs)
    summ = step2_summary(dfs)
    assert summ["rows"].sum() == total and len(summ) == 25  # 자기 점검: 요약표 행 수 합 = 원본 행 수
    exact, near = step3_duplicates(dfs)
    tier, groups = step3b_completion(dfs, summ)
    summ["tier"] = pd.Series(tier).reindex(summ.index).fillna("복사·파생본")
    summ.round(5).to_csv(os.path.join(BASE, "experiment_summary.csv"), encoding="utf-8-sig")
    per = per_experiment(dfs, summ)
    step4_groups(per, groups)
    z_full, _ = step5_outliers(per, groups)
    step6_figs(dfs, summ, per, z_full, exact, groups)


if __name__ == "__main__":
    main()
