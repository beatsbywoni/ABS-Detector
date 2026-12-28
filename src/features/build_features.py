#!/usr/bin/env python3
"""D3-D7 — Build the analysis tables from OULAD parquet (BTS stages 1-4).

Stage 1 event detection (E1/E2 + shock magnitude)
Stage 2 context-matched within-student baseline (ordinary, non-post-assessment days)
Stage 3 within-student z standardization (baseline moments only -> no leakage)
Stage 4 composite disengagement + activity composition + per-window outcomes
Stage 5 placebo windows (post non-shock assessments)

Outputs (data_derived/):
  windows.parquet        one row per student x assessment-window (event/placebo)
  recovery_panel.parquet day-by-day relative clicks after shock (for H3)
  survival.parquet       student-level table for H4 (withdrawal)
Reports (results/):
  d4_5_event_counts.md
"""
import argparse
import os
import sys
import numpy as np
import pandas as pd

HERE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "_shared")); sys.path.insert(0, os.path.join(HERE, "_shared"))
import p1lib  # noqa: E402

POST_W = 7          # primary post-event window (days)
POST_W2 = 14
RECOVERY_DAYS = 21
BASELINE_EXCL = 14  # exclude [tma, tma+14] from baseline ("ordinary" days)

PRIOR_ED_ORDER = ["No Formal quals", "Lower Than A Level", "A Level or Equivalent",
                  "HE Qualification", "Post Graduate Qualification"]


def activity_bucket(atype):
    a = str(atype).lower()
    if "forum" in a or "collaborate" in a or "wiki" in a:
        return "forum_social"
    if a in ("homepage", "page", "dataplus", "folder", "repeatactivity",
             "dualpane", "externalquiz", "sharedsubpage"):
        return "admin"
    return "content"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--grading-delay", type=int, default=0)
    ap.add_argument("--sd-threshold", type=float, default=1.0)
    ap.add_argument("--event", choices=["E1", "E2"], default="E1")
    ap.add_argument("--tag", default="")
    args = ap.parse_args()

    derived = os.path.join(HERE, "data_derived")
    results = os.path.join(HERE, "results")
    os.makedirs(results, exist_ok=True)

    def rd(n):
        return pd.read_parquet(os.path.join(derived, f"{n}.parquet"))

    asmt = rd("assessments"); sa = rd("studentAssessment"); si = rd("studentInfo")
    reg = rd("studentRegistration"); vle = rd("vle"); svle = rd("studentVle")

    # ---- activity buckets + daily panel ----
    vle = vle.copy()
    vle["bucket"] = vle["activity_type"].map(activity_bucket)
    site2bucket = dict(zip(vle["id_site"], vle["bucket"]))
    svle = svle.copy()
    svle["bucket"] = svle["id_site"].map(site2bucket).fillna("content")

    key = ["id_student", "code_module", "code_presentation"]
    daily = (svle.groupby(key + ["date"], observed=True)["sum_click"].sum()
             .rename("clicks").reset_index())
    bucket_daily = (svle.groupby(key + ["date", "bucket"], observed=True)["sum_click"]
                    .sum().reset_index())

    # registration trimming
    reg_idx = reg.set_index(key)[["date_registration", "date_unregistration"]]

    # assessments: TMA only. Each TMA belongs to exactly one module-presentation in
    # `assessments`, so attach that presentation directly via id_assessment.
    # (v2 fix, 2026-09-07: the earlier merge on student x module alone duplicated TMAs for
    #  students who took the same module in more than one presentation, 4.1% of pairs.)
    tma = asmt[asmt.assessment_type == "TMA"][["id_assessment", "code_module", "code_presentation", "date", "weight"]]
    sa_t = sa.merge(tma, on="id_assessment", how="inner")
    if (sa_t["code_presentation"].astype(str) == "ALL").all():
        # synthetic corpus: assessments carry no presentation -> fall back to enrolment
        sa_t = sa_t.drop(columns="code_presentation").merge(si[key], on=["id_student", "code_module"], how="inner")
    else:
        sa_t = sa_t.merge(si[key].drop_duplicates(), on=key, how="inner")  # enrolled combos only
    # OULAD missing ('?'-> NaN): need a real score and assessment date to form an event
    sa_t["score"] = pd.to_numeric(sa_t["score"], errors="coerce")
    sa_t["date"] = pd.to_numeric(sa_t["date"], errors="coerce")
    sa_t["date_submitted"] = pd.to_numeric(sa_t["date_submitted"], errors="coerce")
    sa_t = sa_t.dropna(subset=["score", "date"])
    sa_t["date"] = sa_t["date"].astype(int)

    # per student-module: order TMAs, compute within-student prior weighted mean/sd
    sa_t = sa_t.sort_values(key + ["date"])
    windows = []
    recovery = []
    surv = []

    # index daily clicks for fast lookup
    daily_g = {k: g.set_index("date")["clicks"] for k, g in daily.groupby(key, observed=True)}
    bucket_g = {k: g for k, g in bucket_daily.groupby(key, observed=True)}

    si_idx = si.set_index(key)

    for k, g in sa_t.groupby(key, observed=True):
        g = g.sort_values("date").reset_index(drop=True)
        clicks = daily_g.get(k)
        if clicks is None or len(g) < 2:
            continue
        # active window
        rr = reg_idx.loc[k] if k in reg_idx.index else None
        d_reg = float(rr["date_registration"]) if rr is not None and pd.notna(rr["date_registration"]) else -30
        d_unreg = float(rr["date_unregistration"]) if rr is not None and pd.notna(rr["date_unregistration"]) else np.nan
        # trim to unregistration if it is a positive in-course day; else last activity day.
        # (OULAD encodes pre-start unregistration as a negative day -> not a valid end.)
        if not np.isnan(d_unreg) and d_unreg > 0:
            active_end = int(d_unreg)
        elif len(clicks):
            active_end = int(clicks.index.max())
        else:
            continue
        if active_end < 10:
            continue

        # baseline (ordinary days): exclude [tma, tma+BASELINE_EXCL]
        excl = np.zeros(active_end + 2, dtype=bool)
        for d in g["date"]:
            lo, hi = int(d), min(active_end + 1, int(d) + BASELINE_EXCL)
            excl[lo:hi + 1] = True
        all_days = np.arange(0, active_end + 1)
        ord_days = all_days[~excl[:len(all_days)]]
        base_vals = np.array([clicks.get(d, 0.0) for d in ord_days], float)
        if len(base_vals) < 5:
            continue
        b_mean, b_sd = base_vals.mean(), base_vals.std(ddof=1)
        b_sd = b_sd if b_sd > 1e-6 else 1.0
        # baseline latency (typical gap between active days)
        act_days = np.array([d for d in ord_days if clicks.get(d, 0) > 0])
        gaps = np.diff(np.sort(act_days)) if len(act_days) > 2 else np.array([1.0])
        g_mean, g_sd = gaps.mean(), (gaps.std(ddof=1) if len(gaps) > 1 else 1.0)
        g_sd = g_sd if g_sd > 1e-6 else 1.0

        prev = []
        student_shock_mag = 0.0
        post_rel_curve = []  # for recovery slope
        for i, row in g.iterrows():
            score = row["score"]; ad = int(row["date"])
            day0 = ad + args.grading_delay
            if i == 0 or len(prev) == 0:
                prev.append(score); continue
            pm = np.mean(prev); psd = np.std(prev, ddof=1) if len(prev) > 1 else 0.0
            psd_eff = max(psd, 5.0)
            shock_mag = (pm - score) / psd_eff  # SD units, positive = worse
            if args.event == "E2":
                is_event = score < 40
            else:
                is_event = (score <= pm - args.sd_threshold * psd_eff) or (score < 40)
            # window clicks
            w = [clicks.get(day0 + dd, 0.0) for dd in range(POST_W)]
            w2 = [clicks.get(day0 + dd, 0.0) for dd in range(POST_W2)]
            mag_z = (np.mean(w) - b_mean) / b_sd           # negative = disengage
            mag_z2 = (np.mean(w2) - b_mean) / b_sd
            disengage_mag = -mag_z                          # positive = disengage
            # latency: days to first active day >= day0
            lat = np.nan
            for dd in range(0, 21):
                if clicks.get(day0 + dd, 0) > 0:
                    lat = dd; break
            lat = 21.0 if np.isnan(lat) else lat
            lat_z = (lat - g_mean) / g_sd                   # positive = disengage
            composite = np.nanmean([disengage_mag, lat_z])
            # composition proportions in window
            bg = bucket_g.get(k)
            comp = {"content": 0.0, "forum_social": 0.0, "admin": 0.0}
            if bg is not None:
                wm = bg[(bg["date"] >= day0) & (bg["date"] < day0 + POST_W)]
                tot = wm["sum_click"].sum()
                if tot > 0:
                    for b_, s_ in wm.groupby("bucket")["sum_click"].sum().items():
                        comp[b_] = s_ / tot
            # next performance
            next_score = g.loc[i + 1, "score"] if i + 1 < len(g) else np.nan
            next_z = (next_score - pm) / psd_eff if not np.isnan(next_score) else np.nan
            # initiation delay (lead time of NEXT tma submission)
            init_delay = np.nan
            if i + 1 < len(g):
                nd = g.loc[i + 1, "date"]; nsub = g.loc[i + 1, "date_submitted"]
                init_delay = nd - nsub  # lead days; smaller = more procrastination

            si_row = si_idx.loc[k] if k in si_idx.index else None
            windows.append({
                "id_student": k[0], "code_module": k[1], "code_presentation": k[2],
                "assessment_idx": i, "id_assessment": int(row["id_assessment"]),  # v3: the TMA itself, for assessment-level analyses
                "event_day": day0, "score": score,
                "prior_mean": pm, "shock_mag": shock_mag,
                "label": "event" if is_event else "placebo",
                "pos_event": int(score >= pm + args.sd_threshold * psd_eff),
                "is_E2": score < 40,
                "engagement_magnitude_z": mag_z, "engagement_magnitude_z14": mag_z2,
                "disengage_mag": disengage_mag, "latency": lat, "latency_z": lat_z,
                "composite": composite,
                "comp_content": comp["content"], "comp_forum": comp["forum_social"],
                "comp_admin": comp["admin"],
                "next_perf_z": next_z, "init_delay": init_delay,
                "prior_education": si_row["highest_education"] if si_row is not None else None,
                "imd_band": si_row["imd_band"] if si_row is not None else None,
                "num_prev_attempts": si_row["num_of_prev_attempts"] if si_row is not None else 0,
            })
            if is_event:
                student_shock_mag = max(student_shock_mag, shock_mag)
                rel = []
                for dd in range(RECOVERY_DAYS):
                    rc = clicks.get(day0 + dd, 0.0) / b_mean if b_mean > 0 else np.nan
                    rel.append(rc)
                    recovery.append({"id_student": k[0], "code_module": k[1],
                                     "day_offset": dd, "rel_clicks": rc,
                                     "shock_mag": shock_mag})
                post_rel_curve.append(rel)
            prev.append(score)

        # survival row (student x module x pres)
        si_row = si_idx.loc[k] if k in si_idx.index else None
        withdrew = (si_row is not None and si_row["final_result"] == "Withdrawn")
        time_event = active_end if pd.notna(d_unreg) else int(clicks.index.max())
        # recovery slope: slope of mean rel curve over days (flat ~ 0; recovering>0)
        rec_slope = np.nan
        if post_rel_curve:
            arr = np.nanmean(np.array(post_rel_curve), axis=0)
            xx = np.arange(len(arr))
            ok = ~np.isnan(arr)
            if ok.sum() > 3:
                rec_slope = np.polyfit(xx[ok], arr[ok], 1)[0]
        surv.append({
            "id_student": k[0], "code_module": k[1], "code_presentation": k[2],
            "withdrew": int(withdrew), "time": time_event,
            "shock_mag": student_shock_mag, "rec_slope": rec_slope,
            "had_shock": int(student_shock_mag > 0),
            "prior_education": si_row["highest_education"] if si_row is not None else None,
            "num_prev_attempts": si_row["num_of_prev_attempts"] if si_row is not None else 0,
            "imd_band": si_row["imd_band"] if si_row is not None else None,
        })

    W = pd.DataFrame(windows)
    R = pd.DataFrame(recovery)
    S = pd.DataFrame(surv)
    # ordinal covariates + placebo-standardized composite (placebo = zero point,
    # unit = placebo SD; prereg Indices operationalization, mirrors P3 's=1/placebo_sd')
    if len(W):
        W["prior_ed_ord"] = W["prior_education"].map(
            {v: i for i, v in enumerate(PRIOR_ED_ORDER)})
        pl = W[W.label == "placebo"]
        for c in ["disengage_mag", "latency"]:
            m, s = pl[c].mean(), pl[c].std(ddof=1)
            s = s if s > 1e-9 else 1.0
            W[c + "_s"] = (W[c] - m) / s
        W["composite"] = W[["disengage_mag_s", "latency_s"]].mean(axis=1)
    tagp = f"_{args.tag}" if args.tag else ""
    W.to_parquet(os.path.join(derived, f"windows{tagp}.parquet"), index=False)
    R.to_parquet(os.path.join(derived, f"recovery_panel{tagp}.parquet"), index=False)
    S.to_parquet(os.path.join(derived, f"survival{tagp}.parquet"), index=False)

    # event-count report
    rep = ["# D4-5 event / window counts", ""]
    rep.append(f"- config: event={args.event}, sd_threshold={args.sd_threshold}, grading_delay={args.grading_delay}")
    rep.append(f"- windows total: {len(W):,}")
    if len(W):
        vc = W["label"].value_counts()
        rep.append(f"- event windows: {vc.get('event',0):,}")
        rep.append(f"- placebo windows: {vc.get('placebo',0):,}")
        rep.append(f"- unique students with >=1 event: {W[W.label=='event']['id_student'].nunique():,}")
        rep.append(f"- mean composite (event): {W[W.label=='event']['composite'].mean():.4f}")
        rep.append(f"- mean composite (placebo): {W[W.label=='placebo']['composite'].mean():.4f}")
    rep.append(f"- survival rows: {len(S):,}; withdrew: {int(S['withdrew'].sum()) if len(S) else 0}")
    with open(os.path.join(results, f"d4_5_event_counts{tagp}.md"), "w") as f:
        f.write("\n".join(rep) + "\n")
    print("\n".join(rep))
    print("[features done]")


if __name__ == "__main__":
    main()
