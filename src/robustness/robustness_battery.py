#!/usr/bin/env python3
"""D10 — Robustness battery m1-m6 (prereg §6).

m1 event-definition sweep (E1 vs E2; sd-threshold; grading-delay) -> rerun features
m2 module leave-one-out
m3 bootstrap CI (student resample)  [reported on full set]
m4 within-student permutation null  [reported from H1]
m5 presentation cohort split (2013 vs 2014)
m6 discriminant validity: positive-shock windows vs placebo (expect ~0)

Output: results/m_battery.csv, results/d10_robustness_report.md
"""
import os
import subprocess
import sys
import numpy as np
import pandas as pd

HERE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "_shared")); sys.path.insert(0, os.path.join(HERE, "_shared"))
import p1lib  # noqa: E402

DERIVED = os.path.join(HERE, "data_derived")
RESULTS = os.path.join(HERE, "results")
FEAT = os.path.join(HERE, "src", "features", "build_features.py")


def h1_g(W, mask=None, value="composite", pos=False):
    df = W if mask is None else W[mask]
    if pos:
        ev = df[df.pos_event == 1].groupby("id_student")[value].mean()
        # v3: comparison windows exclude the well-above-mean windows themselves (v2 let the two sets overlap)
        pl = df[(df.label == "placebo") & (df.pos_event != 1)].groupby("id_student")[value].mean()
        both = ev.index.intersection(pl.index)
        D = (ev[both] - pl[both]).dropna()
    else:
        D = p1lib.unit_diffs(df, "id_student", value, "label", "event", "placebo")
    if len(D) < 10:
        return np.nan, np.nan, np.nan, len(D)
    g, lo, hi = p1lib.bootstrap_ci(D, B=800)
    return g, lo, hi, len(D)


def main():
    W = pd.read_parquet(os.path.join(DERIVED, "windows.parquet"))
    rows = []

    # m3 full bootstrap
    g, lo, hi, n = h1_g(W)
    rows.append(["m3_full_bootstrap", "all events", f"{g:.3f}", f"[{lo:.3f},{hi:.3f}]", n])

    # m2 module leave-one-out
    for m in sorted(W.code_module.unique()):
        g, lo, hi, n = h1_g(W, mask=(W.code_module != m))
        rows.append([f"m2_LOO_drop_{m}", "module left out", f"{g:.3f}", f"[{lo:.3f},{hi:.3f}]", n])

    # m5 presentation cohort split (year in code_presentation)
    W["year"] = W.code_presentation.str.extract(r"(\d{4})")
    for y in sorted(W.year.dropna().unique()):
        g, lo, hi, n = h1_g(W, mask=(W.year == y))
        rows.append([f"m5_cohort_{y}", "presentation year", f"{g:.3f}", f"[{lo:.3f},{hi:.3f}]", n])

    # m6 discriminant validity: positive shock windows (expect ~0, CI incl 0)
    g, lo, hi, n = h1_g(W, pos=True)
    disc_ok = (lo <= 0 <= hi) if not np.isnan(lo) else False
    rows.append(["m6_positive_shock", "discriminant (expect~0)", f"{g:.3f}",
                 f"[{lo:.3f},{hi:.3f}] {'OK' if disc_ok else 'FLAG'}", n])

    # m1 event-definition sweep — ALWAYS rebuild on the current dataset
    # (never reuse a stale tagged file: it could be from a different data regime).
    sweeps = [("E2", 1.0, 0), ("E1", 0.5, 0), ("E1", 1.5, 0), ("E1", 1.0, 7), ("E1", 1.0, 14)]
    for ev, sd, gd in sweeps:
        tag = f"sw_{ev}_{sd}_{gd}".replace(".", "")
        wp = os.path.join(DERIVED, f"windows_{tag}.parquet")
        subprocess.run([sys.executable, FEAT, "--event", ev, "--sd-threshold", str(sd),
                        "--grading-delay", str(gd), "--tag", tag],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        Wt = pd.read_parquet(wp)
        g, lo, hi, n = h1_g(Wt)
        rows.append([f"m1_{ev}_sd{sd}_gd{gd}", "event-def sweep", f"{g:.3f}",
                     f"[{lo:.3f},{hi:.3f}]", n])

    mb = pd.DataFrame(rows, columns=["module", "desc", "H1_g", "CI95", "n_students"])
    mb.to_csv(os.path.join(RESULTS, "m_battery.csv"), index=False)
    with open(os.path.join(RESULTS, "d10_robustness_report.md"), "w") as f:
        f.write("# D10 robustness battery (m1-m6)\n\n")
        f.write(mb.to_markdown(index=False) + "\n")
    print(mb.to_string(index=False))
    print("\n[robustness done] -> results/m_battery.csv")


if __name__ == "__main__":
    main()
