# 김따짐 review/04 1·3·4번 숫자 재계산 — html/glass_data.js 의 G_ALARM7·G_TRY7·G_META 만 읽는다(test 정답 파일 안 읽음).
# 실행: python -X utf8 check_alarm7_review04.py ../html/glass_data.js > check_alarm7_review04_output.txt
import json
import sys
from collections import Counter

src = sys.argv[1] if len(sys.argv) > 1 else "../html/glass_data.js"
G = {}
for line in open(src, encoding="utf-8"):
    if line.startswith("window."):
        k, v = line[len("window."):].split("=", 1)
        G[k.strip()] = json.loads(v.strip().rstrip(";"))
A, T7 = G["G_ALARM7"], G["G_TRY7"]
ST = ["정상", "주의", "경고", "위험"]
ci = {c: i for i, c in enumerate(A["cols"])} if "cols" in A else None
rows = A["rows"]
c7 = T7["cols"]
part = {r[c7.index("t")]: r[c7.index("part")] for r in T7["rows"]}
assert [r[0] for r in rows] == [r[c7.index("t")] for r in T7["rows"]] and len(rows) == 235
print("값 파일:", src, "/ 시작 시각 G_META.start =", G["G_META"]["start"])

def nm(s):
    return "값 없음" if s is None else ST[s]

# ---------- 1. 구간별 라인 상태 분포 ----------
print("\n[1] 구간별 라인 상태")
for name, sel in [("fit", lambda p: p == "fit"), ("학습 뒤 평가(val+test)", lambda p: p in ("val", "test")),
                  ("val", lambda p: p == "val"), ("test", lambda p: p == "test"), ("전체", lambda p: True)]:
    rr = [r for r in rows if sel(part[r[0]])]
    c = Counter(r[1] for r in rr)
    nv = len(rr) - c[None]
    print(f"  {name}: 칸 {len(rr)}, 값 있음 {nv}, " + ", ".join(f"{ST[s]} {c[s]}({c[s] / nv:.1%})" for s in range(4)) + f", 값 없음 {c[None]}")
fit = [r for r in rows if part[r[0]] == "fit" and r[1] is not None]
assert len(fit) == 139 and sum(r[1] == 3 for r in fit) == 59

# 독립 가정 기대값: 지점마다 |z| ≤ 1 확률 0.6827(정규), 칸마다 값 있는 지점 수 n → 0.6827^n
P1 = 0.682689
print("\n[1b] 9곳 모두 정상 확률(독립·정규 가정)")
print(f"  0.6827^9 = {P1 ** 9:.4f}")
ns = Counter(r[6] for r in fit)
print("  fit 값 있는 칸의 '값 있는 지점 수' 분포:", dict(sorted(ns.items())))
exp = sum(P1 ** r[6] for r in fit) / len(fit)
print(f"  칸별 0.6827^n 평균(fit 139칸) = {exp:.4f}  → 기대 정상 칸 {exp * len(fit):.1f}")
# 지점별 실제 정상 비율(fit, 10초 평균)과 그 곱(독립 가정, 실제 주변 분포)
po = A["point_order"]
pn = {}
for j, p in enumerate(po):
    st = [r[7][j][2] for r in fit if r[7][j][2] is not None]
    pn[p] = sum(s == 0 for s in st) / len(st)
    print(f"  지점 {p}: fit 값 있는 칸 {len(st)}, 정상 {sum(s == 0 for s in st)} ({pn[p]:.1%}), 위험 {sum(s == 3 for s in st)} ({sum(s == 3 for s in st) / len(st):.1%})")
prod = sum(  # 칸마다 값 있는 지점만 곱
    __import__("math").prod(pn[p] for j, p in enumerate(po) if r[7][j][2] is not None) for r in fit) / len(fit)
print(f"  실제 지점별 정상 비율의 곱(독립 가정) 평균 = {prod:.4f} → 기대 {prod * len(fit):.1f}칸 / 관측 정상 {sum(r[1] == 0 for r in fit)}칸 ({sum(r[1] == 0 for r in fit) / len(fit):.1%})")

# ---------- 2. 시각 ----------
print("\n[2] 슬라이더 t → 판정 값을 잰 구간")
for t in (4680, 4740, 5280, 5400):
    print(f"  t {t}초({t // 60}분) → 측정 {t + 60}~{t + 69}초 = {(t + 60) // 60}:{(t + 60) % 60:02d}~{(t + 69) // 60}:{(t + 69) % 60:02d} (분:초, 시작부터)")
print("  value_rule:", A["value_rule"])

# ---------- 3. 이력 ----------
H = A["history"]["rows"]
print("\n[3] history.rows", len(H), "줄, 첫 줄", H[0])
ch = H[1:]   # 첫 줄 = 시작 상태(from null, 바뀜 아님)
kinds = Counter()
for t, f, to, wp in ch:
    if to is None:
        k = "값 없어짐(→값 없음)"
    elif f is None:
        k = "값 다시 생김(값 없음→)"
    elif to > f:
        k = "나빠짐(등급↑)"
    elif to == 0:
        k = "정상 복귀(→정상)"
    else:
        k = "나아짐(등급↓, 정상 아님)"
    kinds[k] += 1
print("  시작 줄 뺀 상태 변화:", len(ch))
for k, v in kinds.items():
    print(f"    {k}: {v}")
ent = [h for h in ch if h[2] == 3]
print("  위험 진입(→위험) 전체:", len(ent), "/ 그중 값 없음→위험:", sum(h[1] is None for h in ent))
print("    시각(분):", [h[0] // 60 for h in ent])
# 앱 경보음 조건(app.js 401행): 위험이고 직전 표시 상태가 위험 아님(값 없음 포함), 처음 표시 칸 제외 → 한 칸씩 끝까지 끌 때 최대 = 위험 진입 수
print("  등급 크기별 나빠짐:", Counter((h[1], h[2]) for h in ch if h[1] is not None and h[2] is not None and h[2] > h[1]))
print("  정상→위험 바로:", [h[0] // 60 for h in ch if h[1] == 0 and h[2] == 3])
fitch = [h for h in ch if part[h[0]] == "fit"]
print(f"  fit 안 상태 변화 {len(fitch)} (fit 141칸, 이웃 칸 쌍 140) / 학습 뒤 {len(ch) - len(fitch)}")
# 이웃 칸이 다른 비율(전체 234쌍)
pairs = sum(rows[i][1] != rows[i - 1][1] for i in range(1, len(rows)))
assert pairs == len(ch)
print(f"  이웃 칸 234쌍 중 상태가 다른 쌍 {pairs} ({pairs / 234:.1%})")

# ---------- 3b. 자동 재생 4칸 (app.js alSeq 규칙 재현) ----------
need, seq = 0, []
for i, r in enumerate(rows):
    if part[r[0]] == "fit" and need < 4 and r[1] == need:
        seq.append(r[0]); need += 1
print("\n[3b] alSeq 4칸 t:", seq, "→ 분", [t // 60 for t in seq])
assert seq == [4680, 4740, 5280, 5400]
print("  78~90분 칸별 상태:", [(r[0] // 60, nm(r[1])) for r in rows if 4680 <= r[0] <= 5400])
print("  0분~78분 상태 개수:", Counter(nm(r[1]) for r in rows if r[0] < 4680))

# ---------- 1c. fit 안 시간 쏠림 ----------
print("\n[1c] fit 안 시간대별(앞 78칸 t<4680 / 뒤 63칸 4680≤t<8452)")
for name, lo, hi in [("fit 앞 0~77분", 0, 4680), ("fit 뒤 78~140분", 4680, 8452)]:
    rr = [r for r in rows if lo <= r[0] < hi]
    c = Counter(r[1] for r in rr); nv = len(rr) - c[None]
    print(f"  {name}: 칸 {len(rr)}, 값 있음 {nv}, " + ", ".join(f"{ST[s]} {c[s]}({c[s] / nv:.1%})" for s in range(4)) + f", 값 없음 {c[None]}")
print("  fit 정상 칸 시각(분):", [r[0] // 60 for r in fit if r[1] == 0])
# 10초 평균에 1초 σ를 쓰는 점: 1초 값이 서로 독립인 정규 잡음이면 10초 평균의 |z| ≤ 1 확률 = P(|Z| ≤ √10)
from math import erf, sqrt
p10 = erf(sqrt(10) / sqrt(2))
print(f"  [참고] 1초 독립 정규 가정에서 10초 평균 |z|≤1 확률 {p10:.4f}, 9곳 모두 {p10 ** 9:.3f}")
