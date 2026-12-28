#!/usr/bin/env python3
"""Revision (v3) - supplementary analyses on timing, sensitivity and the pre-specification.

Reads data_derived/windows_variants.parquet (build_window_variants.py) and writes
results/revision_v3/:
  S3_Table_event_time_profile.csv   week-by-week contrast, 4 weeks before to 5 weeks after the cut-off date
  S4_Table_sensitivity.csv          anchor / offset / exclusion / specification sensitivity of the H1 contrast
  timing_and_prespec_checks.md      every number quoted in the manuscript from these analyses
  (figure) manuscript/figures/figS1_event_time_profile.png

None of these analyses was pre-specified.  Seeds are fixed.
"""
import os, sys, warnings
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
warnings.filterwarnings("ignore")
HERE = os.environ.get("P1") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "_shared")); sys.path.insert(0, os.path.join(HERE, "_shared"))
import p1lib  # noqa: E402
DER = os.path.join(HERE, "data_derived")
OUT = os.path.join(HERE, "results", "revision_v3"); os.makedirs(OUT, exist_ok=True)
FIG = os.path.join(HERE, "manuscript", "figures"); os.makedirs(FIG, exist_ok=True)
B = int(os.environ.get("B", 2000))
md = ["# Revision v3 - timing, sensitivity and pre-specification checks\n"]
def w(s=""): md.append(s); print(s)

V = pd.read_parquet(os.path.join(DER, "windows_variants.parquet"))
V["psd_eff"] = V.prior_sd.clip(lower=5.0)
V["E2"] = V.score < 40
V["E1"] = (V.score <= V.prior_mean - V.psd_eff) | V.E2
V["withdrawn"] = V.final_result == "Withdrawn"
V["unreg_after"] = V.date_unregistration - V.cutoff_day
V["late"] = V.date_submitted > V.cutoff_day
V["mp"] = V.code_module + "_" + V.code_presentation

def lab(df, ev):  # event / placebo labels for a definition
    return df.assign(label=np.where(df[ev], "event", "placebo"))
def zpl(df, c):   # standardise to the mean and SD of the placebo windows
    pl = df[df.label == "placebo"][c]
    return (df[c] - pl.mean()) / pl.std(ddof=1)
def pg(df, col):
    D = p1lib.unit_diffs(df, "id_student", col, "label", "event", "placebo")
    g, lo, hi = p1lib.bootstrap_ci(D, B=B)
    return g, lo, hi, len(D)
def h1(df, m="mag_cut0", l="lat_cut0"):
    df = df.copy(); df["m"] = zpl(df, m); df["l"] = zpl(df, l); df["c"] = (df.m + df.l) / 2
    return dict(comp=pg(df, "c"), mag=pg(df, "m"), lat=pg(df, "l"), n_event=int((df.label == "event").sum()))
def fmt(t): return f"{t[0]:.3f} [{t[1]:.3f}, {t[2]:.3f}]"

def twfe(df, y, x="x"):
    """event coefficient with enrolment and assessment fixed effects; student-clustered SE."""
    d = df[["id_student", "mp", "id_assessment", y, x]].dropna().copy()
    d["enr"] = d.groupby(["id_student", "mp"], observed=True).ngroup()
    def dm(v):
        v = v.astype(float).copy()
        for _ in range(200):
            v0 = v
            v = v - v.groupby(d.enr).transform("mean"); v = v - v.groupby(d.id_assessment).transform("mean")
            if np.abs(v - v0).max() < 1e-10: break
        return v
    yy, xx = dm(d[y]), dm(d[x])
    b = (xx * yy).sum() / (xx ** 2).sum(); e = yy - b * xx
    s = (xx * e).groupby(d.id_student).sum(); G = len(s)
    se = np.sqrt(G / (G - 1) * (s ** 2).sum()) / (xx ** 2).sum()
    return b, se, len(d)

# ------------------------------------------------------------------ 0. replication of the reported estimates
w("## 0. Replication of the reported H1 contrasts from the variant table")
E2 = lab(V, "E2"); E1 = lab(V, "E1")
r2, r1 = h1(E2), h1(E1)
w(f"- E2: composite {fmt(r2['comp'])}, magnitude {fmt(r2['mag'])}, latency {fmt(r2['lat'])}; students {r2['comp'][3]:,}; event windows {r2['n_event']:,}")
w(f"- E1: composite {fmt(r1['comp'])}, magnitude {fmt(r1['mag'])}, latency {fmt(r1['lat'])}; students {r1['comp'][3]:,}; event windows {r1['n_event']:,}")
w()

# ------------------------------------------------------------------ 0b. sample flow and descriptive counts
w("## 0b. Sample flow and descriptive counts")
asmt = pd.read_parquet(os.path.join(DER, "assessments.parquet")); sa = pd.read_parquet(os.path.join(DER, "studentAssessment.parquet"))
si = pd.read_parquet(os.path.join(DER, "studentInfo.parquet"))
KEY = ["id_student", "code_module", "code_presentation"]
tma = asmt[asmt.assessment_type == "TMA"][["id_assessment", "code_module", "code_presentation", "date"]]
t = sa.merge(tma, on="id_assessment").merge(si[KEY].drop_duplicates(), on=KEY)
w(f"- students {si.id_student.nunique():,}; enrolments {len(si):,}")
w(f"- enrolments with at least one TMA result: {t.groupby(KEY).ngroups:,} ({len(t):,} results)")
t["score"] = pd.to_numeric(t.score, errors="coerce"); t["date"] = pd.to_numeric(t.date, errors="coerce")
tv = t.dropna(subset=["score", "date"]); gsz = tv.groupby(KEY).size()
w(f"- with at least one TMA result that has a score and a cut-off date: {len(gsz):,} ({len(tv):,} results)")
w(f"- with at least two such results: {(gsz >= 2).sum():,}; with exactly one (no window can be formed): {(gsz == 1).sum():,}")
n_enr = V.groupby(KEY).ngroups
w(f"- analysed (click records, active period of 10 days or more, five or more ordinary days): {n_enr:,} enrolments, {V.id_student.nunique():,} students; excluded at this step: {(gsz >= 2).sum() - n_enr}")
w(f"- TMA results in analysed enrolments: {len(V) + n_enr:,} = {n_enr:,} first TMAs (not classified) + {len(V):,} windows")
w(f"- windows with a score below the student's earlier mean and a pass: {int(((V.score < V.prior_mean) & (V.score >= 40)).sum()):,}; with relative underperformance as defined and a pass: {int(((V.score <= V.prior_mean - V.psd_eff) & (V.score >= 40)).sum()):,}")
w(f"- objective failures with a score above the student's earlier mean: {int((V.E2 & (V.score > V.prior_mean)).sum())}; windows with one earlier TMA: {100*(V.n_prior == 1).mean():.1f}%")
for tag, col in [("E1", "E1"), ("E2", "E2")]:
    e_ = V[V[col]].groupby("id_student")[["clicks_cut0", "lat_cut0"]].mean(); c_ = V[~V[col]].groupby("id_student")[["clicks_cut0", "lat_cut0"]].mean()
    ix = e_.index.intersection(c_.index)
    w(f"- {tag}, students with both kinds of window (n = {len(ix):,}): mean daily clicks {e_.loc[ix].clicks_cut0.mean():.2f} in setback and {c_.loc[ix].clicks_cut0.mean():.2f} in comparison windows; latency {e_.loc[ix].lat_cut0.mean():.2f} and {c_.loc[ix].lat_cut0.mean():.2f} days")
    w(f"    all windows: clicks {V[V[col]].clicks_cut0.mean():.2f} and {V[~V[col]].clicks_cut0.mean():.2f}; latency {V[V[col]].lat_cut0.mean():.2f} and {V[~V[col]].lat_cut0.mean():.2f}")
w()

# ------------------------------------------------------------------ 1. event-time profile (E2)
w("## 1. Week-by-week contrast around the cut-off date (E2)")
E2["x"] = E2.E2.astype(float)
unit = E2[E2.label == "placebo"]["mag_cut0"].std(ddof=1)   # unit of the magnitude component
weeks = [(-4, "mag_pre4", "clicks_pre4"), (-3, "mag_pre3", "clicks_pre3"), (-2, "mag_pre2", "clicks_pre2"), (-1, "mag_pre1", "clicks_pre1"),
         (1, "mag_cut0", "clicks_cut0"), (2, "mag_cut7", "clicks_cut7"), (3, "mag_cut14", "clicks_cut14"), (4, "mag_cut21", "clicks_cut21"), (5, "mag_cut28", "clicks_cut28")]
prof = []
for wk, c, raw in weeks:
    b, se, n = twfe(E2, c); E2["_z"] = zpl(E2, c); g, lo, hi, ns = pg(E2, "_z")
    prof.append(dict(week=wk, days=f"{(wk-1)*7 if wk>0 else wk*7} to {wk*7-1 if wk>0 else (wk+1)*7-1}",
                     fe_estimate=b / unit, fe_se=se / unit, fe_ci_low=(b - 1.96 * se) / unit, fe_ci_high=(b + 1.96 * se) / unit,
                     paired_dz=g, paired_ci_low=lo, paired_ci_high=hi,
                     mean_daily_clicks_failed=E2[E2.label == "event"][raw].mean(), mean_daily_clicks_comparison=E2[E2.label == "placebo"][raw].mean(),
                     n_windows=n, n_paired_students=ns))
P = pd.DataFrame(prof); P.to_csv(os.path.join(OUT, "S3_Table_event_time_profile.csv"), index=False)
w("Fixed-effects estimate: difference in activity shortfall between failed and other assessments, enrolment and assessment fixed effects, student-clustered SE, in units of the SD of the measure over comparison windows (week +1). Positive = less activity around failed assessments.")
w(); w("| week | days from cut-off | fixed-effects estimate [95% CI] | paired d_z [95% CI] | mean daily clicks failed / other |"); w("|---|---|---|---|---|")
for _, r in P.iterrows():
    w(f"| {int(r.week):+d} | {r.days} | {r.fe_estimate:.3f} [{r.fe_ci_low:.3f}, {r.fe_ci_high:.3f}] | {r.paired_dz:.3f} [{r.paired_ci_low:.3f}, {r.paired_ci_high:.3f}] | {r.mean_daily_clicks_failed:.2f} / {r.mean_daily_clicks_comparison:.2f} |")
E2["post_minus_pre"] = E2.mag_cut0 - (E2.mag_pre2 + E2.mag_pre3 + E2.mag_pre4) / 3
b, se, n = twfe(E2, "post_minus_pre")
w(); w(f"- Change from weeks -4..-2 to week +1 (fixed effects): {b/unit:.3f} [{(b-1.96*se)/unit:.3f}, {(b+1.96*se)/unit:.3f}]")
E2["post_minus_pre1"] = E2.mag_cut0 - E2.mag_pre1
b, se, n = twfe(E2, "post_minus_pre1")
w(f"- Change from week -1 to week +1 (fixed effects): {b/unit:.3f} [{(b-1.96*se)/unit:.3f}, {(b+1.96*se)/unit:.3f}]")
E2["c0"] = (zpl(E2, "mag_cut0") + zpl(E2, "lat_cut0")) / 2
bc, sec, n = twfe(E2, "c0")
w(f"- Composite (as reported) with enrolment and assessment fixed effects: b = {bc:.3f} [{bc-1.96*sec:.3f}, {bc+1.96*sec:.3f}], n = {n:,} windows")
bl, sel, n = twfe(E2, "lat_cut0")
w(f"- Latency in days, fixed effects: {bl:.2f} [{bl-1.96*sel:.2f}, {bl+1.96*sel:.2f}]")
bk, sek, n = twfe(E2, "clicks_cut0")
w(f"- Mean daily clicks in the 7-day window, fixed effects: {bk:.2f} [{bk-1.96*sek:.2f}, {bk+1.96*sek:.2f}]")
ev, pl = E2[E2.label == "event"], E2[E2.label == "placebo"]
w(f"- Cut-off day: failed assessments mean {ev.cutoff_day.mean():.0f}, other assessments {pl.cutoff_day.mean():.0f}")
w(f"- Submitted after the cut-off date: failed {100*ev.late.mean():.1f}%, other {100*pl.late.mean():.1f}%; banked results: failed {100*ev.is_banked.mean():.1f}%, other {100*pl.is_banked.mean():.1f}%; scores of zero among failed: {int((ev.score==0).sum())} ({100*(ev.score==0).mean():.1f}%)")
w(f"- Unregistration within 21 days after the cut-off: failed {100*((ev.unreg_after>=0)&(ev.unreg_after<21)).mean():.1f}%, other {100*((pl.unreg_after>=0)&(pl.unreg_after<21)).mean():.1f}%; windows from enrolments that end in withdrawal: failed {100*ev.withdrawn.mean():.1f}%, other {100*pl.withdrawn.mean():.1f}%")
w()

# ------------------------------------------------------------------ 2. sensitivity table
w("## 2. Sensitivity of the H1 contrast (paired g, 95% bootstrap CI)")
S = []
def add(name, group, res):
    S.append(dict(group=group, analysis=name, composite=res["comp"][0], comp_low=res["comp"][1], comp_high=res["comp"][2],
                  activity_shortfall=res["mag"][0], shortfall_low=res["mag"][1], shortfall_high=res["mag"][2],
                  latency=res["lat"][0], lat_low=res["lat"][1], lat_high=res["lat"][2],
                  n_students=res["comp"][3], n_setback_windows=res["n_event"]))
add("E2 as reported (cut-off date, days 0-6)", "reference", r2)
for dl in (7, 14, 21, 28):
    add(f"E2 window starts {dl} days after the cut-off date", "window offset", h1(E2, f"mag_cut{dl}", f"lat_cut{dl}"))
Ssub = E2[(E2.is_banked == 0) & E2.date_submitted.notna()]
for dl in (0, 7, 14, 21):
    add(f"E2 window starts {dl} days after the student's submission date", "submission anchor", h1(Ssub, f"mag_sub{dl}", f"lat_sub{dl}"))
add("E2 excluding enrolments that end in withdrawal", "exclusion", h1(E2[~E2.withdrawn]))
add("E2 excluding windows with unregistration within 42 days", "exclusion", h1(E2[~((E2.unreg_after >= 0) & (E2.unreg_after < 42))]))
add("E2 excluding banked results", "exclusion", h1(E2[E2.is_banked == 0]))
add("E2 excluding scores of zero", "exclusion", h1(E2[E2.score > 0]))
add("E2 assessments submitted by the cut-off date only", "exclusion", h1(E2[(E2.is_banked == 0) & (~E2.late)]))
# comparison restricted to one enrolment: the student's difference is the mean of the differences formed within each
# enrolment that has both kinds of window (the main estimate pools a student's windows across enrolments)
def h1_within_enrolment(df):
    out = {}; df = df.copy(); df["m"] = zpl(df, "mag_cut0"); df["l"] = zpl(df, "lat_cut0"); df["c"] = (df.m + df.l) / 2
    for nm, col in [("comp", "c"), ("mag", "m"), ("lat", "l")]:
        g = df.groupby(["id_student", "mp", "label"], observed=True)[col].mean().unstack("label").dropna()
        Dd = (g["event"] - g["placebo"]).groupby(level=0).mean()
        gg, lo, hi = p1lib.bootstrap_ci(Dd, B=2000); out[nm] = (gg, lo, hi, len(Dd))
        if nm == "comp":
            De = g["event"] - g["placebo"]; out["enr"] = (De.mean() / De.std(ddof=1), len(De))
    out["n_event"] = int((df.label == "event").sum()); return out
add("E1 as reported", "reference", r1)
add("E2 with activity shortfall on log1p daily clicks (pre-specified transform)", "pre-specification", h1(E2, "maglog_cut0", "lat_cut0"))
add("E1 with activity shortfall on log1p daily clicks (pre-specified transform)", "pre-specification", h1(E1, "maglog_cut0", "lat_cut0"))
Vw = V.copy(); Vw["E1"] = (Vw.score <= Vw.prior_mean_weighted - Vw.psd_eff) | Vw.E2
add("E1 with assessment-weighted prior mean (pre-specified)", "pre-specification", h1(lab(Vw, "E1")))
Vn = V[V.n_prior >= 2].copy(); Vn = Vn[Vn.prior_sd > 0]; Vn["E1"] = (Vn.score <= Vn.prior_mean - Vn.prior_sd) | Vn.E2
add("E1 with at least two prior assessments and no 5-point floor on the SD", "pre-specification", h1(lab(Vn, "E1")))
for tg, dfx in [("E2", E2), ("E1", E1)]:
    rw = h1_within_enrolment(dfx); add(f"{tg} comparison within the same enrolment only", "matching", rw)
    w(f"- {tg} within one enrolment: students {rw['comp'][3]} (of {dfx.groupby(['id_student','label']).size().unstack().dropna().shape[0]} with both kinds overall); with the enrolment as the unit d_z = {rw['enr'][0]:.3f} (n = {rw['enr'][1]})")
ST = pd.DataFrame(S); ST.to_csv(os.path.join(OUT, "S4_Table_sensitivity.csv"), index=False)
w("| analysis | composite | activity shortfall | latency | students | setback windows |"); w("|---|---|---|---|---|---|")
for _, r in ST.iterrows():
    w(f"| {r.analysis} | {r.composite:.3f} [{r.comp_low:.3f}, {r.comp_high:.3f}] | {r.activity_shortfall:.3f} [{r.shortfall_low:.3f}, {r.shortfall_high:.3f}] | {r.latency:.3f} [{r.lat_low:.3f}, {r.lat_high:.3f}] | {int(r.n_students):,} | {int(r.n_setback_windows):,} |")
w()

# ------------------------------------------------------------------ 3. pre-specified mixed model for H1
w("## 3. Linear mixed model for H1 (pre-specified model; random intercept for student, module-presentation fixed effects)")
for tag, D in [("E1", E1), ("E2", E2)]:
    d = D.copy(); d["c"] = (zpl(d, "mag_cut0") + zpl(d, "lat_cut0")) / 2; d["ev"] = (d.label == "event").astype(int)
    try:
        m = smf.mixedlm("c ~ ev + C(mp)", d, groups=d["id_student"]).fit(reml=True, method="lbfgs")
        ci = m.conf_int().loc["ev"]
        w(f"- {tag}: b = {m.params['ev']:.3f}, 95% CI [{ci[0]:.3f}, {ci[1]:.3f}], z = {m.tvalues['ev']:.2f}, two-sided p = {m.pvalues['ev']:.2g}; windows {len(d):,}; students {d.id_student.nunique():,}")
    except Exception as e:
        w(f"- {tag}: mixed model failed ({e})")
w()

# ------------------------------------------------------------------ 4. H3: relative engagement, failed vs other assessments
w("## 4. Relative engagement (clicks / own baseline) after failed and after other assessments (E2)")
for dd in (0, 7, 14, 20):
    a, b_ = ev[f"rel{dd}"].dropna(), pl[f"rel{dd}"].dropna()
    w(f"- day {dd}: failed {a.mean():.2f} (SE {a.std(ddof=1)/np.sqrt(len(a)):.2f}); other {b_.mean():.2f} (SE {b_.std(ddof=1)/np.sqrt(len(b_)):.2f})")
for nm, days in [("days 0-6", range(0, 7)), ("days 7-13", range(7, 14)), ("days 14-20", range(14, 21))]:
    cols = [f"rel{d}" for d in days]
    a, b_ = ev[cols].mean(axis=1).dropna(), pl[cols].mean(axis=1).dropna()
    w(f"- {nm}: failed {a.mean():.2f} (SE {a.std(ddof=1)/np.sqrt(len(a)):.2f}); other {b_.mean():.2f} (SE {b_.std(ddof=1)/np.sqrt(len(b_)):.2f})")
w()

# ------------------------------------------------------------------ 5. H4: withdrawal model and a 21-day landmark version
w("## 5. Withdrawal (H4): model as reported and a landmark version")
try:
    from lifelines import CoxPHFitter
    relc = [f"rel{d}" for d in range(21)]
    for tag, evcol in [("E1", "E1"), ("E2", "E2")]:
        rows = []; n_any = 0
        for k, g in V.groupby(["id_student", "mp"], observed=True):
            e = g[g[evcol]]
            shock = ((g.prior_mean - g.score) / g.psd_eff)[g[evcol]]
            smax = max(0.0, shock.max()) if len(e) else 0.0
            if not len(e): continue
            n_any = n_any + 1
            if smax <= 0: continue
            curve = np.nanmean(e[relc].to_numpy(float), axis=0); ok = ~np.isnan(curve)
            if ok.sum() <= 3: continue
            slope = np.polyfit(np.arange(21)[ok], curve[ok], 1)[0]
            g0 = g.iloc[0]
            rows.append(dict(time=g0.active_end if pd.notna(g0.date_unregistration) else g0.last_click_day, withdrew=int(g0.withdrawn),
                             rec_slope=slope, shock_mag=smax, num_prev_attempts=g0.num_prev_attempts, last_event=e.cutoff_day.max()))
        Sv = pd.DataFrame(rows); Sv["flat_recovery"] = (Sv.rec_slope < Sv.rec_slope.median()).astype(int)
        cols = ["time", "withdrew", "flat_recovery", "shock_mag", "num_prev_attempts"]
        def fit(d, nm):
            c = CoxPHFitter().fit(d[cols], "time", "withdrew"); hr = np.exp(c.params_["flat_recovery"])
            lo, hi = np.exp(c.confidence_intervals_.loc["flat_recovery"].values)
            w(f"- {tag} {nm}: HR = {hr:.2f} [{lo:.2f}, {hi:.2f}], p = {c.summary.loc['flat_recovery','p']:.3g}; withdrawals {int(d.withdrew.sum())}/{len(d)}")
        w(f"- {tag}: enrolments with at least one setback {n_any}; analysed {len(Sv)} (excluded: largest setback magnitude not positive, or baseline mean of zero so that relative activity is undefined)")
        fit(Sv, "as reported")
        wd = Sv[Sv.withdrew == 1]
        w(f"    withdrawals with an end date earlier than 21 days after the last setback: {int((wd.time < wd.last_event + 21).sum())} of {len(wd)}; "
          f"of these, end date before the cut-off date of the last setback: {int((wd.time < wd.last_event).sum())}")
        L = Sv[Sv.time > Sv.last_event + 21].copy(); L["flat_recovery"] = (L.rec_slope < L.rec_slope.median()).astype(int)
        L["entry"] = L.last_event + 21
        c = CoxPHFitter().fit(L[cols + ["entry"]], "time", "withdrew", entry_col="entry"); hr = np.exp(c.params_["flat_recovery"])
        lo, hi = np.exp(c.confidence_intervals_.loc["flat_recovery"].values)
        w(f"- {tag} landmark (enrolments still registered 21 days after the cut-off date of the last setback; follow-up starts at that day, delayed entry): "
          f"HR = {hr:.2f} [{lo:.2f}, {hi:.2f}], p = {c.summary.loc['flat_recovery','p']:.3g}; withdrawals {int(L.withdrew.sum())}/{len(L)}")
except Exception as e:
    w(f"- survival block failed: {e}")
w()


# ------------------------------------------------------------------ 6. H5: activity proportions without zero-click windows
w("## 6. Activity proportions (H5): test as reported and restricted to windows with at least one click")
from scipy.stats import f as fdist
def ilr3(X):
    X = np.clip(X, 1e-6, None); X = X / X.sum(1, keepdims=True)
    return np.column_stack([np.sqrt(1/2) * np.log(X[:, 0] / X[:, 1]), np.sqrt(2/3) * np.log(np.sqrt(X[:, 0] * X[:, 1]) / X[:, 2])])
cc = ["comp_content", "comp_forum", "comp_admin"]
for tag, fn in [("E1", "windows.parquet"), ("E2", "windows_E2.parquet")]:
    Wc = pd.read_parquet(os.path.join(DER, fn)); Wc["tot"] = Wc[cc].sum(1)
    w(f"- {tag}: windows without any click: setback {100*(Wc[Wc.label=='event'].tot==0).mean():.1f}%, comparison {100*(Wc[Wc.label=='placebo'].tot==0).mean():.1f}%")
    for nm, D in [("as reported (all windows)", Wc), ("windows with at least one click", Wc[Wc.tot > 0])]:
        D = D.copy(); Z = ilr3(D[cc].to_numpy()); D["z1"], D["z2"] = Z[:, 0], Z[:, 1]
        e_ = D[D.label == "event"].groupby("id_student")[["z1", "z2"]].mean(); p_ = D[D.label == "placebo"].groupby("id_student")[["z1", "z2"]].mean()
        idx = e_.index.intersection(p_.index); Dz = (e_.loc[idx] - p_.loc[idx]).to_numpy(); n = len(Dz); m_ = Dz.mean(0)
        T2 = n * m_ @ np.linalg.inv(np.cov(Dz, rowvar=False)) @ m_; F = (n - 2) / (2 * (n - 1)) * T2
        me = D[D.label == "event"][cc].mean(); mp_ = D[D.label == "placebo"][cc].mean()
        w(f"    {nm}: T2 = {T2:.1f}, F = {F:.1f}, p = {fdist.sf(F, 2, n-2):.2g}, students {n:,}; mean proportions content/forum/admin: setback {me.iloc[0]:.2f}/{me.iloc[1]:.2f}/{me.iloc[2]:.2f}, placebo {mp_.iloc[0]:.2f}/{mp_.iloc[1]:.2f}/{mp_.iloc[2]:.2f}")
w()
open(os.path.join(OUT, "timing_and_prespec_checks.md"), "w").write("\n".join(md) + "\n")

# ------------------------------------------------------------------ 7. weighting of the two components
w("## 7. Composite with other weights of activity shortfall (weight 0 = latency only, 1 = activity shortfall only)")
for tag, dfx in [("E1", E1), ("E2", E2)]:
    dfx = dfx.copy(); dfx["m"] = zpl(dfx, "mag_cut0"); dfx["l"] = zpl(dfx, "lat_cut0"); vals = []
    for wm in (0, 0.25, 0.5, 0.75, 1):
        dfx["cw"] = wm * dfx.m + (1 - wm) * dfx.l
        Dw = p1lib.unit_diffs(dfx, "id_student", "cw", "label", "event", "placebo"); vals.append(f"{wm:g}: {Dw.mean() / Dw.std(ddof=1):.3f}")
    w(f"- {tag} d_z by weight: " + "; ".join(vals))
w()

open(os.path.join(OUT, "timing_and_prespec_checks.md"), "w").write("\n".join(md) + "\n")

# ------------------------------------------------------------------ figure (Fig 4 of the article)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 8})
fig, ax = plt.subplots(figsize=(5.2, 3.3))
ax.axhline(0, color="k", lw=0.7); ax.axvline(0, color="0.5", ls=":", lw=1)
ax.errorbar(P.week.where(P.week < 0, P.week - 0.0), P.fe_estimate, yerr=[P.fe_estimate - P.fe_ci_low, P.fe_ci_high - P.fe_estimate],
            fmt="o", color="0.15", ecolor="0.4", capsize=3, ms=4, lw=1)
ax.set_xticks(list(P.week)); ax.set_xticklabels([str(d).replace("-", "\u2212") for d in P.days], rotation=45, ha="right", fontsize=7)
ax.set_xlabel("Week, in days relative to the assessment cut-off date (days 0 to 6: main window)")
ax.set_ylabel("Difference in activity shortfall,\nfailed minus other assessments\n(SD of activity shortfall in comparison windows)")
ax.text(0.08, 0.97, "cut-off date", transform=ax.get_xaxis_transform(), fontsize=7, color="0.4", va="top", ha="left")
fig.tight_layout()
fig.savefig(os.path.join(FIG, "figS1_event_time_profile.png"), dpi=600, bbox_inches="tight", pad_inches=0.12)
print("[figure] figS1_event_time_profile.png")
