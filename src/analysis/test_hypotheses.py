#!/usr/bin/env python3
"""D8-9 — Confirmatory tests H1-H6 + verdict table + journal gate.

Deterministic PASS/FAIL per prereg §5.3 (frozen_config_v1.yaml):
  alpha = .005 (one-sided H1/H2/H4; two-sided H5 composition)
  permutation p < .005; effect floors H1 g>=0.05, H4 HR>=1.2.
"""
import argparse
import os
import sys
import numpy as np
import pandas as pd

HERE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "_shared")); sys.path.insert(0, os.path.join(HERE, "_shared"))
import p1lib  # noqa: E402

ALPHA = 0.005
H1_G = 0.05
H4_HR = 1.2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--B", type=int, default=5000)
    ap.add_argument("--tag", default="")
    args = ap.parse_args()
    derived = os.path.join(HERE, "data_derived")
    results = os.path.join(HERE, "results")
    tagp = f"_{args.tag}" if args.tag else ""
    W = pd.read_parquet(os.path.join(derived, f"windows{tagp}.parquet"))
    R = pd.read_parquet(os.path.join(derived, f"recovery_panel{tagp}.parquet"))
    S = pd.read_parquet(os.path.join(derived, f"survival{tagp}.parquet"))

    verdict = []
    rep = ["# D8-9 — H1-H6 confirmatory tests", ""]

    # ---------- H1 ----------
    D = p1lib.unit_diffs(W, "id_student", "composite", "label", "event", "placebo")
    g, lo, hi = p1lib.bootstrap_ci(D, B=2000)
    obs, p = p1lib.perm_test_within_unit(
        W, "id_student", "composite", "label", "event", "placebo",
        B=args.B, one_sided="greater")
    h1_pass = (p < ALPHA) and (g >= H1_G) and (obs > 0)
    verdict.append(["H1", "post-setback disengagement", f"g={g:.3f} [{lo:.3f},{hi:.3f}]",
                    f"perm p={p:.4f}", "PASS" if h1_pass else "FAIL"])
    rep += [f"## H1  paired g={g:.3f} CI[{lo:.3f},{hi:.3f}]  perm_p={p:.4f}  n_students={len(D)}  -> {'PASS' if h1_pass else 'FAIL'}", ""]

    # ---------- H2 dose-response ----------
    ev = W[W.label == "event"].dropna(subset=["shock_mag", "composite"])
    qs = ev["shock_mag"].quantile([1/3, 2/3]).values
    ev = ev.assign(bin=np.digitize(ev["shock_mag"], qs))
    groups = [ev[ev.bin == b]["composite"].to_numpy() for b in sorted(ev["bin"].unique())]
    means = [float(np.mean(x)) for x in groups]
    JT, z, p2 = p1lib.jonckheere_trend(groups)
    monotone = all(means[i] <= means[i+1] for i in range(len(means)-1))
    h2_pass = (p2 < ALPHA) and (len(means) >= 3) and monotone
    verdict.append(["H2", "dose-response", f"bin means={[round(m,3) for m in means]}",
                    f"JT z={z:.2f} p={p2:.4f}", "PASS" if h2_pass else "FAIL"])
    rep += [f"## H2  dose bin means={[round(m,3) for m in means]}  JT z={z:.2f} p={p2:.4f} monotone={monotone} -> {'PASS' if h2_pass else 'FAIL'}", ""]

    # ---------- H3 recovery ----------
    prof = R.groupby("day_offset")["rel_clicks"].agg(["mean", "count", "std"])
    prof["se"] = prof["std"] / np.sqrt(prof["count"])
    peak_day = int((1 - prof["mean"]).idxmax())
    peak_dip = float(1 - prof.loc[peak_day, "mean"])
    peak_se = float(prof.loc[peak_day, "se"])
    dip_ci_excl0 = (peak_dip - 1.96 * peak_se) > 0
    wk2 = prof.loc[min(14, prof.index.max())]
    recovered = (1 - wk2["mean"]) <= 2 * wk2["se"]  # back within ~CI of baseline
    h3_pass = dip_ci_excl0 and recovered
    # half-life estimate
    rel = prof["mean"].values; xx = prof.index.values
    dip_curve = 1 - rel
    half = np.nan
    if dip_curve[peak_day] > 0:
        thr = dip_curve[peak_day] / 2
        for d in range(peak_day, len(dip_curve)):
            if dip_curve[d] <= thr:
                half = d - peak_day; break
    verdict.append(["H3", "recovery", f"peak dip={peak_dip:.3f}@d{peak_day} half-life={half}",
                    f"dip_CI>0={dip_ci_excl0}", "PASS" if h3_pass else "FAIL"])
    rep += [f"## H3  peak dip={peak_dip:.3f} @ day{peak_day} (SE{peak_se:.3f}); half-life~{half}d; recovered_by_wk2={recovered} -> {'PASS' if h3_pass else 'FAIL'}", ""]

    # ---------- H4 criterion validity (survival) ----------
    h4_pass = False; hr = np.nan; p4 = np.nan
    try:
        from lifelines import CoxPHFitter
        sd = S[S.had_shock == 1].dropna(subset=["rec_slope", "time"]).copy()
        med = sd["rec_slope"].median()
        sd["flat_recovery"] = (sd["rec_slope"] < med).astype(int)
        cph = CoxPHFitter()
        cols = ["time", "withdrew", "flat_recovery", "shock_mag", "num_prev_attempts"]
        cph.fit(sd[cols], duration_col="time", event_col="withdrew")
        hr = float(np.exp(cph.params_["flat_recovery"]))
        p4 = float(cph.summary.loc["flat_recovery", "p"])
        h4_pass = (p4 < ALPHA) and (hr >= H4_HR)
    except Exception as e:
        rep += [f"## H4  ERROR {e}", ""]
    verdict.append(["H4", "flat-recovery->withdrawal", f"HR={hr:.3f}", f"p={p4:.4f}",
                    "PASS" if h4_pass else "FAIL"])
    rep += [f"## H4  HR(flat_recovery)={hr:.3f}  p={p4:.4f} (n={int((S.had_shock==1).sum())}) -> {'PASS' if h4_pass else 'FAIL'}", ""]

    # ---------- H5 decomposition ----------
    Dq = p1lib.unit_diffs(W, "id_student", "disengage_mag", "label", "event", "placebo")
    gq, loq, hiq = p1lib.bootstrap_ci(Dq, B=1500)
    _, pq = p1lib.perm_test_within_unit(W, "id_student", "disengage_mag", "label",
                                        "event", "placebo", B=args.B, one_sided="greater")
    # composition: admin+forum share, event vs placebo (two-sided), within-student
    W["nonhub_share"] = W["comp_forum"] + W["comp_admin"]
    Dc = p1lib.unit_diffs(W, "id_student", "nonhub_share", "label", "event", "placebo")
    from scipy.stats import wilcoxon
    try:
        wstat, pc = wilcoxon(Dc.values)
    except Exception:
        pc = np.nan
    quantity_ok = (pq < ALPHA) and (gq >= H1_G)
    comp_ok = (pc < ALPHA)
    h5_pass = quantity_ok and comp_ok
    verdict.append(["H5", "execution-choice decomp",
                    f"quantity g={gq:.3f} p={pq:.4f}; comp shift p={pc:.4f}",
                    f"q={quantity_ok},c={comp_ok}", "PASS" if h5_pass else "FAIL"])
    rep += [f"## H5  quantity g={gq:.3f} perm_p={pq:.4f}; composition shift p={pc:.4f} -> {'PASS' if h5_pass else 'FAIL'}", ""]

    # ---------- H6 exploratory ----------
    Dser = p1lib.unit_diffs(W, "id_student", "composite", "label", "event", "placebo")
    ped = W.groupby("id_student")["prior_ed_ord"].first()
    j = pd.concat([Dser.rename("diff"), ped.rename("ped")], axis=1).dropna()
    from scipy.stats import spearmanr
    rho, p6 = spearmanr(j["ped"], j["diff"]) if len(j) > 10 else (np.nan, np.nan)
    verdict.append(["H6", "heterogeneity (exploratory)", f"rho(prior_ed,effect)={rho:.3f}",
                    f"p={p6:.4f}", "exploratory"])
    rep += [f"## H6 (exploratory)  Spearman rho(prior_ed, event-placebo diff)={rho:.3f} p={p6:.4f}", ""]

    # ---------- write ----------
    vt = pd.DataFrame(verdict, columns=["hypothesis", "claim", "estimate", "test", "verdict"])
    vt.to_csv(os.path.join(results, f"verdict_table{tagp}.csv"), index=False)
    with open(os.path.join(results, f"d8_9_report{tagp}.md"), "w") as f:
        f.write("\n".join(rep) + "\n\n## Verdict table\n\n")
        f.write(vt.to_markdown(index=False) + "\n")
    print("\n".join(rep))
    print("\n", vt.to_string(index=False))


if __name__ == "__main__":
    main()
