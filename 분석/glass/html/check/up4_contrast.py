# 글자를 지운 캡처(check/ctr/)에서 글자 상자 안 바탕 픽셀의 상대 휘도를 구해 글자색과의 대비(WCAG)를 낸다. 가장 밝은 픽셀 기준(최저 대비)과 중앙값을 같이 적는다
import json, os, sys
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__))
def lin(c): c /= 255; return c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4
def lum(p): return .2126 * lin(p[0]) + .7152 * lin(p[1]) + .0722 * lin(p[2])
# 글자색(style.css): 눈길 글자 --red, 제목·지금 장 번호 #fff, 전체 장 수 흰 .5(바탕과 섞어 계산). 기준: 눈길 글자·장 번호 4.5, 제목(굵은 큰 글자) 3
TXT = {"eye": ((237, 28, 42), 1, 4.5), "title": ((255, 255, 255), 1, 3), "cur": ((255, 255, 255), 1, 4.5), "tot": ((255, 255, 255), .5, 4.5)}
out, bad = [], 0
for r in json.load(open(os.path.join(D, "result_up4_ctr.json"), encoding="utf-8"))["results"]:
    im = Image.open(os.path.join(D, "ctr4", r["job"])).convert("RGB")
    for k, b in json.loads(r["js"]).items():
        col, a, need = TXT[k]; cs = []
        for p in im.crop(b).getdata():
            t = [col[i] * a + p[i] * (1 - a) for i in range(3)]; lt, lb = lum(t), lum(p); cs.append((max(lt, lb) + .05) / (min(lt, lb) + .05))
        cs.sort(); ok = cs[0] >= need; bad += not ok
        out.append("%s | %s | 상자 %s | 최저 %.2f:1 | 중앙 %.2f:1 | 기준 %s | %s" % (r["job"][:-4], k, b, cs[0], cs[len(cs) // 2], need, "통과" if ok else "미달"))
out.append("미달 %d건" % bad)
open(os.path.join(D, "up4_summary_contrast.txt"), "w", encoding="utf-8").write("\n".join(out) + "\n"); sys.stdout.reconfigure(encoding="utf-8"); print("\n".join(out))
