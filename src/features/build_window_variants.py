#!/usr/bin/env python3
"""Revision (v3) - window table with timing variants, for the supplementary analyses.

Re-creates the windows of build_features.py (v2 logic, unchanged: anchor = assessment
cut-off date, 7-day window, baseline = the enrolment's ordinary days) and adds, for every
window, the same measures under alternative anchors and offsets, the four weeks before the
cut-off date, a log1p variant of the magnitude measure, the 21-day relative-engagement
curve, and enrolment-level registration information.

Output: data_derived/windows_variants.parquet (one row per student x assessment window;
        73,362 rows on OULAD).  Nothing produced by the v2 pipeline is overwritten.
"""
import os
import numpy as np
import pandas as pd

HERE = os.environ.get("P1") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
DER = os.path.join(HERE, "data_derived")
OFF = 40            # array offset so that days before the module start can be indexed
LAT_CAP = 21        # latency is capped at 21 days, as in build_features.py
KEY = ["id_student", "code_module", "code_presentation"]


def rd(name):
    return pd.read_parquet(os.path.join(DER, f"{name}.parquet"))


def seg_mean(arr, lo, hi):
    """Mean daily value of arr over days [lo, hi); days outside the record count as zero."""
    n = hi - lo
    lo2, hi2 = max(lo + OFF, 0), min(hi + OFF, len(arr))
    return (arr[lo2:hi2].sum() if hi2 > lo2 else 0.0) / n


def latency(arr, day0):
    a = arr[max(day0 + OFF, 0):day0 + OFF + LAT_CAP]
    nz = np.flatnonzero(a > 0)
    return float(nz[0]) if len(nz) else float(LAT_CAP)


def main():
    asmt, sa, si, reg, svle = rd("assessments"), rd("studentAssessment"), rd("studentInfo"), rd("studentRegistration"), rd("studentVle")
    daily = svle.groupby(KEY + ["date"], observed=True)["sum_click"].sum().rename("clicks").reset_index()
    dense = {}
    for k, g in daily.groupby(KEY, observed=True):
        d = g["date"].to_numpy()
        arr = np.zeros(max(int(d.max()), 320) + OFF + 120)
        arr[d + OFF] = g["clicks"].to_numpy(float)
        dense[k] = (arr, int(d.max()))

    tma = asmt[asmt.assessment_type == "TMA"][["id_assessment", "code_module", "code_presentation", "date", "weight"]]
    sa_t = sa.merge(tma, on="id_assessment", how="inner").merge(si[KEY].drop_duplicates(), on=KEY, how="inner")
    for c in ["score", "date", "date_submitted", "weight"]:
        sa_t[c] = pd.to_numeric(sa_t[c], errors="coerce")
    sa_t = sa_t.dropna(subset=["score", "date"])
    sa_t["date"] = sa_t["date"].astype(int)
    reg_idx = reg.set_index(KEY)["date_unregistration"]
    si_idx = si.set_index(KEY)[["final_result", "num_of_prev_attempts"]]

    rows = []
    for k, g in sa_t.groupby(KEY, observed=True):
        g = g.sort_values("date").reset_index(drop=True)
        if k not in dense or len(g) < 2:
            continue
        arr, maxd = dense[k]
        d_unreg = reg_idx.get(k, np.nan)
        d_unreg = float(d_unreg) if pd.notna(d_unreg) else np.nan
        active_end = int(d_unreg) if (not np.isnan(d_unreg) and d_unreg > 0) else maxd
        if active_end < 10:
            continue
        if active_end + OFF + 60 > len(arr):
            arr = np.concatenate([arr, np.zeros(active_end + OFF + 60 - len(arr))])
        excl = np.zeros(active_end + 2, bool)
        for d in g["date"]:
            excl[int(d):min(active_end + 1, int(d) + 14) + 1] = True
        all_days = np.arange(0, active_end + 1)
        ord_days = all_days[~excl[:len(all_days)]]
        base = arr[ord_days + OFF]
        if len(base) < 5:
            continue
        b_mean, b_sd = base.mean(), base.std(ddof=1)
        b_sd = b_sd if b_sd > 1e-6 else 1.0
        lbase = np.log1p(base)
        lb_mean, lb_sd = lbase.mean(), lbase.std(ddof=1)
        lb_sd = lb_sd if lb_sd > 1e-6 else 1.0
        larr = np.log1p(arr)
        fr, npa = (si_idx.loc[k, "final_result"], si_idx.loc[k, "num_of_prev_attempts"]) if k in si_idx.index else (None, 0)
        prev, prev_w = [], []
        for i, row in g.iterrows():
            score, ad = row["score"], int(row["date"])
            w_i = row["weight"] if pd.notna(row["weight"]) else 0.0
            if i == 0 or not prev:
                prev.append(score); prev_w.append(w_i); continue
            pm = float(np.mean(prev))
            psd = float(np.std(prev, ddof=1)) if len(prev) > 1 else 0.0
            pw = np.array(prev_w, float)
            pm_w = float(np.average(prev, weights=pw)) if pw.sum() > 0 else pm
            r = dict(id_student=k[0], code_module=k[1], code_presentation=k[2], id_assessment=row["id_assessment"],
                     assessment_idx=i, cutoff_day=ad, score=score, prior_mean=pm, prior_mean_weighted=pm_w,
                     prior_sd=psd, n_prior=len(prev), date_submitted=row["date_submitted"], is_banked=row["is_banked"],
                     date_unregistration=d_unreg, last_click_day=maxd, active_end=active_end, final_result=fr,
                     num_prev_attempts=npa, b_mean=b_mean, b_sd=b_sd)
            for dl in (0, 7, 14, 21, 28):
                r[f"mag_cut{dl}"] = -(seg_mean(arr, ad + dl, ad + dl + 7) - b_mean) / b_sd
                r[f"lat_cut{dl}"] = latency(arr, ad + dl)
                r[f"clicks_cut{dl}"] = seg_mean(arr, ad + dl, ad + dl + 7)
            r["maglog_cut0"] = -(seg_mean(larr, ad, ad + 7) - lb_mean) / lb_sd
            if pd.notna(row["date_submitted"]):
                s = int(row["date_submitted"])
                for dl in (0, 7, 14, 21):
                    r[f"mag_sub{dl}"] = -(seg_mean(arr, s + dl, s + dl + 7) - b_mean) / b_sd
                    r[f"lat_sub{dl}"] = latency(arr, s + dl)
            for wk, (lo, hi) in {4: (-28, -21), 3: (-21, -14), 2: (-14, -7), 1: (-7, 0)}.items():
                r[f"mag_pre{wk}"] = -(seg_mean(arr, ad + lo, ad + hi) - b_mean) / b_sd
                r[f"clicks_pre{wk}"] = seg_mean(arr, ad + lo, ad + hi)
            for dd in range(21):
                r[f"rel{dd}"] = arr[ad + dd + OFF] / b_mean if b_mean > 0 else np.nan
            rows.append(r)
            prev.append(score); prev_w.append(w_i)
    W = pd.DataFrame(rows)
    W.to_parquet(os.path.join(DER, "windows_variants.parquet"), index=False)
    print(f"[window variants] {len(W):,} windows -> data_derived/windows_variants.parquet")


if __name__ == "__main__":
    main()
