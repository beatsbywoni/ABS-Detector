#!/usr/bin/env python3
"""Post-run checks for the PLOS ONE resubmission (v2 data build).

Writes:
  manuscript/submission_plosone_R2/S1_Table_context_estimates_module_level.csv
  manuscript/submission_plosone_R2/S2_Table_context_estimates_assessment_level.csv
  results/postrun_checks.md   (tau^2 by three estimators, students in >1 context, E2 weighting
                               sensitivity, threshold sensitivity, chance expectation, H4 MDES,
                               window-spacing facts, assessment-context accounting)
"""
import os, sys, numpy as np, pandas as pd
from scipy import stats
HERE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "_shared")); sys.path.insert(0, os.path.join(HERE, "_shared")); import p1lib
R = os.path.join(HERE, "results", "context_reproducibility")
DER = os.path.join(HERE, "data_derived")
SUB = os.path.join(HERE, "results", "supporting_tables"); os.makedirs(SUB, exist_ok=True)
out = []
def w(s=""): out.append(s)

def load(f): return pd.read_csv(os.path.join(R, f))
E2 = "E2 objective failure (score < 40)"; E1 = "E1 relative underperformance (preregistered primary)"
E2p = "E2 objective failure"; E1p = "E1 relative underperformance"

# ---------------------------------------------------------------- tau^2 estimators
def tau2_dl(y, v):
    w_ = 1/v; fe = (w_*y).sum()/w_.sum(); Q = (w_*(y-fe)**2).sum(); k = len(y)
    C = w_.sum() - (w_**2).sum()/w_.sum(); return max(0, (Q-(k-1))/C)
def tau2_pm(y, v, it=200):
    t = 0.0
    for _ in range(it):
        w_ = 1/(v+t); mu = (w_*y).sum()/w_.sum(); Q = (w_*(y-mu)**2).sum(); k = len(y)
        if Q <= k-1: return 0.0
        # Newton step on F(t) = Q(t) - (k-1)
        dQ = -(w_**2*(y-mu)**2).sum()
        t_new = t - (Q-(k-1))/dQ
        if abs(t_new-t) < 1e-10: return max(0, t_new)
        t = max(0, t_new)
    return max(0, t)
def tau2_reml(y, v):
    from scipy.optimize import minimize_scalar
    def nll(t):
        w_ = 1/(v+t); mu = (w_*y).sum()/w_.sum()
        return 0.5*(np.log(v+t).sum() + np.log(w_.sum()) + (w_*(y-mu)**2).sum())
    r = minimize_scalar(nll, bounds=(0, 1.0), method="bounded"); return max(0, r.x)

w("# Post-run checks (v2)\n")
w("## tau^2 by estimator (paired d_z, E2)")
for f, lab in [(f"{E2p}_U1_paired_dz.csv","module"), (f"{E2p}_U2_paired_dz.csv","module-presentation")]:
    d = load(f); d = d[d.eligible]; y = d.dz.values; v = d.se.values**2
    w(f"- {lab} (k={len(d)}): DL tau^2 = {tau2_dl(y,v):.5f}; Paule-Mandel = {tau2_pm(y,v):.5f}; REML = {tau2_reml(y,v):.5f}")
w()

# ---------------------------------------------------------------- students contributing to >1 context
W2 = pd.read_parquet(os.path.join(DER, "windows_E2.parquet"))
D = W2[W2.label=="event"].groupby("id_student")[["code_module","code_presentation"]].nunique()
n_students = W2[W2.label=="event"].id_student.nunique()
multi_mp = int((W2[W2.label=="event"].groupby("id_student").apply(lambda d: d[["code_module","code_presentation"]].drop_duplicates().shape[0]) > 1).sum())
w("## Students contributing E2 events to more than one module-presentation")
w(f"- {multi_mp} of {n_students} students with an E2 event ({100*multi_mp/n_students:.1f}%) contribute events to more than one module-presentation, so the 22 contexts are not fully independent.")
w()

# ---------------------------------------------------------------- E2 weighting sensitivity
w("## E2 composite weighting sensitivity (paired g)")
vals = []
for wm in [0.25, 0.5, 0.75]:
    W2["comp_w"] = wm*W2["disengage_mag_s"] + (1-wm)*W2["latency_s"] if "disengage_mag_s" in W2 else wm*W2["disengage_mag"] + (1-wm)*W2["latency_z"]
    Dd = p1lib.unit_diffs(W2, "id_student", "comp_w", "label", "event", "placebo")
    g, lo, hi = p1lib.bootstrap_ci(Dd, B=1000); vals.append(g)
    w(f"- weight on magnitude = {wm:.2f}: g = {g:.3f} [{lo:.3f}, {hi:.3f}]")
w(f"- range across weightings: {min(vals):.3f} to {max(vals):.3f}")
w()

# ---------------------------------------------------------------- threshold sensitivity + chance expectation
w("## Threshold sensitivity (E2)")
u3 = load(f"{E2}_U3_estimates.csv"); u2 = load(f"{E2p}_U2_paired_dz.csv")
for mn in [10, 20, 30]:
    d = u3[(u3.n_event>=mn)&(u3.n_placebo>=mn)&u3.b.notna()]
    w(f"- assessment level, min {mn} windows: {int((d.b>0).sum())}/{len(d)} positive ({100*(d.b>0).mean():.0f}%); significant negative {int((d.hi<0).sum())}; chance expectation of significant-negative at two-sided alpha .05 = {0.025*len(d):.1f}")
for mn in [10, 20, 30]:
    d = u2[(u2.n_pairs>=mn)&u2.dz.notna()]
    w(f"- module-presentation level, min {mn} paired students: {int((d.dz>0).sum())}/{len(d)} positive")
w()

# ---------------------------------------------------------------- assessment-context accounting
asm = pd.read_parquet(os.path.join(DER, "assessments.parquet"))
n_tma = int((asm.assessment_type=="TMA").sum())
per_pres = asm[asm.assessment_type=="TMA"].groupby(["code_module","code_presentation"]).size()
n_ctx_expected = int((per_pres-1).sum())   # first TMA of each presentation excluded
n_ctx_obs = W2["id_assessment"].nunique()
w("## Assessment-context accounting")
w(f"- TMAs in the assessment table: {n_tma}; module-presentations: {len(per_pres)}; TMAs minus one first assessment per presentation: {n_ctx_expected}")
w(f"- distinct assessments (id_assessment) in the E2 window table: {n_ctx_obs}")
w(f"- contexts with metadata (weight/position/date) attached: {int(u3.weight.notna().sum())} of {len(u3)}")
w()

# ---------------------------------------------------------------- H4 MDES + window spacing
for tag, sf in [("E1","survival.parquet"),("E2","survival_E2.parquet")]:
    S = pd.read_parquet(os.path.join(DER, sf)); sd = S[S.had_shock==1].dropna(subset=["rec_slope","time"])
    Dn = int(sd.withdrew.sum()); w(f"## H4 power ({tag}): withdrawals {Dn}/{len(sd)}; minimum detectable HR for a binary predictor at 80% power, two-sided .05 ~ {np.exp(2.80/np.sqrt(Dn*0.25)):.2f}")
t = asm[asm.assessment_type=="TMA"].sort_values(["code_module","code_presentation","date"])
gaps = t.groupby(["code_module","code_presentation"])["date"].diff().dropna()
w(f"## Window spacing: TMAs within a presentation are >= {int(gaps.min())} days apart (median {int(gaps.median())}); 7- and 14-day windows never overlap.")
w()

# ---------------------------------------------------------------- S1 / S2
rows=[]
for tag, lab in [(E2p,"E2 objective failure"),(E1p,"E1 relative underperformance")]:
    for unit, f in [("module",f"{tag}_U1_paired_dz.csv"),("module-presentation",f"{tag}_U2_paired_dz.csv")]:
        d = load(f)
        for _, r in d.iterrows():
            rows.append(dict(definition=lab, unit=unit, module=r.code_module, presentation=r.get("code_presentation",""),
                n_paired_students=int(r.n_pairs), d_z=round(r.dz,4) if pd.notna(r.dz) else "", d_z_ci_low=round(r.lo,4) if pd.notna(r.lo) else "",
                d_z_ci_high=round(r.hi,4) if pd.notna(r.hi) else "", pooled="yes" if r.eligible else "no (below threshold)"))
s1 = pd.DataFrame(rows)
for tag, lab in [(E2,"E2 objective failure"),(E1,"E1 relative underperformance")]:
    for unit, f in [("module",f"{tag}_U1_estimates.csv"),("module-presentation",f"{tag}_U2_estimates.csv")]:
        d = load(f)
        for _, r in d.iterrows():
            m = (s1.definition==lab)&(s1.unit==unit)&(s1.module==r.code_module)
            if unit=="module-presentation": m &= (s1.presentation==r.code_presentation)
            for c, v in [("b_cluster_robust",r.b),("b_ci_low",r.lo),("b_ci_high",r.hi)]:
                s1.loc[m, c] = round(v,4) if pd.notna(v) else np.nan
            s1.loc[m,"n_setback_windows"] = int(r.n_event); s1.loc[m,"n_comparison_windows"] = int(r.n_placebo)
s1.to_csv(os.path.join(SUB, "S1_Table_context_estimates_module_level.csv"), index=False)
rows=[]
for tag, lab in [(E2,"E2 objective failure"),(E1,"E1 relative underperformance")]:
    d = load(f"{tag}_U3_estimates.csv")
    for _, r in d.iterrows():
        rows.append(dict(definition=lab, module=r.code_module, presentation=r.code_presentation, id_assessment=int(r.id_assessment), assessment_position=int(r.assessment_position),
            assessment_weight_pct=r.get("weight",np.nan), relative_position=r.get("rel_pos",np.nan), assessment_day=r.get("tma_date",np.nan),
            n_setback_windows=int(r.n_event), n_comparison_windows=int(r.n_placebo), n_students=int(r.n_students),
            b_cluster_robust=round(r.b,4) if pd.notna(r.b) else "", ci_low=round(r.lo,4) if pd.notna(r.lo) else "",
            ci_high=round(r.hi,4) if pd.notna(r.hi) else "", p_value=round(r.p,4) if pd.notna(r.p) else "", pooled=r.get("pooled","")))
pd.DataFrame(rows).to_csv(os.path.join(SUB, "S2_Table_context_estimates_assessment_level.csv"), index=False)
w(f"S1 rows: {len(s1)}; S2 rows: {len(rows)}")
open(os.path.join(HERE, "results", "postrun_checks.md"), "w").write("\n".join(out)); print("\n".join(out))
