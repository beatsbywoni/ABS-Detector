#!/usr/bin/env python3
"""Build a 'Revised Manuscript with Track Changes' .docx from the submitted and the revised manuscript.
Paragraphs are aligned, then compared word by word; differences are written as Word tracked
changes (w:ins / w:del).  Tables are compared row by row as text.
Usage: make_tracked_changes.py old.docx new.docx out.docx "Author Name"
"""
import sys, re, difflib, datetime
from docx import Document
from docx.shared import Pt
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph

old_p, new_p, out_p, author = sys.argv[1:5]
DATE = datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")

def blocks(path):
    d = Document(path); out = []
    for el in d.element.body.iterchildren():
        if el.tag == qn("w:p"):
            t = Paragraph(el, d).text.strip()
            if t: out.append(t)
        elif el.tag == qn("w:tbl"):
            for row in Table(el, d).rows:
                cells = []
                for c in row.cells:
                    if not cells or c.text.strip() != cells[-1]: cells.append(c.text.strip())
                out.append("[table row] " + " | ".join(cells))
    return out

A, B = blocks(old_p), blocks(new_p)
tok = lambda s: re.findall(r"\s+|[^\s]+", s)
doc = Document(); st = doc.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(11)
_id = [0]
def run(p, text, kind=None):
    if not text: return
    r = OxmlElement("w:r")
    t = OxmlElement("w:delText" if kind == "del" else "w:t"); t.set(qn("xml:space"), "preserve"); t.text = text; r.append(t)
    if kind is None: p._p.append(r); return
    _id[0] += 1
    w = OxmlElement("w:" + kind); w.set(qn("w:id"), str(_id[0])); w.set(qn("w:author"), author); w.set(qn("w:date"), DATE)
    w.append(r); p._p.append(w)
def para_diff(a, b):
    p = doc.add_paragraph(); ta, tb = tok(a), tok(b)
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ta, tb, autojunk=False).get_opcodes():
        if op == "equal": run(p, "".join(ta[i1:i2]))
        else:
            run(p, "".join(ta[i1:i2]), "del"); run(p, "".join(tb[j1:j2]), "ins")
def whole(text, kind):
    run(doc.add_paragraph(), text, kind)

note = doc.add_paragraph(); note.add_run("Revised manuscript with tracked changes, compared with the submitted version of PONE-D-26-45358. Tables are shown row by row as text; figures are supplied as separate files.").italic = True
n_eq = n_mod = n_del = n_ins = 0
for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
    if op == "equal":
        for t in A[i1:i2]: run(doc.add_paragraph(), t); n_eq += 1
        continue
    olds, news = list(range(i1, i2)), list(range(j1, j2)); pairs = {}; jmin = j1
    for i in olds:                       # pair in order when the paragraphs are similar enough
        best, bj = 0.0, None
        for j in range(jmin, j2):
            r = difflib.SequenceMatcher(None, A[i], B[j], autojunk=False).quick_ratio()
            if r > 0.55:
                r = difflib.SequenceMatcher(None, A[i].split(), B[j].split(), autojunk=False).ratio()
                if r > best: best, bj = r, j
        if bj is not None and best >= 0.45: pairs[i] = bj; jmin = bj + 1
    j = j1
    for i in olds:
        if i in pairs:
            while j < pairs[i]: whole(B[j], "ins"); n_ins += 1; j += 1
            para_diff(A[i], B[j]); n_mod += 1; j += 1
        else:
            whole(A[i], "del"); n_del += 1
    while j < j2: whole(B[j], "ins"); n_ins += 1; j += 1
doc.save(out_p)
print(f"[tracked] unchanged {n_eq}, modified {n_mod}, deleted {n_del}, inserted {n_ins} paragraphs/rows -> {out_p}")
