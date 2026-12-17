"""Crop a screenshot and draw numbered red boxes. Usage: annotate.py spec.json
spec: {"in":..., "out":..., "crop":[x0,y0,x1,y1], "marks":[[x0,y0,x1,y1], ...]} (coords in full screenshot)"""
import json, sys
from PIL import Image, ImageDraw, ImageFont
spec = json.load(open(sys.argv[1]))
for s in spec:
    im = Image.open(s["in"]).convert("RGB")
    cx, cy = s["crop"][0], s["crop"][1]
    im = im.crop(s["crop"])
    d = ImageDraw.Draw(im)
    f = None
    for path in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "C:/Windows/Fonts/arialbd.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        try: f = ImageFont.truetype(path, 16); break
        except OSError: pass
    f = f or ImageFont.load_default()
    red = (220, 38, 38)
    for i, (x0, y0, x1, y1) in enumerate(s["marks"], 1):
        x0, y0, x1, y1 = x0 - cx - 4, y0 - cy - 4, x1 - cx + 4, y1 - cy + 4
        d.rounded_rectangle([x0, y0, x1, y1], radius=6, outline=red, width=3)
        r = 13; bx, by = max(x0, r), max(y0, r)
        d.ellipse([bx - r, by - r, bx + r, by + r], fill=red)
        d.text((bx, by), str(i), fill="white", font=f, anchor="mm")
    im.save(s["out"], quality=92)
    print("saved", s["out"])
