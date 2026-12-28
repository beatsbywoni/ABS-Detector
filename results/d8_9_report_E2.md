# D8-9 — H1-H6 confirmatory tests

## H1  paired g=0.106 CI[0.065,0.149]  perm_p=0.0002  n_students=2412  -> PASS

## H2  dose bin means=[-0.002, 0.05, 0.061]  JT z=1.84 p=0.0327 monotone=True -> FAIL

## H3  peak dip=0.579 @ day17 (SE0.032); half-life~3d; recovered_by_wk2=False -> FAIL

## H4  HR(flat_recovery)=1.132  p=0.1685 (n=2857) -> FAIL

## H5  quantity g=0.057 perm_p=0.0012; composition shift p=0.0000 -> PASS

## H6 (exploratory)  Spearman rho(prior_ed, event-placebo diff)=0.000 p=0.9891


## Verdict table

| hypothesis   | claim                       | estimate                                       | test               | verdict     |
|:-------------|:----------------------------|:-----------------------------------------------|:-------------------|:------------|
| H1           | post-setback disengagement  | g=0.106 [0.065,0.149]                          | perm p=0.0002      | PASS        |
| H2           | dose-response               | bin means=[-0.002, 0.05, 0.061]                | JT z=1.84 p=0.0327 | FAIL        |
| H3           | recovery                    | peak dip=0.579@d17 half-life=3                 | dip_CI>0=True      | FAIL        |
| H4           | flat-recovery->withdrawal   | HR=1.132                                       | p=0.1685           | FAIL        |
| H5           | execution-choice decomp     | quantity g=0.057 p=0.0012; comp shift p=0.0000 | q=True,c=True      | PASS        |
| H6           | heterogeneity (exploratory) | rho(prior_ed,effect)=0.000                     | p=0.9891           | exploratory |
