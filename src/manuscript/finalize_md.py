#!/usr/bin/env python3
"""Typographic pass on the numbered manuscript: d_z as italic d with subscript z, and relative
column widths for the tables (pandoc reads them from the dashes of the separator row)."""
import sys, re
p = sys.argv[1]; t = open(p, encoding="utf-8").read()
head, refs = t.split("## References", 1)
head = head.replace("d_z²", "*d*~z~²").replace("d_z", "*d*~z~")
WIDTHS = {"| Step |": [47, 17, 36], "| Hypothesis |": [27, 31, 26, 16],
          "| Setting (estimate) |": [23, 5, 11, 10, 22, 10, 19]}
out = []; lines = head.split("\n")
for i, l in enumerate(lines):
    if i > 0 and re.fullmatch(r"\|(-+\|)+", l.strip()):
        for k, w in WIDTHS.items():
            if lines[i - 1].startswith(k):
                l = "|" + "|".join("-" * (x * 2) for x in w) + "|"
    out.append(l)
open(p, "w", encoding="utf-8").write("\n".join(out) + "## References" + refs)
print("[finalize] done")
