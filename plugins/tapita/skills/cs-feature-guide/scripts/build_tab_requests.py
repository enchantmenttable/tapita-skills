"""Turn a guide.json into Google Docs batchUpdate requests that fill one (empty) tab.
Usage: build_tab_requests.py guide.vi.json TAB_ID [img_urls.json] > requests.json
Tables become bullet lists. Images: a public URL from img_urls.json ({"1-x.png": "https://..."}) is inserted,
otherwise a one-line pointer to the first tab. Send the output to Google Docs update_doc as `requests`."""
import json, re, sys

guide = json.load(open(sys.argv[1]))
tab = sys.argv[2]
img_urls = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else {}
L = guide.get("labels", {})
NOTE, WARN, IMG = L.get("note", "Lưu ý:"), L.get("warning", "Cảnh báo:"), L.get("img", "Xem ảnh minh hoạ ở tab English")

def u16(s): return len(s.encode("utf-16-le")) // 2

text, paras, bolds, italics, lists, imgs = "", [], [], [], [], []
pos = 1  # body starts at index 1

def add(line, style=None, bold_all=False, italic=False):
    """Append one paragraph; **x** becomes bold. Returns (start, end) of the paragraph."""
    global text, pos
    plain, spans, i = "", [], 0
    for m in re.finditer(r"\*\*(.+?)\*\*", line):
        plain += line[i:m.start()]
        s = pos + u16(plain); plain += m.group(1); spans.append((s, pos + u16(plain))); i = m.end()
    plain += line[i:]
    start = pos; text += plain + "\n"; pos += u16(plain) + 1
    if style: paras.append((start, pos, style))
    if bold_all: bolds.append((start, pos - 1))
    else: bolds.extend(spans)
    if italic: italics.append((start, pos - 1))
    return start, pos

add(guide["title"], "TITLE")
if guide.get("meta"): add(guide["meta"], italic=True)
if guide.get("intro"): add(guide["intro"])
for sec in guide["sections"]:
    add(sec["h"], "HEADING_1")
    for b in sec["blocks"]:
        if "p" in b: add(b["p"])
        elif "h2" in b: add(b["h2"], "HEADING_2")
        elif "note" in b: add(f"**{NOTE}** {b['note']}")
        elif "warning" in b: add(f"**{WARN}** {b['warning']}")
        elif "img" in b:
            if b["img"] in img_urls: imgs.append(add("")[0])  # empty line, image goes here
            else: add(f"[{IMG}: {b['img']}]", italic=True)
        elif "bullets" in b or "steps" in b or "table" in b:
            if "table" in b:
                head, *rows = b["table"]
                items = ["**" + r[0] + "**: " + "; ".join(f"{h}: {c}" for h, c in zip(head[1:], r[1:])) if len(r) > 2 else f"**{r[0]}**: {r[1]}" for r in rows]
            else:
                items = b.get("bullets") or b.get("steps")
            s = pos
            for it in items: add(it)
            lists.append((s, pos, "NUMBERED_DECIMAL_ALPHA_ROMAN" if "steps" in b else "BULLET_DISC_CIRCLE_SQUARE"))
        elif "qa" in b:
            for q, a in b["qa"]:
                add(q, bold_all=True); add(a)

R = lambda s, e: {"startIndex": s, "endIndex": e, "tabId": tab}
req = [{"insertText": {"location": {"index": 1, "tabId": tab}, "text": text}}]
req += [{"updateParagraphStyle": {"range": R(s, e), "paragraphStyle": {"namedStyleType": st}, "fields": "namedStyleType"}} for s, e, st in paras]
req += [{"updateTextStyle": {"range": R(s, e), "textStyle": {"bold": True}, "fields": "bold"}} for s, e in bolds if e > s]
req += [{"updateTextStyle": {"range": R(s, e), "textStyle": {"italic": True}, "fields": "italic"}} for s, e in italics if e > s]
req += [{"createParagraphBullets": {"range": R(s, e - 1), "bulletPreset": p}} for s, e, p in lists]
# images last, back to front, so earlier indices stay valid
img_list = [b["img"] for sec in guide["sections"] for b in sec["blocks"] if "img" in b and b["img"] in img_urls]
for idx, name in sorted(zip(imgs, img_list), reverse=True):
    req.append({"insertInlineImage": {"location": {"index": idx, "tabId": tab}, "uri": img_urls[name],
                                      "objectSize": {"width": {"magnitude": 440, "unit": "PT"}}}})
json.dump(req, sys.stdout, ensure_ascii=False)
