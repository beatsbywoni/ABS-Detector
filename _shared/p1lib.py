#!/usr/bin/env python3
"""Shared pipeline library for the shadow-trilogy (P1 OULAD Academic Tilt).

Reusable BTS (event -> context-matched baseline -> within-unit z -> composite ->
placebo/permutation validation) utilities, adapted from the P3 chess-tilt code to
the OULAD student-level design. Single-file so every stage imports one module.

All thresholds come from prereg/frozen_config_v1.yaml (never hard-coded twice).
"""
import os
import hashlib
import numpy as np
import pandas as pd
import yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
P1 = os.path.join(ROOT, "p1-academic-tilt")


def load_config(path=None):
    path = path or os.path.join(P1, "prereg", "frozen_config_v1.yaml")
    with open(path) as f:
        return yaml.safe_load(f)


def sha256(path, buf=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(buf), b""):
            h.update(chunk)
    return h.hexdigest()


# ---- BTS stage utilities -------------------------------------------------

def within_unit_z(x, ref_mean, ref_sd):
    """Standardize x using baseline-window moments only (no post-event leakage)."""
    ref_sd = np.where(ref_sd > 1e-9, ref_sd, np.nan)
    return (x - ref_mean) / ref_sd


def unit_diffs(df, unit, value, label_col, event_val, placebo_val):
    """Per-unit (student) mean(event) - mean(placebo) of `value`."""
    ev = df[df[label_col] == event_val].groupby(unit)[value].mean()
    pl = df[df[label_col] == placebo_val].groupby(unit)[value].mean()
    both = ev.index.intersection(pl.index)
    return (ev[both] - pl[both]).dropna()


def cohen_d_paired(D):
    """Standardized effect size for paired within-unit differences."""
    D = np.asarray(D, float)
    sd = D.std(ddof=1)
    return D.mean() / sd if sd > 1e-12 else np.nan


def bootstrap_ci(D, stat=cohen_d_paired, B=2000, seed=20260615, alpha=0.05):
    rng = np.random.default_rng(seed)
    a = np.asarray(D, float)
    n = len(a)
    boots = np.empty(B)
    for b in range(B):
        boots[b] = stat(a[rng.integers(0, n, n)])
    lo, hi = np.percentile(boots, [100 * alpha / 2, 100 * (1 - alpha / 2)])
    return stat(a), lo, hi


def perm_test_within_unit(df, unit, value, label_col, event_val, placebo_val,
                          B=5000, seed=20260615, one_sided="greater"):
    """Within-unit label-shuffle permutation null for mean(event)-mean(placebo).

    Returns (observed_mean_diff, p_value). Sign convention: positive = more
    disengagement (event > placebo on the composite).
    """
    rng = np.random.default_rng(seed)
    sub = df[df[label_col].isin([event_val, placebo_val])][[unit, value, label_col]].copy()
    is_event = (sub[label_col] == event_val).to_numpy()
    vals = sub[value].to_numpy(float)
    units = sub[unit].to_numpy()

    def stat_from_mask(mask):
        ev = pd.Series(vals[mask]).groupby(pd.Series(units[mask])).mean()
        pl = pd.Series(vals[~mask]).groupby(pd.Series(units[~mask])).mean()
        both = ev.index.intersection(pl.index)
        return float((ev[both] - pl[both]).mean())

    obs = stat_from_mask(is_event)
    # shuffle event/placebo labels within each unit
    order = np.argsort(units, kind="stable")
    units_s = units[order]
    mask_s = is_event[order]
    # group boundaries
    _, starts = np.unique(units_s, return_index=True)
    bounds = list(starts) + [len(units_s)]
    count = 0
    for _ in range(B):
        perm = mask_s.copy()
        for i in range(len(bounds) - 1):
            s, e = bounds[i], bounds[i + 1]
            perm[s:e] = rng.permutation(perm[s:e])
        # map back
        pm = np.empty_like(perm)
        pm[order] = perm
        st = stat_from_mask(pm)
        if one_sided == "greater":
            count += st >= obs
        else:
            count += st <= obs
    p = (count + 1) / (B + 1)
    return obs, p


def jonckheere_trend(groups):
    """Jonckheere-Terpstra one-sided (increasing) trend test across ordered groups.

    groups: list of 1D arrays in hypothesized increasing order.
    Returns (JT, z, p_one_sided).
    """
    from itertools import combinations
    k = len(groups)
    U = 0
    for i, j in combinations(range(k), 2):
        gi, gj = groups[i], groups[j]
        # count pairs where gj > gi (+1) ... Mann-Whitney style
        for x in gi:
            U += np.sum(gj > x) + 0.5 * np.sum(gj == x)
    ns = np.array([len(g) for g in groups], float)
    N = ns.sum()
    mean = (N**2 - np.sum(ns**2)) / 4.0
    var = (N**2 * (2 * N + 3) - np.sum(ns**2 * (2 * ns + 3))) / 72.0
    z = (U - mean) / np.sqrt(var) if var > 0 else np.nan
    from scipy.stats import norm
    p = norm.sf(z)
    return U, z, p
