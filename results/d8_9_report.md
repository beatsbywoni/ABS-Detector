# D8-9 — H1-H6 confirmatory tests

## H1  paired g=0.012 CI[-0.005,0.030]  perm_p=0.0846  n_students=12606  -> FAIL

## H2  dose bin means=[0.001, 0.0, 0.042]  JT z=3.04 p=0.0012 monotone=False -> FAIL

## H3  peak dip=0.511 @ day16 (SE0.013); half-life~nand; recovered_by_wk2=False -> FAIL

## H4  HR(flat_recovery)=1.322  p=0.0000 (n=15551) -> PASS

## H5  quantity g=0.005 perm_p=0.3011; composition shift p=0.9152 -> FAIL

## H6 (exploratory)  Spearman rho(prior_ed, event-placebo diff)=0.005 p=0.5829


## Verdict table

| hypothesis   | claim                       | estimate                                       | test               | verdict     |
|:-------------|:----------------------------|:-----------------------------------------------|:-------------------|:------------|
| H1           | post-setback disengagement  | g=0.012 [-0.005,0.030]                         | perm p=0.0846      | FAIL        |
| H2           | dose-response               | bin means=[0.001, 0.0, 0.042]                  | JT z=3.04 p=0.0012 | FAIL        |
| H3           | recovery                    | peak dip=0.511@d16 half-life=nan               | dip_CI>0=True      | FAIL        |
| H4           | flat-recovery->withdrawal   | HR=1.322                                       | p=0.0000           | PASS        |
| H5           | execution-choice decomp     | quantity g=0.005 p=0.3011; comp shift p=0.9152 | q=False,c=False    | FAIL        |
| H6           | heterogeneity (exploratory) | rho(prior_ed,effect)=0.005                     | p=0.5829           | exploratory |
