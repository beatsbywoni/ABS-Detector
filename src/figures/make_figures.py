#!/usr/bin/env python3
"""Figures 1-5 (grayscale-compatible, vector PDF + 600dpi PNG)."""
import os
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DERIVED = os.path.join(HERE, "data_derived")
RESULTS = os.path.join(HERE, "results")
FIG = os.path.join(HERE, "manuscript", "figures")
os.makedirs(FIG, exist_ok=True)
plt.rcParams.update({"font.size": 9})


def save(fig, name):
    fig.savefig(os.path.join(FIG, name + ".pdf"), bbox_inches="tight", pad_inches=0.15)
    fig.savefig(os.path.join(FIG, name + ".png"), dpi=600, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


def main():
    W = pd.read_parquet(os.path.join(DERIVED, "windows.parquet"))
    R = pd.read_parquet(os.path.join(DERIVED, "recovery_panel.parquet"))

    # Fig1 event vs placebo composite (mean +/- 95% CI)
    fig, ax = plt.subplots(figsize=(3.3, 2.6))
    for i, lab in enumerate(["placebo", "event"]):
        x = W[W.label == lab]["composite"].dropna()
        m, se = x.mean(), x.std() / np.sqrt(len(x))
        ax.bar(i, m, yerr=1.96 * se, color=["0.7", "0.3"][i], capsize=4,
               edgecolor="k", width=0.6)
    ax.set_xticks([0, 1]); ax.set_xticklabels(["Comparison\nwindows", "Setback\nwindows"])
    ax.set_ylabel("Disengagement composite\n(comparison-window SD units)")
    ax.axhline(0, color="k", lw=0.6)
    fig.subplots_adjust(left=0.2)
    save(fig, "fig1_event_vs_placebo")

    # Fig 1 (file fig2_recovery_curve): relative daily activity after E1 setbacks and in placebo windows.
    # v3: the placebo curve is added from the window-variant table when it is available.
    prof = R.groupby("day_offset")["rel_clicks"].agg(["mean", "count", "std"])
    prof["se"] = prof["std"] / np.sqrt(prof["count"])
    fig, ax = plt.subplots(figsize=(3.9, 2.8))
    ax.axhline(1.0, color="0.6", ls="--", lw=0.8, label="student's own baseline")
    vp = os.path.join(DERIVED, "windows_variants.parquet")
    if os.path.exists(vp):
        V = pd.read_parquet(vp)
        e1 = (V.score <= V.prior_mean - V.prior_sd.clip(lower=5.0)) | (V.score < 40)
        rel = V.loc[~e1, [f"rel{d}" for d in range(21)]]
        pm, pse = rel.mean().to_numpy(), (rel.std(ddof=1) / np.sqrt(rel.notna().sum())).to_numpy()
        ax.plot(range(21), pm, "-s", color="0.6", ms=2.5, lw=1, label="comparison windows")
        ax.fill_between(range(21), pm - 1.96 * pse, pm + 1.96 * pse, color="0.6", alpha=0.2)
    ax.plot(prof.index, prof["mean"], "-o", color="0.15", ms=3, label="setback windows (E1)")
    ax.fill_between(prof.index, prof["mean"] - 1.96 * prof["se"],
                    prof["mean"] + 1.96 * prof["se"], color="0.15", alpha=0.2)
    ax.set_xlabel("Days since the assessment cut-off date")
    ax.set_ylabel("Relative daily activity\n(daily clicks / baseline mean)")
    ax.legend(frameon=False, fontsize=7)
    fig.subplots_adjust(left=0.2, bottom=0.17)
    save(fig, "fig2_recovery_curve")

    # Fig3 continuous dose-response across the full range of shock magnitude
    dd = W.dropna(subset=["shock_mag", "composite"]).copy()
    lo, hi = dd["shock_mag"].quantile(0.02), dd["shock_mag"].quantile(0.98)
    edges = np.linspace(lo, hi, 10)
    dd["b"] = pd.cut(dd["shock_mag"], edges)
    gm = dd.groupby("b", observed=True)["composite"].agg(["mean", "count", "std"])
    gm["se"] = gm["std"] / np.sqrt(gm["count"])
    centers = [iv.mid for iv in gm.index]
    fig, ax = plt.subplots(figsize=(3.7, 2.7))
    ax.errorbar(centers, gm["mean"], yerr=1.96 * gm["se"], fmt="-o",
                color="0.2", ms=3, capsize=3)
    ax.axhline(0, color="0.6", lw=0.6)
    ax.set_xlabel("Setback magnitude (units of the margin)")
    ax.set_ylabel("Disengagement composite\n(mean of the two z-scores)")
    fig.subplots_adjust(left=0.2, bottom=0.18)
    save(fig, "fig3_dose_response")

    # Fig5 robustness forest. v3: rows labelled in words and grouped by check
    mbp = os.path.join(RESULTS, "m_battery.csv")
    if os.path.exists(mbp):
        mb = pd.read_csv(mbp)
        mb = mb[~mb.H1_g.isna()].set_index("module")
        ci = mb["CI95"].str.extract(r"\[([-0-9.]+),([-0-9.]+)\]").astype(float)
        mb["lo"], mb["hi"] = ci[0], ci[1]
        groups = [
            ("Confirmatory definition (E1)", [("m3_full_bootstrap", "all students (reported estimate)")]),
            ("E1, size of the margin", [("m1_E1_sd0.5_gd0", "0.5 margins below own mean"), ("m1_E1_sd1.5_gd0", "1.5 margins below own mean")]),
            ("E1, window start after the cut-off date", [("m1_E1_sd1.0_gd7", "7 days later"), ("m1_E1_sd1.0_gd14", "14 days later")]),
            ("E1, leaving out one module", [(f"m2_LOO_drop_{m}", f"without module {m}") for m in ["AAA", "BBB", "CCC", "DDD", "EEE", "FFF", "GGG"]]),
            ("E1, by year of presentation", [("m5_cohort_2013", "2013 presentations"), ("m5_cohort_2014", "2014 presentations")]),
            ("Scores well above own mean", [("m6_positive_shock", "one margin or more above own mean")]),
            ("Objective failure (E2)", [("m1_E2_sd1.0_gd0", "score below 40")]),
        ]
        n_rows = sum(len(g[1]) + 1 for g in groups)
        fig, ax = plt.subplots(figsize=(5.4, 0.24 * n_rows + 0.7))
        y, yt, yl, heads = 0, [], [], []
        for title, items in groups:
            yt.append(y); yl.append(title); heads.append(len(yt) - 1); y += 1
            for key, labt in items:
                if key in mb.index:
                    r = mb.loc[key]
                    ax.errorbar(r.H1_g, y, xerr=[[r.H1_g - r.lo], [r.hi - r.H1_g]], fmt="o", color="0.2", ms=3, capsize=2, lw=0.9)
                    yt.append(y); yl.append(labt)
                y += 1
        ax.axvline(0.05, color="0.6", ls="--", lw=0.8); ax.axvline(0, color="k", lw=0.6)
        ax.set_yticks(yt); ax.set_yticklabels(yl, fontsize=6.5); ax.set_ylim(y - 0.4, -0.8)
        for i, t in enumerate(ax.get_yticklabels()):
            if i in heads: t.set_fontweight("bold")
        ax.tick_params(axis="y", length=0)
        ax.set_xlim(-0.05, 0.17)
        ax.set_xlabel("$d_z$, setback minus comparison windows (95% CI)")
        save(fig, "fig5_robustness_forest")

    # Fig4 activity proportions after objective failure (E2) and in placebo windows. v3: drawn from the E2 table
    W2 = pd.read_parquet(os.path.join(DERIVED, "windows_E2.parquet"))
    W2 = W2[W2[["comp_content", "comp_forum", "comp_admin"]].sum(axis=1) > 0]   # windows with at least one click
    buckets = ["comp_content", "comp_forum", "comp_admin"]
    # v3: the same students as the Hotelling test (both kinds of window with at least one click); student means
    P2 = W2.groupby(["id_student", "label"])[buckets].mean().unstack("label").dropna()
    print(f"[fig composition] paired students: {len(P2)}"); print(P2.mean().round(3).to_string())
    fig, ax = plt.subplots(figsize=(3.8, 3.0))
    labs = ["content", "forum and social", "administrative"]
    width = 0.35
    for i, (lab, name) in enumerate([("placebo", "comparison windows"), ("event", "setback windows, objective failure (E2)")]):
        vals = [P2[(b, lab)].mean() for b in buckets]
        ax.bar(np.arange(3) + i * width, vals, width, color=["0.7", "0.3"][i], edgecolor="k", label=name)
    ax.set_xticks(np.arange(3) + width / 2); ax.set_xticklabels(labs)
    ax.set_xlabel("Type of activity")
    ax.set_ylabel("Mean proportion of clicks")
    ax.legend(frameon=False, fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.24), ncol=1)
    fig.subplots_adjust(left=0.18, bottom=0.36)
    save(fig, "fig4_composition")

    print("[figures done] ->", FIG)


if __name__ == "__main__":
    main()
