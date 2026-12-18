"""Build a CS guide .docx from a JSON spec. Usage: build_guide_docx.py spec.json out.docx
Spec: {"title", "meta", "intro", "sections": [{"h": heading, "blocks": [block, ..]}]}
Blocks: {"p"} | {"h2": subheading} | {"bullets": [..]} | {"steps": [..]} (each list restarts at 1)
      | {"img", "caption"} | {"qa": [[q, a], ..]} | {"table": [[header..], [row..], ..]}
      | {"note": text} | {"warning": text}   (shaded one-cell callout)
Inline **bold** is supported in all text."""
import json, sys, os, re, copy
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from PIL import Image
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

GREY = RGBColor(0x5C, 0x5F, 0x62)

def add_runs(par, text):
    for i, part in enumerate(re.split(r"\*\*", text)):
        if part: par.add_run(part).bold = (i % 2 == 1)
    return par

def shade(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), hex_fill)
    tcPr.append(shd)

def new_numbering(doc):
    """Return a fresh numId for the 'List Number' list so each steps block restarts at 1."""
    numbering = doc.part.numbering_part.numbering_definitions._numbering
    style_num = doc.styles["List Number"].element.pPr.numPr.numId.val
    abstract_id = numbering.num_having_numId(style_num).abstractNumId.val
    num = numbering.add_num(abstract_id)
    ov = OxmlElement("w:lvlOverride"); ov.set(qn("w:ilvl"), "0")
    so = OxmlElement("w:startOverride"); so.set(qn("w:val"), "1"); ov.append(so)
    num.append(ov)
    return num.numId

def set_num(par, num_id):
    pPr = par._p.get_or_add_pPr()
    numPr = OxmlElement("w:numPr")
    ilvl = OxmlElement("w:ilvl"); ilvl.set(qn("w:val"), "0")
    nid = OxmlElement("w:numId"); nid.set(qn("w:val"), str(num_id))
    numPr.append(ilvl); numPr.append(nid); pPr.append(numPr)

def add_table(doc, rows):
    t = doc.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Table Grid"
    for r, row in enumerate(rows):
        for c, text in enumerate(row):
            cell = t.cell(r, c); cell.text = ""
            add_runs(cell.paragraphs[0], f"**{text}**" if r == 0 and "**" not in text else text)
            if r == 0: shade(cell, "F1F2F4")
    doc.add_paragraph()

def add_callout(doc, kind, text):
    t = doc.add_table(rows=1, cols=1); t.style = "Table Grid"
    cell = t.cell(0, 0); cell.text = ""
    shade(cell, "EAF4FF" if kind == "note" else "FFF5E0")
    lab = spec.get("labels", {}).get(kind, "Note:" if kind == "note" else "Warning:")
    add_runs(cell.paragraphs[0], f"**{lab}** " + text)
    doc.add_paragraph()

spec = json.load(open(sys.argv[1])); base = os.path.dirname(os.path.abspath(sys.argv[1]))
doc = Document()
doc.styles["Normal"].font.name = "Arial"; doc.styles["Normal"].font.size = Pt(11)
doc.add_heading(spec["title"], 0)
m = doc.add_paragraph(); r = m.add_run(spec["meta"]); r.font.color.rgb = GREY
if spec.get("intro"): add_runs(doc.add_paragraph(), spec["intro"])
for s in spec["sections"]:
    doc.add_heading(s["h"], 1)
    for b in s["blocks"]:
        if "p" in b: add_runs(doc.add_paragraph(), b["p"])
        elif "h2" in b: doc.add_heading(b["h2"], 2)
        elif "bullets" in b:
            for t in b["bullets"]: add_runs(doc.add_paragraph(style="List Bullet"), t)
        elif "steps" in b:
            nid = new_numbering(doc)
            for t in b["steps"]:
                p = doc.add_paragraph(style="List Number"); set_num(p, nid); add_runs(p, t)
        elif "img" in b:
            path = os.path.join(base, b["img"])
            # zoom captures are ~1.5x screen size: show them at screen size, never stretched past the page
            with Image.open(path) as im: w = min(6.2, im.width / 150)
            doc.add_picture(path, width=Inches(w))
            if b.get("caption"):
                c = doc.add_paragraph(); cr = c.add_run(b["caption"]); cr.italic = True; cr.font.color.rgb = GREY
        elif "table" in b: add_table(doc, b["table"])
        elif "note" in b: add_callout(doc, "note", b["note"])
        elif "warning" in b: add_callout(doc, "warning", b["warning"])
        elif "qa" in b:
            for q, a in b["qa"]:
                doc.add_paragraph().add_run(q).bold = True
                add_runs(doc.add_paragraph(), a)
doc.save(sys.argv[2]); print("saved", sys.argv[2])
