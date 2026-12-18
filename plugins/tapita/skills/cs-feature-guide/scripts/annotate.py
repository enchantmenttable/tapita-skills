"""Crop a screenshot and draw numbered red boxes. Usage: annotate.py spec.json
spec: list of {"in":..., "out":"x.png", "marks":[[x0,y0,x1,y1], ...]} plus one of:
  "crop":[x0,y0,x1,y1]    in = a full screenshot; crop and marks in its pixels
  "region":[x0,y0,x1,y1]  in = a zoom capture of that region (sharper); region and marks in the
                          screenshot's coordinate frame, scaled to the zoom image here
Save as .png: JPEG blurs text."""
import json, sys
from PIL import Image, ImageDraw, ImageFont
spec = json.load(open(sys.argv[1]))
for s in spec:
    im = Image.open(s["in"]).convert("RGB")
    if "region" in s:
        cx, cy = s["region"][0], s["region"][1]
        k = im.width / (s["region"][2] - s["region"][0])
    else:
        cx, cy, k = s["crop"][0], s["crop"][1], 1
        im = im.crop(s["crop"])
    d = ImageDraw.Draw(im)
    f = None
    for path in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "C:/Windows/Fonts/arialbd.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        try: f = ImageFont.truetype(path, int(16 * k)); break
        except OSError: pass
    f = f or ImageFont.load_default()
    red = (220, 38, 38)
    for i, (x0, y0, x1, y1) in enumerate(s["marks"], 1):
        x0, y0, x1, y1 = [(v - c) * k for v, c in ((x0, cx), (y0, cy), (x1, cx), (y1, cy))]
        x0, y0, x1, y1 = x0 - 4 * k, y0 - 4 * k, x1 + 4 * k, y1 + 4 * k
        d.rounded_rectangle([x0, y0, x1, y1], radius=int(6 * k), outline=red, width=max(3, int(3 * k)))
        r = int(13 * k); bx, by = max(x0, r), max(y0, r)
        d.ellipse([bx - r, by - r, bx + r, by + r], fill=red)
        d.text((bx, by), str(i), fill="white", font=f, anchor="mm")
    im.save(s["out"], quality=92)
    print("saved", s["out"])
