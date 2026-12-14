# 5차 확인 반영분(up2) 1280×800 캡처를 한 장으로 모은다(김고와 확인용). 사용: python montage_up.py → cap/up5_00_모음_1280.png
from pathlib import Path
import json
from PIL import Image
cap = Path(__file__).resolve().parent.parent / "cap"
files = [cap / j["out"] for j in json.loads((cap.parent / "check" / "jobs_up5_1280.json").read_text(encoding="utf-8"))["jobs"] if j.get("out")]
cols, w, h = 5, 640, 400
sheet = Image.new("RGB", (cols * w, -(-len(files) // cols) * h), "#222")
for i, p in enumerate(files):
    sheet.paste(Image.open(p).convert("RGB").resize((w - 4, h - 4)), ((i % cols) * w + 2, (i // cols) * h + 2))
sheet.save(cap / "up5_00_모음_1280.png")
print(len(files), "장 →", cap / "up5_00_모음_1280.png")
