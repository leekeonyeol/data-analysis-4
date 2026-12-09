# 7장 대조: 파이썬(원본 파일) vs 브라우저 화면 글자(browser_check.json = index.html#7&check=1 의 #check 내용)
# 원본: sim/web/degradation_table.json(예측·경보), eval/html_sensor_progress.csv(센서 11·4), eval/report_b1_progress.csv(70% 차이)
# 실행: python -X utf8 check_ch7.py  → check_ch7.csv, 불일치가 있으면 assert로 멈춤
import csv
import json
import os
from decimal import ROUND_HALF_UP, Decimal

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
deg = json.load(open(os.path.join(ROOT, "sim", "web", "degradation_table.json"), encoding="utf-8"))["subsets"]
sens = {(r["subset"], int(r["progress_pct"])): r for r in csv.DictReader(open(os.path.join(ROOT, "eval", "html_sensor_progress.csv"), encoding="utf-8-sig"))}
b1 = {r["subset"]: float(r["diff(예측-전형)"]) for r in csv.DictReader(open(os.path.join(ROOT, "eval", "report_b1_progress.csv"), encoding="utf-8-sig")) if r["setting"] == "70%"}
br = json.load(open(os.path.join(HERE, "browser_check.json"), encoding="utf-8"))


def f2(v):
    # 브라우저 toFixed와 같은 반올림(이진값 그대로, 정확히 반이면 올림). 파이썬 f"{:.2f}"는 47.625 → 47.62(짝수 쪽)라 다르다
    return str(Decimal(v).quantize(Decimal("0.01"), ROUND_HALF_UP))


def fz(v):
    return ("−" if v < 0 else "") + f2(abs(v))


def expect(q, sr, s):
    e = {"s11": f"{f2(float(sr['sensor_11_raw']))} psia · z {fz(float(sr['sensor_11_z']))}",
         "s4": f"{f2(float(sr['sensor_4_raw']))} °R · z {fz(float(sr['sensor_4_z']))}",
         "noteval": f"{b1[s]:+.1f}"}
    if q["out_of_range"] or q["rul_pred"] is None:
        e.update(pred="—", err="— / —", state="계산 안 함", oorRow=bool(q["out_of_range"]), typ="")
        return e
    over = q["recon_error"] > q["threshold"]
    e.update(pred="125 이상" if q["rul_pred"] >= 125 else f"{q['rul_pred']:.1f}", err=f"{q['recon_error']:.3f} / {q['threshold']:.3f}",
             state="경보" if q["alarm"] else ("주의 · 임계값 초과, 3 cycle 연속 전" if over else "정상"), oorRow=False, typ=f"(전형 수명 기준 {q['rul_typical']})")
    return e


rows, bad = [], 0
for b in br:
    s, p = b["sub"], b["p"]
    q, sr = deg[s]["points"][p], sens[(s, p)]
    assert q["progress_pct"] == p and int(sr["cycle"]) == q["cycle"]  # 두 원본 파일이 같은 진행도·cycle 행인지
    e = expect(q, sr, s)
    ok = all(e[k] == b[k] for k in ("pred", "err", "state", "oorRow", "typ", "s11", "s4")) and f"cycle {q['cycle']}" in b["cyc"] and f"진행도 70%에서 {e['noteval']} cycle" in b["note"]
    bad += not ok
    rows.append({"subset": s, "진행도": p, "cycle": q["cycle"], "python_원값_rul_pred": q["rul_pred"], "python_표시": e["pred"], "browser_표시": b["pred"],
                 "python_전형": e["typ"], "browser_전형": b["typ"], "python_오차/임계값": e["err"], "browser_오차/임계값": b["err"],
                 "python_경보": e["state"], "browser_경보": b["state"], "python_센서11": e["s11"], "browser_센서11": b["s11"],
                 "python_센서4": e["s4"], "browser_센서4": b["s4"], "python_70%차이": e["noteval"], "범위밖_python": e["oorRow"], "범위밖_browser": b["oorRow"], "일치": ok})
with open(os.path.join(HERE, "check_ch7.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
oor = [r for r in rows if r["범위밖_python"]]
print(f"대조 {len(rows)}점(4 subset × 진행도 0~100), 일치 {len(rows) - bad}, 불일치 {bad}; 진행도 표 안 범위 밖 행 {len(oor)}개")
assert len(rows) == 404 and bad == 0
