#!/usr/bin/env python3
"""Replace [@key] citations by numbers in order of first appearance and append the reference list."""
import re, sys
sys.path.insert(0, __import__("os").path.dirname(__file__))
from refs import REFS
src, dst = sys.argv[1], sys.argv[2]
t = open(src, encoding="utf-8").read()
order = []
def num(m):
    out = []
    for k in [x.strip().lstrip("@") for x in m.group(1).split(";")]:
        if k not in REFS: raise SystemExit(f"unknown reference key: {k}")
        if k not in order: order.append(k)
        out.append(order.index(k) + 1)
    out.sort(); parts = []; i = 0
    while i < len(out):
        j = i
        while j + 1 < len(out) and out[j + 1] == out[j] + 1: j += 1
        parts.append(f"{out[i]}–{out[j]}" if j - i >= 2 else ",".join(str(x) for x in out[i:j + 1])); i = j + 1
    return "\\[" + ",".join(parts) + "\\]"
t = re.sub(r"\[((?:@[a-z_]+)(?:;\s*@[a-z_]+)*)\]", num, t)
t = t.rstrip() + "\n\n" + "\n".join(f"{i+1}. {REFS[k]}" for i, k in enumerate(order)) + "\n"
unused = [k for k in REFS if k not in order]
open(dst, "w", encoding="utf-8").write(t)
print(f"[refs] {len(order)} cited; unused: {unused}")
