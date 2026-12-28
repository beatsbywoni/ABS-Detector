#!/usr/bin/env python3
"""Within-context reproducibility of the failure->disengagement effect.
Directly addresses the PLOS ONE editor's aggregation-artefact concern:
 - per module-presentation (22) and per module (7) estimates of event-vs-placebo composite
 - student-cluster-robust OLS within each context (b in placebo-SD units, SE, CI)
 - sign consistency; random-effects meta-analysis (DL tau^2, I^2, 95% prediction interval)
 - mixed model with random slope of event across contexts (secondary)
"""
import os, sys, warnings, numpy as np, pandas as pd
import statsmodels.formula.api as smf, statsmodels.api as sm
from scipy import stats
warnings.filterwarnings("ignore")
HERE = os.environ.get("P1", ".")
DER = os.path.join(HERE, "data_derived")
OUT = os.environ.get("CTXOUT", "/tmp/ctx")
os.makedirs(OUT, exist_ok=True)

def hedges_g(a, b):
    na, nb = len(a), len(b)
    sp = np.sqrt(((na-1)*a.var(ddof=1)+(nb-1)*b.var(ddof=1))/(na+nb-2))
    g = (a.mean()-b.mean())/sp
    J = 1-3/(4*(na+nb)-9)
    return g*J

def ctx_estimates(W, unit_cols, min_events=30):
    rows=[]
    for key, d in W.groupby(unit_cols):
        d = d.dropna(subset=["composite"]).copy()
        d["ev"] = (d.label=="event").astype(int)
        ne, npl = int(d.ev.sum()), int((d.ev==0).sum())
        ns = d.id_student.nunique()
        if ne < min_events or npl < min_events:
            rows.append(dict(context="|".join(key) if isinstance(key,tuple) else key,
                             n_event=ne, n_placebo=npl, n_students=ns, b=np.nan, se=np.nan,
                             lo=np.nan, hi=np.nan, p=np.nan, g=np.nan, small=True)); continue
        m = smf.ols("composite ~ ev", d).fit(cov_type="cluster", cov_kwds={"groups": d.id_student})
        b, se = m.params["ev"], m.bse["ev"]
        g = hedges_g(d[d.ev==1].composite.values, d[d.ev==0].composite.values)
        rows.append(dict(context="|".join(key) if isinstance(key,tuple) else key,
                         n_event=ne, n_placebo=npl, n_students=ns, b=b, se=se,
                         lo=b-1.96*se, hi=b+1.96*se, p=m.pvalues["ev"], g=g, small=False))
    return pd.DataFrame(rows)

def re_meta(df):
    d = df.dropna(subset=["b","se"]).copy()
    w = 1/d.se**2; yb = d.b
    fe = (w*yb).sum()/w.sum()
    Q = (w*(yb-fe)**2).sum(); k=len(d); dfq=k-1
    C = w.sum()-(w**2).sum()/w.sum()
    tau2 = max(0,(Q-dfq)/C)
    I2 = max(0,(Q-dfq)/Q)*100 if Q>0 else 0
    wr = 1/(d.se**2+tau2); mu=(wr*yb).sum()/wr.sum(); se_mu=np.sqrt(1/wr.sum())
    # 95% prediction interval (Higgins) using t_{k-2}
    tcrit = stats.t.ppf(0.975, k-2) if k>2 else np.nan
    pi_lo = mu - tcrit*np.sqrt(tau2+se_mu**2); pi_hi = mu + tcrit*np.sqrt(tau2+se_mu**2)
    pQ = 1-stats.chi2.cdf(Q, dfq)
    return dict(k=k, mu=mu, se_mu=se_mu, ci_lo=mu-1.96*se_mu, ci_hi=mu+1.96*se_mu,
                tau2=tau2, tau=np.sqrt(tau2), I2=I2, Q=Q, pQ=pQ, pi_lo=pi_lo, pi_hi=pi_hi)

def sign_summary(df):
    d = df.dropna(subset=["b"])
    pos = (d.b>0).mean()*100; sig_pos=((d.lo>0)).mean()*100; sig_neg=((d.hi<0)).mean()*100
    # sign test vs 50%
    n=len(d); k=int((d.b>0).sum()); p_sign = stats.binomtest(k, n, 0.5, alternative="greater").pvalue
    return dict(n=n, pct_pos=pos, pct_sig_pos=sig_pos, pct_sig_neg=sig_neg, p_sign=p_sign)

def mixed_random_slope(W, ctx_col):
    d = W.dropna(subset=["composite"]).copy()
    d["ev"]=(d.label=="event").astype(int); d["ctx"]=d[ctx_col]
    try:
        m = smf.mixedlm("composite ~ ev", d, groups=d["ctx"], re_formula="~ev").fit(reml=True, method="lbfgs")
        cov = m.cov_re
        return dict(b=m.params["ev"], se=m.bse["ev"], slope_var=float(cov.loc["ev","ev"]),
                    slope_sd=float(np.sqrt(max(cov.loc["ev","ev"],0))), converged=m.converged)
    except Exception as e:
        return dict(error=str(e))

def run(tag, W):
    lines=[f"## {tag}\n"]
    for unit_name, cols, mn in [("module-presentation", ["code_module","code_presentation"], 30),
                                ("module", ["code_module"], 30)]:
        est = ctx_estimates(W, cols, min_events=mn)
        est.to_csv(os.path.join(OUT, f"{tag}_{unit_name}_estimates.csv"), index=False)
        meta = re_meta(est); sg = sign_summary(est)
        lines.append(f"### Unit: {unit_name} (k={meta['k']} with >= {mn} event & placebo windows; "
                     f"{int(est.small.sum())} small contexts reported but not pooled)\n")
        lines.append("| context | n_event | n_placebo | n_students | b (placebo SD) | 95% CI | p | g |")
        lines.append("|---|---|---|---|---|---|---|---|")
        for _,r in est.sort_values("b").iterrows():
            if r.small:
                lines.append(f"| {r.context} | {r.n_event} | {r.n_placebo} | {r.n_students} | (small) | | | |")
            else:
                lines.append(f"| {r.context} | {r.n_event} | {r.n_placebo} | {r.n_students} | {r.b:.3f} | [{r.lo:.3f}, {r.hi:.3f}] | {r.p:.3f} | {r.g:.3f} |")
        lines.append("")
        lines.append(f"- **Random-effects mean** b = {meta['mu']:.3f} [{meta['ci_lo']:.3f}, {meta['ci_hi']:.3f}]")
        lines.append(f"- **tau² = {meta['tau2']:.5f} (tau = {meta['tau']:.3f}), I² = {meta['I2']:.1f}%, Q = {meta['Q']:.1f} (df {meta['k']-1}), p_Q = {meta['pQ']:.3f}**")
        lines.append(f"- **95% prediction interval for a new context: [{meta['pi_lo']:.3f}, {meta['pi_hi']:.3f}]**")
        lines.append(f"- Sign consistency: {sg['pct_pos']:.0f}% of contexts positive ({int(round(sg['pct_pos']*sg['n']/100))}/{sg['n']}); "
                     f"{sg['pct_sig_pos']:.0f}% individually significant positive, {sg['pct_sig_neg']:.0f}% significant negative; sign-test p = {sg['p_sign']:.4f}")
        mm = mixed_random_slope(W, cols[0] if len(cols)==1 else None) if len(cols)==1 else None
        if len(cols)==2:
            W2=W.copy(); W2["ctx2"]=W2.code_module+"|"+W2.code_presentation
            mm = mixed_random_slope(W2, "ctx2")
        if mm and "error" not in mm:
            lines.append(f"- Mixed model (random intercept+slope of event by {unit_name}): b = {mm['b']:.3f} (SE {mm['se']:.3f}); "
                         f"slope SD across contexts = {mm['slope_sd']:.3f} (var {mm['slope_var']:.5f}); converged={mm['converged']}")
        elif mm: lines.append(f"- Mixed model: {mm['error'][:120]}")
        lines.append("")
    return "\n".join(lines)

if __name__=="__main__":
    W1 = pd.read_parquet(os.path.join(DER,"windows.parquet"))
    W2 = pd.read_parquet(os.path.join(DER,"windows_E2.parquet"))
    md = ["# Within-context reproducibility (aggregation-artefact check)\n",
          "Effect = event − placebo difference in the disengagement composite (placebo-SD units), "
          "estimated *within* each context with student-cluster-robust SEs; then combined by random-effects meta-analysis.\n"]
    md.append(run("E2_objective_failure", W2))
    md.append(run("E1_relative_underperformance", W1))
    open(os.path.join(OUT,"context_heterogeneity.md"),"w").write("\n".join(md))
    print("\n".join(md))
