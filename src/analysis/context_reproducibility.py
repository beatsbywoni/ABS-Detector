#!/usr/bin/env python3
"""Within-context reproducibility of the failure -> disengagement signature (PLOS ONE resubmission, R2).

Directly answers the editorial concern that the pooled objective-failure effect could be an
artefact of aggregation across heterogeneous modules and assessments.

Three nested units of 'constituent setting':
  U1  module                          (k = 7)
  U2  module-presentation             (k = 22)
  U3  module-presentation-assessment  (each specific TMA; k = 67 with >=20 event & placebo windows)
For every context: event - placebo difference in the disengagement composite (placebo-SD units),
student-cluster-robust OLS; then random-effects (DerSimonian-Laird) meta-analysis with tau^2, I^2,
95% prediction interval, sign consistency, share of contexts above the preregistered floor (0.05),
leave-one-context-out RE mean, no/partial/full-pooling comparison, and exploratory meta-regression.
"""
import os, warnings, numpy as np, pandas as pd
import statsmodels.formula.api as smf, statsmodels.api as sm
from scipy import stats
warnings.filterwarnings("ignore")
# resolve the project root from this file's location so the script runs from any working directory
HERE = os.environ.get("P1") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
DER = os.path.join(HERE, "data_derived")
OUT = os.environ.get("CTXOUT", os.path.join(HERE, "results", "context_reproducibility"))
os.makedirs(OUT, exist_ok=True)
FLOOR = 0.05
DOMAIN = {"AAA":"Social sciences","BBB":"Social sciences","GGG":"Social sciences",
          "CCC":"STEM","DDD":"STEM","EEE":"STEM","FFF":"STEM"}

def hedges_g(a, b):
    na, nb = len(a), len(b)
    sp = np.sqrt(((na-1)*a.var(ddof=1)+(nb-1)*b.var(ddof=1))/(na+nb-2))
    return (a.mean()-b.mean())/sp*(1-3/(4*(na+nb)-9))

def per_context(W, cols, min_n):
    rows=[]
    for key, d in W.groupby(cols):
        key = key if isinstance(key, tuple) else (key,)
        d = d.dropna(subset=["composite"]).copy(); d["ev"]=(d.label=="event").astype(int)
        ne, npl, ns = int(d.ev.sum()), int((d.ev==0).sum()), d.id_student.nunique()
        base = dict(zip(cols, key)); base.update(n_event=ne, n_placebo=npl, n_students=ns)
        if ne < min_n or npl < min_n:
            base.update(b=np.nan, se=np.nan, lo=np.nan, hi=np.nan, p=np.nan, g=np.nan, eligible=False)
        else:
            m = smf.ols("composite ~ ev", d).fit(cov_type="cluster", cov_kwds={"groups": d.id_student})
            b, se = m.params["ev"], m.bse["ev"]
            base.update(b=b, se=se, lo=b-1.96*se, hi=b+1.96*se, p=m.pvalues["ev"],
                        g=hedges_g(d[d.ev==1].composite.values, d[d.ev==0].composite.values), eligible=True)
        rows.append(base)
    return pd.DataFrame(rows)

def re_meta(d):
    d = d.dropna(subset=["b","se"]); w = 1/d.se**2; y = d.b
    fe = (w*y).sum()/w.sum(); Q = (w*(y-fe)**2).sum(); k = len(d); C = w.sum()-(w**2).sum()/w.sum()
    tau2 = max(0,(Q-(k-1))/C); I2 = max(0,(Q-(k-1))/Q)*100 if Q>0 else 0
    wr = 1/(d.se**2+tau2); mu = (wr*y).sum()/wr.sum(); se_mu = np.sqrt(1/wr.sum())
    tcrit = stats.t.ppf(0.975, k-2); pi = tcrit*np.sqrt(tau2+se_mu**2)
    return dict(k=k, mu=mu, se_mu=se_mu, ci_lo=mu-1.96*se_mu, ci_hi=mu+1.96*se_mu, tau2=tau2, tau=np.sqrt(tau2),
                I2=I2, Q=Q, pQ=1-stats.chi2.cdf(Q,k-1), pi_lo=mu-pi, pi_hi=mu+pi, fe=fe)

def signs(d):
    d = d.dropna(subset=["b"]); n=len(d); kpos=int((d.b>0).sum())
    return dict(n=n, pos=kpos, pct_pos=100*kpos/n, sig_pos=int((d.lo>0).sum()), sig_neg=int((d.hi<0).sum()),
                above_floor=int((d.b>=FLOOR).sum()), p_sign=stats.binomtest(kpos,n,0.5,alternative="greater").pvalue,
                median=d.b.median(), q1=d.b.quantile(.25), q3=d.b.quantile(.75))

def loco(d):
    d = d.dropna(subset=["b","se"]); out=[]
    for i in d.index:
        out.append(re_meta(d.drop(i))["mu"])
    return min(out), max(out)

def full_pool(W):
    d = W.dropna(subset=["composite"]).copy(); d["ev"]=(d.label=="event").astype(int)
    m = smf.ols("composite ~ ev", d).fit(cov_type="cluster", cov_kwds={"groups": d.id_student})
    return m.params["ev"], m.bse["ev"]

def metareg(d, x, tau2):
    dd = d.dropna(subset=["b","se",x]); w = 1/(dd.se**2+tau2)
    X = sm.add_constant(dd[[x]].astype(float)); m = sm.WLS(dd.b, X, weights=w).fit()
    rho, p = stats.spearmanr(dd[x], dd.b)
    return dict(slope=m.params[x], p=m.pvalues[x], rho=rho, p_rho=p, k=len(dd))

def attach_assessment_meta(W, asm):
    """attach weight, date and position of each TMA by its identifier.
    v3: assessments are identified by id_assessment. Earlier versions used the student's own
    count of submitted TMAs, which put different TMAs in one group when a student had skipped one."""
    tma = asm[asm.assessment_type=="TMA"].sort_values(["code_module","code_presentation","date"]).copy()
    tma["assessment_position"] = tma.groupby(["code_module","code_presentation"]).cumcount()
    tma["n_tma"] = tma.groupby(["code_module","code_presentation"])["assessment_position"].transform("max")+1
    tma["rel_pos"] = tma["assessment_position"]/(tma["n_tma"]-1)
    tma = tma.rename(columns={"date":"tma_date"})[["id_assessment","assessment_position","weight","tma_date","rel_pos","n_tma"]]
    return W.merge(tma, on="id_assessment", how="left")

def block(tag, W, md):
    md.append(f"\n## {tag}\n")
    fp_b, fp_se = full_pool(W)
    md.append(f"Full-pooling (single cluster-robust OLS over all windows): b = {fp_b:.3f} (SE {fp_se:.3f}), 95% CI [{fp_b-1.96*fp_se:.3f}, {fp_b+1.96*fp_se:.3f}]\n")
    summary={}
    for unit, cols, mn in [("U1 module",["code_module"],30),
                           ("U2 module-presentation",["code_module","code_presentation"],30),
                           ("U3 module-presentation-assessment",["code_module","code_presentation","id_assessment"],20)]:
        # estimates are computed for every context with >= 10 event and placebo windows (so that the
        # threshold-sensitivity counts in the text can be reproduced from the CSV); pooling uses `mn`.
        est = per_context(W, cols, 10)
        est["pooled"] = np.where((est.n_event >= mn) & (est.n_placebo >= mn), "yes",
                                 np.where(est.eligible, f"no (10-{mn-1} windows)", "no (<10 windows)"))
        est["eligible"] = (est.n_event >= mn) & (est.n_placebo >= mn)
        est["context"] = est[cols].astype(str).agg("|".join, axis=1)
        est["domain"] = est.code_module.map(DOMAIN)
        est["fail_rate"] = est.n_event/(est.n_event+est.n_placebo)
        if "id_assessment" in cols:
            meta = W.drop_duplicates("id_assessment")[["id_assessment","assessment_position","weight","rel_pos","tma_date"]]
            est = est.merge(meta, on="id_assessment", how="left")
        fn = f"{tag}_{unit.split()[0]}_estimates.csv"; est.to_csv(os.path.join(OUT, fn), index=False)
        el = est[est.eligible]; m = re_meta(el); s = signs(el); lo_, hi_ = loco(el)
        summary[unit]=dict(meta=m, signs=s, loco=(lo_,hi_), n_all=len(est), n_el=len(el))
        md.append(f"### {unit}: k = {m['k']} eligible contexts (>= {mn} event and placebo windows; {len(est)-len(el)} smaller contexts listed in CSV but not pooled)\n")
        md.append(f"- No-pooling: median b = {s['median']:.3f} (IQR {s['q1']:.3f} to {s['q3']:.3f}); {s['pos']}/{s['n']} positive ({s['pct_pos']:.0f}%); {s['sig_pos']} individually significant positive, {s['sig_neg']} significant negative; {s['above_floor']}/{s['n']} at or above the preregistered floor ({FLOOR}); sign test p = {s['p_sign']:.2e}")
        md.append(f"- Partial-pooling (random effects): mean b = {m['mu']:.3f}, 95% CI [{m['ci_lo']:.3f}, {m['ci_hi']:.3f}]; tau = {m['tau']:.3f} (tau^2 = {m['tau2']:.5f}); I^2 = {m['I2']:.1f}%; Q({m['k']-1}) = {m['Q']:.1f}, p = {m['pQ']:.3g}")
        md.append(f"- **95% prediction interval for a new context: [{m['pi_lo']:.3f}, {m['pi_hi']:.3f}]**")
        md.append(f"- Leave-one-context-out RE mean range: [{lo_:.3f}, {hi_:.3f}]")
        # moderators
        if "U2" in unit or "U3" in unit:
            md.append("- Exploratory meta-regression (weights 1/(se^2+tau^2)):")
            for x, lab in [("fail_rate","failure base rate in context")]+([("weight","assessment weight (%)"),("rel_pos","relative position of assessment in module"),("tma_date","assessment day")] if "U3" in unit else []):
                r = metareg(el, x, m["tau2"]); md.append(f"    - {lab}: slope = {r['slope']:+.3f} (p = {r['p']:.3f}); Spearman rho = {r['rho']:+.2f} (p = {r['p_rho']:.3f}); k = {r['k']}")
            dm = el.groupby("domain").b.agg(["mean","count"])
            if len(dm)==2:
                t,p = stats.ttest_ind(el[el.domain=="Social sciences"].b, el[el.domain=="STEM"].b)
                md.append(f"    - domain: Social sciences mean b = {dm.loc['Social sciences','mean']:.3f} (k={int(dm.loc['Social sciences','count'])}) vs STEM {dm.loc['STEM','mean']:.3f} (k={int(dm.loc['STEM','count'])}); Welch/Student t p = {p:.3f}")
        if "U2" in unit or "U1" in unit:
            md.append("\n| context | n_event | n_placebo | n_students | b | 95% CI | p | g |\n|---|---|---|---|---|---|---|---|")
            for _,r in el.sort_values("b").iterrows():
                md.append(f"| {r.context} | {r.n_event} | {r.n_placebo} | {r.n_students} | {r.b:.3f} | [{r.lo:.3f}, {r.hi:.3f}] | {r.p:.3f} | {r.g:.3f} |")
        md.append("")
    return summary

if __name__ == "__main__":
    asm = pd.read_parquet(os.path.join(DER,"assessments.parquet"))
    W2 = attach_assessment_meta(pd.read_parquet(os.path.join(DER,"windows_E2.parquet")), asm)
    W1 = attach_assessment_meta(pd.read_parquet(os.path.join(DER,"windows.parquet")), asm)
    md = ["# Within-context reproducibility of the failure signature (R2 analysis)\n",
          "Outcome: disengagement composite (placebo-SD units). Effect: event minus placebo within each context, student-cluster-robust SE. "
          "Pooling: DerSimonian-Laird random effects; prediction interval uses t(k-2). Contexts with fewer than the minimum event/placebo windows are reported but not pooled.\n"]
    S2 = block("E2 objective failure (score < 40)", W2, md)
    S1 = block("E1 relative underperformance (preregistered primary)", W1, md)
    open(os.path.join(OUT,"context_reproducibility.md"),"w").write("\n".join(md))
    print("\n".join(md))

# ============================================================================
# PART 2: same estimator as the manuscript headline -- paired within-student d_z per context
# ============================================================================
import sys
sys.path.insert(0, os.path.join(HERE, "..", "_shared")); sys.path.insert(0, os.path.join(HERE, "_shared"))
import p1lib

def paired_dz_by_context(W, cols, min_pairs=20, B=1000):
    rows=[]
    for key, d in W.groupby(cols):
        key = key if isinstance(key, tuple) else (key,)
        D = p1lib.unit_diffs(d, "id_student", "composite", "label", "event", "placebo")
        n = len(D); base = dict(zip(cols, key)); base["n_pairs"]=n
        if n < min_pairs:
            base.update(dz=np.nan, lo=np.nan, hi=np.nan, se=np.nan, eligible=False)
        else:
            dz, lo, hi = p1lib.bootstrap_ci(D, B=B)
            se = np.sqrt(1/n + dz**2/(2*n))          # analytic SE of d_z for RE weights
            base.update(dz=dz, lo=lo, hi=hi, se=se, eligible=True)
        rows.append(base)
    return pd.DataFrame(rows)

def re_meta_dz(d):
    d = d.dropna(subset=["dz","se"]).rename(columns={"dz":"b"}); return re_meta(d)

def signs_dz(d):
    d = d.dropna(subset=["dz"]).rename(columns={"dz":"b"}); return signs(d)

def part2(tag, W, md):
    md.append(f"\n## {tag} -- paired within-student d_z per context (manuscript's headline estimator)\n")
    Dall = p1lib.unit_diffs(W, "id_student", "composite", "label", "event", "placebo")
    gz, glo, ghi = p1lib.bootstrap_ci(Dall, B=1000)
    md.append(f"Full-pooling paired d_z (as in the manuscript): {gz:.3f} [{glo:.3f}, {ghi:.3f}], n_students = {len(Dall):,}\n")
    for unit, cols in [("U1 module",["code_module"]),("U2 module-presentation",["code_module","code_presentation"])]:
        est = paired_dz_by_context(W, cols)
        est["context"] = est[cols].astype(str).agg("|".join, axis=1); est["domain"]=est.code_module.map(DOMAIN)
        est.to_csv(os.path.join(OUT, f"{tag}_{unit.split()[0]}_paired_dz.csv"), index=False)
        el = est[est.eligible]; m = re_meta_dz(el); s = signs_dz(el)
        lo_, hi_ = loco(el.rename(columns={"dz":"b"}))
        md.append(f"### {unit}: k = {m['k']} (>= 20 paired students)")
        md.append(f"- No-pooling: median d_z = {s['median']:.3f} (IQR {s['q1']:.3f} to {s['q3']:.3f}); {s['pos']}/{s['n']} positive ({s['pct_pos']:.0f}%); {s['sig_pos']} significant positive, {s['sig_neg']} significant negative; {s['above_floor']}/{s['n']} at/above floor {FLOOR}; sign test p = {s['p_sign']:.2e}")
        md.append(f"- Partial-pooling RE mean d_z = {m['mu']:.3f} [{m['ci_lo']:.3f}, {m['ci_hi']:.3f}]; tau = {m['tau']:.3f}; I^2 = {m['I2']:.1f}%; Q({m['k']-1}) = {m['Q']:.2f}, p = {m['pQ']:.3g}")
        md.append(f"- **95% prediction interval: [{m['pi_lo']:.3f}, {m['pi_hi']:.3f}]**; leave-one-out RE range [{lo_:.3f}, {hi_:.3f}]")
        if "U2" in unit:
            dm = el.groupby("domain").dz.mean(); t,p = stats.ttest_ind(el[el.domain=="Social sciences"].dz, el[el.domain=="STEM"].dz)
            md.append(f"- domain: Social sciences {dm['Social sciences']:.3f} vs STEM {dm['STEM']:.3f}, p = {p:.3f}")
        md.append("\n| context | n_pairs | d_z | 95% bootstrap CI |\n|---|---|---|---|")
        for _,r in el.sort_values("dz").iterrows():
            md.append(f"| {r.context} | {r.n_pairs} | {r.dz:.3f} | [{r.lo:.3f}, {r.hi:.3f}] |")
        md.append("")

if __name__ == "__main__":
    md2=[]
    part2("E2 objective failure", W2, md2)
    part2("E1 relative underperformance", W1, md2)
    with open(os.path.join(OUT,"context_reproducibility.md"),"a") as f: f.write("\n".join(md2))
    print("\n".join(md2))

# ---------------------------------------------------------------- figure
def make_figure(OUT_FIG):
    """Fig 3. v3: legends moved below the panels (they were being read as data), module-presentation
    labels explained in the caption, the pooled estimate and the prediction interval described in words."""
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    dz = pd.read_csv(os.path.join(OUT,"E2 objective failure_U2_paired_dz.csv")); dz = dz[dz.eligible].sort_values("dz")
    u3 = pd.read_csv(os.path.join(OUT,"E2 objective failure (score < 40)_U3_estimates.csv")); u3 = u3[u3.eligible].sort_values("b")
    m_dz = re_meta_dz(dz); m_u3 = re_meta(u3)
    plt.rcParams.update({"font.size":8})
    fig,(a,b) = plt.subplots(1,2,figsize=(7.4,6.0),gridspec_kw={"width_ratios":[1.15,1]})
    y=np.arange(len(dz))
    a.axvspan(m_dz["pi_lo"],m_dz["pi_hi"],color="0.88")
    W2p = pd.read_parquet(os.path.join(DER,"windows_E2.parquet"))
    pooled = p1lib.cohen_d_paired(p1lib.unit_diffs(W2p, "id_student", "composite", "label", "event", "placebo"))
    a.axvline(pooled,color="0.25",ls="--",lw=1); a.axvline(0,color="k",lw=0.8)
    a.errorbar(dz.dz,y,xerr=[dz.dz-dz.lo,dz.hi-dz.dz],fmt="o",ms=3.5,capsize=2,color="0.15",ecolor="0.45",lw=0.9)
    a.set_yticks(y); a.set_yticklabels([f"{m} {p}" for m,p in zip(dz.code_module,dz.code_presentation)],fontsize=7)
    a.set_ylabel("Module-presentation (module code, year and start month)",fontsize=8)
    a.set_xlabel("$d_z$ (within students)",fontsize=8)
    a.set_title(f"A  {len(dz)} module-presentations",fontsize=8.5,loc="left")
    a.set_xlim(-0.6,0.85)
    a.legend(handles=[Line2D([0],[0],marker="o",color="0.45",mfc="0.15",mec="0.15",ms=3.5,lw=0.9,label="estimate and 95% CI for one module-presentation"),
                      Line2D([0],[0],color="0.25",ls="--",lw=1,label=f"pooled estimate over all students ({pooled:.3f})"),
                      Patch(color="0.88",label=f"95% prediction interval [{m_dz['pi_lo']:.3f}, {m_dz['pi_hi']:.3f}]")],
             fontsize=6.5,loc="upper center",bbox_to_anchor=(0.5,-0.11),frameon=False)
    y3=np.arange(len(u3))
    b.axvspan(m_u3["pi_lo"],m_u3["pi_hi"],color="0.88")
    b.axvline(0,color="k",lw=0.8); b.axvline(m_u3["mu"],color="0.25",ls="--",lw=1)
    cols=np.where((u3.lo>0)|(u3.hi<0),"0.1","0.55")
    b.errorbar(u3.b,y3,xerr=[u3.b-u3.lo,u3.hi-u3.b],fmt="none",ecolor="0.7",lw=0.6)
    b.scatter(u3.b,y3,s=9,c=cols,zorder=3)
    b.set_yticks([]); b.set_ylabel(f"{len(u3)} individual assessments (sorted by estimate)",fontsize=8)
    b.set_xlabel("Between-student difference within one assessment ($b$)",fontsize=8)
    b.set_title(f"B  {len(u3)} individual assessments",fontsize=8.5,loc="left")
    b.set_xlim(-0.95,1.15)
    # v3: an estimate outside the plotted range is marked by an arrow at the axis limit, with its value
    for yy,(bb,lo,hi) in enumerate(zip(u3.b,u3.lo,u3.hi)):
        if bb < -0.95:
            b.annotate("",xy=(-0.94,yy),xytext=(-0.80,yy),arrowprops=dict(arrowstyle="-|>",color="0.1",lw=0.8))
            b.text(-0.78,yy,f"{bb:.2f} [{lo:.2f}, {hi:.2f}]",fontsize=5.5,va="center",ha="left",color="0.1",
                   bbox=dict(fc="white",ec="none",pad=0.6),zorder=4)
    b.legend(handles=[Line2D([0],[0],marker="o",color="0.7",mfc="0.1",mec="0.1",ms=3,lw=0.6,label="estimate and 95% CI; CI excludes zero"),
                      Line2D([0],[0],marker="o",color="0.7",mfc="0.55",mec="0.55",ms=3,lw=0.6,label="estimate and 95% CI; CI includes zero"),
                      Line2D([0],[0],marker="<",color="none",mfc="0.1",mec="0.1",ms=3,label="estimate outside the plotted range (value given)"),
                      Line2D([0],[0],color="0.25",ls="--",lw=1,label=f"random-effects mean ({m_u3['mu']:.3f})"),
                      Patch(color="0.88",label=f"95% prediction interval [{m_u3['pi_lo']:.3f}, {m_u3['pi_hi']:.3f}]")],
             fontsize=6.5,loc="upper center",bbox_to_anchor=(0.5,-0.11),frameon=False)
    fig.tight_layout()
    os.makedirs(OUT_FIG, exist_ok=True)
    p = os.path.join(OUT_FIG,"fig1_context_reproducibility.png")
    fig.savefig(p,dpi=600,bbox_inches="tight",pad_inches=0.12); plt.close(fig)
    print("[figure]", p)

if __name__ == "__main__":
    make_figure(os.path.join(HERE,"manuscript","figures"))
