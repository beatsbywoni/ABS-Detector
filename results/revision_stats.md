# Revision analyses (A1–A8) — real OULAD derived data

## A1. E1 component decomposition + pure relative-underperformance re-estimate
- E1 event windows: 24,519
- below-own-mean only (relative underperformance, passed): 20,571 (83.9%)
- below-40 only (fail, not below own mean): 632 (2.6%)
- both (below own mean AND fail): 3,316 (13.5%)
- overlap (both / all fails): 3316/3948 = 84.0% of fails are also below own mean
- **Pure relative underperformance (below own mean, NOT fail) vs placebo**: g = -0.000 [-0.020, 0.018], permutation p = 0.5075, n_students = 11,645

## A2. Continuous dose–response + threshold-discontinuity at the pass mark
- Continuous model composite ~ shock_mag + shock_mag^2 (student-clustered SE):
    linear b = 0.0015 (p = 0.1992); quadratic b = 0.0015 (p = 0.0000)
- Threshold step at score<40, controlling the continuous trend: b(below40) = -0.0048, 95% CI [-0.0545, 0.0450], p = 0.8513
    -> interpretation: if the step is small/CI includes 0 once the smooth trend is controlled, the larger E2 effect is consistent with severity/selection rather than a discontinuous mechanism at 40.
- binned dose–response saved -> results/revision_A2_doseresponse.csv

## A3. Component-level effects + composite weighting sensitivity
- E1: magnitude-drop component g = 0.005 [-0.012, 0.022]; latency component g = 0.015 [-0.002, 0.033]
- E2: magnitude-drop component g = 0.057 [0.020, 0.106]; latency component g = 0.113 [0.073, 0.156]
- Weighting sensitivity for E1 (composite = w·magnitude + (1−w)·latency):
    w(magnitude)=1.0: g = 0.005 [-0.012, 0.022]
    w(magnitude)=0.7: g = 0.009 [-0.007, 0.027]
    w(magnitude)=0.5: g = 0.012 [-0.004, 0.029]
    w(magnitude)=0.3: g = 0.014 [-0.002, 0.032]
    w(magnitude)=0.0: g = 0.015 [-0.002, 0.033]

## A4. Statistical dependence and effective sample size
- E1: unique students with >=1 event = 14,657; placebo unique students = 18,254; modules = 7; module×presentation = 22
    events per student: mean = 1.67, median = 1, IQR = [1, 2], max = 8
- E2: unique students with >=1 event = 2,791; placebo unique students = 19,926; modules = 7; module×presentation = 22
    events per student: mean = 1.41, median = 1, IQR = [1, 2], max = 7
- E1 event−placebo composite difference, student-cluster-robust OLS: b = 0.0144, 95% CI [0.0012, 0.0276], p = 0.0319 (vs naive ignoring clustering — clustered SE is the honest effective-sample inference)

## A5. Cox model for withdrawal (H4): HR, 95% CI, PH check, power
- E1: HR(flat recovery) = 1.322, 95% CI [1.199, 1.456], p = 0.000; withdrawals n = 1661/15534; PH global test p = 0.000
- E2: HR(flat recovery) = 1.132, 95% CI [0.949, 1.351], p = 0.169; withdrawals n = 493/2854; PH global test p = 0.240
  -> a non-significant HR with a CI that includes both null and modest effects is 'no evidence of prediction', not evidence of no relationship.

## A6. Compositional analysis of activity shares (ILR + within-student Hotelling T2)
- E1: within-student ILR composition shift (event−placebo), one-sample Hotelling T² on 12,606 students: T² = 5.01, F = 2.50, p = 8.19e-02 (omnibus, respects the sum-to-one constraint).
    per-component (Holm-corrected, reported only alongside the omnibus): content p=0.188, forum p=0.791, admin p=0.00238
- E2: within-student ILR composition shift (event−placebo), one-sample Hotelling T² on 2,412 students: T² = 19.89, F = 9.94, p = 5.03e-05 (omnibus, respects the sum-to-one constraint).
    per-component (Holm-corrected, reported only alongside the omnibus): content p=0.282, forum p=3.05e-19, admin p=4.09e-05

## A7. Positive- vs negative-shock comparability
- negative-shock (event) n = 24,519, unique students = 14,657; positive-shock n = 13,957, unique students = 10,017
- |shock magnitude|: negative mean = 2.905 (SD 2.213); positive mean = 2.587 (SD 2.763)
- term phase (event day): negative mean = 112; positive mean = 103; KS test day distribution p = 4.51e-107
- events per student: negative median = 1; positive median = 1

## A8. First-assessment cohort-expectation track
- first TMA per student×module (routed to the cohort-expectation track, excluded from the within-student E1/E2 analyses): 25,200 assessments across 22,692 students.
  -> reported as a scope limitation: the within-student instrument cannot score a student's very first assessment; this is a selection boundary discussed in Limitations.

