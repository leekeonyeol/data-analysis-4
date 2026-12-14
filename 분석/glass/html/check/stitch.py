# 768 세로 화면 조각(cdp_cap.mjs의 scroll 작업)을 전체 높이 한 장으로 잇는다. 사용: python stitch.py  (result_extra.json의 tiles 기록을 읽는다)
import json
import shutil
from pathlib import Path
from PIL import Image
chk = Path(__file__).resolve().parent; cap = chk.parent / "cap"; OLD = Path(__import__("sys").argv[1])   # 조각을 옮겨 둘 폴더
for r in json.loads((chk / "result_extra.json").read_text(encoding="utf-8"))["results"]:
    if not r.get("job", "").endswith(" tiles"): continue
    t = json.loads(r["js"]); tiles = [cap / t["out"].replace(".png", f"_{k}.png") for k in range(len(t["tops"]))]
    ims = []
    for p in tiles:
        with Image.open(p) as im: ims.append(im.convert("RGB"))   # 파일을 닫아야 윈도우에서 옮길 수 있다
    sheet = Image.new("RGB", (ims[0].width, t["H"]), "#000")
    for im, top in zip(ims, t["tops"]): sheet.paste(im, (0, int(top)))
    sheet.save(cap / t["out"]); [shutil.move(str(p), str(OLD / p.name)) for p in tiles]   # 조각은 지우지 않고 임시 폴더로 옮긴다
    print(t["out"], sheet.size)
