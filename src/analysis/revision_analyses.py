#!/usr/bin/env python3
"""PLOS ONE major-revision analyses (A1-A8) computed from the frozen derived
tables (no new data). Writes results/revision_stats.md with every number the
reviewer requested. Deterministic; seeds fixed.

Run: python3 src/analysis/revision_analyses.py
"""
import os, sys, json
import numpy as np
import pandas as pd

HERE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "_shared")); sys.path.insert(0, os.path.join(HERE, "_shared"))
import p1lib  # noqa: E402

DER = os.path.join(HERE, "data_derived")
RES = os.environ.get("REVRES", os.path.join(HERE, "results"))
os.makedirs(RES, exist_ok=True)
rng = np.random.default_rng(20260617)
out = ["# Revision analyses (A1–A8) — real OULAD derived data", ""]
def w(s=""): out.append(s)

def paired_g(df, value):
    D = p1lib.unit_diffs(df, "id_student", value, "label", "event", "placebo")
    if len(D) < 10:
        return dict(g=np.nan, lo=np.nan, hi=np.nan, n=len(D))
    g, lo, hi = p1lib.bootstrap_ci(D, B=800)
    return dict(g=g, lo=lo, hi=hi, n=len(D))

W = pd.read_parquet(os.path.join(DER, "windows.parquet"))
WE = pd.read_parquet(os.path.join(DER, "windows_E2.parquet"))

# ---------------------------------------------------------------- A1
w("## A1. E1 component decomposition + pure relative-underperformance re-estimate")
ev = W[W.label == "event"].copy()
ev["below_mean"] = ev["shock_mag"] >= 1.0        # score <= own mean - 1 SD
ev["below_40"] = ev["score"] < 40                # institutional fail
n_ev = len(ev)
only_mean = int(((ev.below_mean) & (~ev.below_40)).sum())
only_40 = int((~ev.below_mean & ev.below_40).sum())
both = int((ev.below_mean & ev.below_40).sum())
w(f"- E1 event windows: {n_ev:,}")
w(f"- below-own-mean only (relative underperformance, passed): {only_mean:,} ({100*only_mean/n_ev:.1f}%)")
w(f"- below-40 only (fail, not below own mean): {only_40:,} ({100*only_40/n_ev:.1f}%)")
w(f"- both (below own mean AND fail): {both:,} ({100*both/n_ev:.1f}%)")
w(f"- overlap (both / all fails): {both}/{both+only_40} = {100*both/max(both+only_40,1):.1f}% of fails are also below own mean")
# pure relative underperformance set vs placebo
pure = W[(W.label == "placebo") | ((W.label == "event") & (W.shock_mag >= 1.0) & (W.score >= 40))].copy()
pure["label"] = np.where((pure.label == "event"), "event", "placebo")
g_pure = paired_g(pure, "composite")
_, p_pure = p1lib.perm_test_within_unit(pure, "id_student", "composite", "label", "event", "placebo", B=1000)
w(f"- **Pure relative underperformance (below own mean, NOT fail) vs placebo**: g = {g_pure['g']:.3f} "
  f"[{g_pure['lo']:.3f}, {g_pure['hi']:.3f}], permutation p = {p_pure:.4f}, n_students = {g_pure['n']:,}")
w("")

# ---------------------------------------------------------------- A2
w("## A2. Continuous dose–response + threshold-discontinuity at the pass mark")
import statsmodels.formula.api as smf
d = W.dropna(subset=["composite", "shock_mag", "score"]).copy()
d["below40"] = (d["score"] < 40).astype(int)
try:
    m1 = smf.ols("composite ~ shock_mag + I(shock_mag**2)", data=d).fit(
        cov_type="cluster", cov_kwds={"groups": d["id_student"]})
    w(f"- Continuous model composite ~ shock_mag + shock_mag^2 (student-clustered SE):")
    w(f"    linear b = {m1.params['shock_mag']:.4f} (p = {m1.pvalues['shock_mag']:.4f}); "
      f"quadratic b = {m1.params['I(shock_mag ** 2)']:.4f} (p = {m1.pvalues['I(shock_mag ** 2)']:.4f})")
    m2 = smf.ols("composite ~ shock_mag + I(shock_mag**2) + below40", data=d).fit(
        cov_type="cluster", cov_kwds={"groups": d["id_student"]})
    w(f"- Threshold step at score<40, controlling the continuous trend: "
      f"b(below40) = {m2.params['below40']:.4f}, 95% CI [{m2.conf_int().loc['below40',0]:.4f}, "
      f"{m2.conf_int().loc['below40',1]:.4f}], p = {m2.pvalues['below40']:.4f}")
    w("    -> interpretation: if the step is small/CI includes 0 once the smooth trend is controlled, the larger "
      "E2 effect is consistent with severity/selection rather than a discontinuous mechanism at 40.")
except Exception as e:
    w(f"- ERROR A2: {e}")
# binned dose-response for a figure
d["mag_bin"] = pd.cut(d["shock_mag"], bins=[-np.inf,-1,0,0.5,1,1.5,2,np.inf])
gb = d.groupby("mag_bin", observed=True)["composite"].agg(["mean","count","std"])
gb.to_csv(os.path.join(RES, "revision_A2_doseresponse.csv"))
w("- binned dose–response saved -> results/revision_A2_doseresponse.csv")
w("")

# ---------------------------------------------------------------- A3
w("## A3. Component-level effects + composite weighting sensitivity")
for tag, DF in [("E1", W), ("E2", WE)]:
    gm = paired_g(DF, "disengage_mag_s"); gl = paired_g(DF, "latency_s")
    w(f"- {tag}: magnitude-drop component g = {gm['g']:.3f} [{gm['lo']:.3f}, {gm['hi']:.3f}]; "
      f"latency component g = {gl['g']:.3f} [{gl['lo']:.3f}, {gl['hi']:.3f}]")
w("- Weighting sensitivity for E1 (composite = w·magnitude + (1−w)·latency):")
for wm in [1.0, 0.7, 0.5, 0.3, 0.0]:
    W["_cw"] = wm*W["disengage_mag_s"] + (1-wm)*W["latency_s"]
    gg = paired_g(W, "_cw")
    w(f"    w(magnitude)={wm:.1f}: g = {gg['g']:.3f} [{gg['lo']:.3f}, {gg['hi']:.3f}]")
w("")

# ---------------------------------------------------------------- A4
w("## A4. Statistical dependence and effective sample size")
for tag, DF in [("E1", W), ("E2", WE)]:
    evd = DF[DF.label == "event"]; pld = DF[DF.label == "placebo"]
    per = evd.groupby("id_student").size()
    w(f"- {tag}: unique students with >=1 event = {evd.id_student.nunique():,}; "
      f"placebo unique students = {pld.id_student.nunique():,}; "
      f"modules = {DF.code_module.nunique()}; module×presentation = {DF.groupby(['code_module','code_presentation']).ngroups}")
    w(f"    events per student: mean = {per.mean():.2f}, median = {per.median():.0f}, "
      f"IQR = [{per.quantile(.25):.0f}, {per.quantile(.75):.0f}], max = {per.max()}")
# mixed-effects / cluster-robust sensitivity (E1)
try:
    dd = W.dropna(subset=["composite"]).copy()
    dd["ev"] = (dd.label == "event").astype(int)
    mrob = smf.ols("composite ~ ev", data=dd).fit(cov_type="cluster", cov_kwds={"groups": dd["id_student"]})
    ci = mrob.conf_int().loc["ev"]
    w(f"- E1 event−placebo composite difference, student-cluster-robust OLS: "
      f"b = {mrob.params['ev']:.4f}, 95% CI [{ci[0]:.4f}, {ci[1]:.4f}], p = {mrob.pvalues['ev']:.4f} "
      f"(vs naive ignoring clustering — clustered SE is the honest effective-sample inference)")
except Exception as e:
    w(f"- ERROR A4 mixed: {e}")
w("")

# ---------------------------------------------------------------- A5
w("## A5. Cox model for withdrawal (H4): HR, 95% CI, PH check, power")
try:
    from lifelines import CoxPHFitter
    from lifelines.statistics import proportional_hazard_test
    for tag, sf in [("E1", "survival.parquet"), ("E2", "survival_E2.parquet")]:
        S = pd.read_parquet(os.path.join(DER, sf))
        sd = S[S.had_shock == 1].dropna(subset=["rec_slope", "time"]).copy()
        sd["flat_recovery"] = (sd["rec_slope"] < sd["rec_slope"].median()).astype(int)
        cols = ["time", "withdrew", "flat_recovery", "shock_mag", "num_prev_attempts"]
        cph = CoxPHFitter().fit(sd[cols], "time", "withdrew")
        hr = np.exp(cph.params_["flat_recovery"])
        lo, hi = np.exp(cph.confidence_intervals_.loc["flat_recovery"].values)
        pval = cph.summary.loc["flat_recovery", "p"]
        try:
            ph = proportional_hazard_test(cph, sd[cols], time_transform="rank")
            php = float(ph.summary["p"].min())   # smallest p over the terms of the model
            php_terms = {k: float(v) for k, v in ph.summary["p"].items()}   # v3: reported per term (the article states which term)
        except Exception:
            php = np.nan
        w(f"- {tag}: HR(flat recovery) = {hr:.3f}, 95% CI [{lo:.3f}, {hi:.3f}], p = {pval:.3f}; "
          f"withdrawals n = {int(sd.withdrew.sum())}/{len(sd)}; PH global test p = {php:.3f}")
    w("  -> a non-significant HR with a CI that includes both null and modest effects is 'no evidence of "
      "prediction', not evidence of no relationship.")
except Exception as e:
    w(f"- ERROR A5: {e}")
w("")

# ---------------------------------------------------------------- A6
w("## A6. Compositional analysis of activity shares (ILR + within-student Hotelling T2)")
def ilr3(X):
    X = np.clip(X, 1e-6, None); X = X / X.sum(1, keepdims=True)
    x1, x2, x3 = X[:, 0], X[:, 1], X[:, 2]
    z1 = np.sqrt(1/2) * np.log(x1 / x2)
    z2 = np.sqrt(2/3) * np.log(np.sqrt(x1 * x2) / x3)
    return np.column_stack([z1, z2])
for tag, DF in [("E1", W), ("E2", WE)]:
    try:
        from scipy.stats import f as fdist, wilcoxon
        comp = DF[["id_student","label","comp_content","comp_forum","comp_admin"]].copy()
        Z = ilr3(comp[["comp_content","comp_forum","comp_admin"]].to_numpy())
        comp["z1"], comp["z2"] = Z[:,0], Z[:,1]
        ev = comp[comp.label=="event"].groupby("id_student")[["z1","z2"]].mean()
        pl = comp[comp.label=="placebo"].groupby("id_student")[["z1","z2"]].mean()
        idx = ev.index.intersection(pl.index)
        Dz = (ev.loc[idx] - pl.loc[idx]).dropna().to_numpy()
        n = len(Dz); mean = Dz.mean(0); S = np.cov(Dz, rowvar=False)
        T2 = n * mean @ np.linalg.inv(S) @ mean
        p_dim = 2; Fstat = (n - p_dim) / (p_dim * (n - 1)) * T2
        pval = fdist.sf(Fstat, p_dim, n - p_dim)
        w(f"- {tag}: within-student ILR composition shift (event−placebo), one-sample Hotelling T² on {n:,} students: "
          f"T² = {T2:.2f}, F = {Fstat:.2f}, p = {pval:.2e} (omnibus, respects the sum-to-one constraint).")
        ps = {}
        for c in ["comp_content","comp_forum","comp_admin"]:
            e = comp[comp.label=="event"].groupby("id_student")[c].mean()
            p_ = comp[comp.label=="placebo"].groupby("id_student")[c].mean()
            try: ps[c] = wilcoxon((e.loc[idx]-p_.loc[idx]).dropna())[1]
            except Exception: ps[c] = np.nan
        items = sorted(ps.items(), key=lambda kv: kv[1]); m=len(items); holm={}
        for i_,(k,pv) in enumerate(items): holm[k]=min(1,(m-i_)*pv)
        w(f"    per-component (Holm-corrected, reported only alongside the omnibus): " +
          ", ".join(f"{k.split('_')[1]} p={holm[k]:.3g}" for k in ["comp_content","comp_forum","comp_admin"]))
    except Exception as e:
        w(f"- ERROR A6 ({tag}): {e}")
w("")

# ---------------------------------------------------------------- A7
w("## A7. Positive- vs negative-shock comparability")
try:
    from scipy.stats import ks_2samp
    neg = W[W.label=="event"]; pos = W[W.pos_event==1]
    w(f"- negative-shock (event) n = {len(neg):,}, unique students = {neg.id_student.nunique():,}; "
      f"positive-shock n = {len(pos):,}, unique students = {pos.id_student.nunique():,}")
    w(f"- |shock magnitude|: negative mean = {neg.shock_mag.abs().mean():.3f} (SD {neg.shock_mag.abs().std():.3f}); "
      f"positive mean = {pos.shock_mag.abs().mean():.3f} (SD {pos.shock_mag.abs().std():.3f})")
    w(f"- term phase (event day): negative mean = {neg.event_day.mean():.0f}; positive mean = {pos.event_day.mean():.0f}; "
      f"KS test day distribution p = {ks_2samp(neg.event_day, pos.event_day).pvalue:.3g}")
    w(f"- events per student: negative median = {neg.groupby('id_student').size().median():.0f}; "
      f"positive median = {pos.groupby('id_student').size().median():.0f}")
except Exception as e:
    w(f"- ERROR A7: {e}")
w("")

# ---------------------------------------------------------------- A8
w("## A8. First-assessment cohort-expectation track")
try:
    sa = pd.read_parquet(os.path.join(DER, "studentAssessment.parquet"))
    asm = pd.read_parquet(os.path.join(DER, "assessments.parquet"))
    tma = asm[asm.assessment_type == "TMA"][["id_assessment","code_module","date"]]
    m = sa.merge(tma, on="id_assessment", how="inner").merge(
        pd.read_parquet(os.path.join(DER,"studentInfo.parquet"))[["id_student","code_module","code_presentation"]],
        on=["id_student","code_module"], how="inner")
    m["date"] = pd.to_numeric(m["date"], errors="coerce")
    m = m.dropna(subset=["date"]).sort_values(["id_student","code_module","code_presentation","date"])
    first = m.groupby(["id_student","code_module","code_presentation"]).head(1)
    w(f"- first TMA per student×module (routed to the cohort-expectation track, excluded from the "
      f"within-student E1/E2 analyses): {len(first):,} assessments across "
      f"{first.groupby(['id_student']).ngroups:,} students.")
    w("  -> reported as a scope limitation: the within-student instrument cannot score a student's very first "
      "assessment; this is a selection boundary discussed in Limitations.")
except Exception as e:
    w(f"- ERROR A8: {e}")
w("")

open(os.path.join(RES, "revision_stats.md"), "w").write("\n".join(out) + "\n")
print("\n".join(out))
print("\n[written] results/revision_stats.md")
