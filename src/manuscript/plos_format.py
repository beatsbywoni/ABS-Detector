#!/usr/bin/env python3
"""Apply PLOS ONE technical-check formatting to a pandoc-built .docx in place:
  (1) double line spacing on body paragraphs,
  (2) continuous line numbers,
  (3) page numbers in the footer,
  (4) Times New Roman 12 pt body font.
These are the items PLOS ONE's in-house check rejects on if missing.

Usage: python3 plos_format.py <manuscript.docx>
"""
import sys
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_LINE_SPACING, WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

path = sys.argv[1]
doc = Document(path)

# (4) base font: Times New Roman 12 pt on Normal
try:
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
except Exception:
    pass

# (1) double line spacing on every top-level body paragraph (tables left single)
for p in doc.paragraphs:
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.DOUBLE

# (2) continuous line numbers + (3) page-number footer, per section
def add_page_field(run):
    b = OxmlElement("w:fldChar"); b.set(qn("w:fldCharType"), "begin")
    i = OxmlElement("w:instrText"); i.set(qn("xml:space"), "preserve"); i.text = " PAGE "
    e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end")
    run._r.append(b); run._r.append(i); run._r.append(e)

for section in doc.sections:
    sectPr = section._sectPr
    # line numbers (insert before <w:cols> per schema order)
    for el in sectPr.findall(qn("w:lnNumType")):
        sectPr.remove(el)
    ln = OxmlElement("w:lnNumType")
    ln.set(qn("w:countBy"), "1")
    ln.set(qn("w:restart"), "continuous")
    ln.set(qn("w:distance"), "360")
    cols = sectPr.find(qn("w:cols"))
    if cols is not None:
        cols.addprevious(ln)
    else:
        sectPr.append(ln)
    # page-number footer
    section.footer.is_linked_to_previous = False
    fp = section.footer.paragraphs[0] if section.footer.paragraphs else section.footer.add_paragraph()
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r in list(fp.runs):
        r._element.getparent().remove(r._element)
    add_page_field(fp.add_run())
    # v3: keep the footer out of the line numbering (it was rendered as a second number beside the page number)
    pPr = fp._p.get_or_add_pPr()
    if pPr.find(qn("w:suppressLineNumbers")) is None:
        pPr.append(OxmlElement("w:suppressLineNumbers"))

doc.save(path)
print("[plos_format] applied: double spacing, continuous line numbers, page numbers, Times New Roman 12")
