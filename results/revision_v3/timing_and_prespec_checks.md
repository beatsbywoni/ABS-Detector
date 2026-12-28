# Revision v3 - timing, sensitivity and pre-specification checks

## 0. Replication of the reported H1 contrasts from the variant table
- E2: composite 0.106 [0.065, 0.149], magnitude 0.057 [0.017, 0.103], latency 0.113 [0.074, 0.153]; students 2,412; event windows 3,948
- E1: composite 0.012 [-0.005, 0.030], magnitude 0.005 [-0.012, 0.022], latency 0.015 [-0.002, 0.032]; students 12,606; event windows 24,519

## 0b. Sample flow and descriptive counts
- students 28,785; enrolments 32,593
- enrolments with at least one TMA result: 24,820 (98,426 results)
- with at least one TMA result that has a score and a cut-off date: 24,788 (98,253 results)
- with at least two such results: 21,843; with exactly one (no window can be formed): 2,945
- analysed (click records, active period of 10 days or more, five or more ordinary days): 21,798 enrolments, 20,305 students; excluded at this step: 45
- TMA results in analysed enrolments: 95,160 = 21,798 first TMAs (not classified) + 73,362 windows
- windows with a score below the student's earlier mean and a pass: 36,322; with relative underperformance as defined and a pass: 20,571
- objective failures with a score above the student's earlier mean: 138; windows with one earlier TMA: 29.7%
- E1, students with both kinds of window (n = 12,606): mean daily clicks 7.12 in setback and 7.32 in comparison windows; latency 3.19 and 3.11 days
    all windows: clicks 6.55 and 7.77; latency 3.33 and 3.14
- E2, students with both kinds of window (n = 2,412): mean daily clicks 4.84 in setback and 5.61 in comparison windows; latency 3.97 and 3.29 days
    all windows: clicks 4.54 and 7.52; latency 3.98 and 3.16

## 1. Week-by-week contrast around the cut-off date (E2)
Fixed-effects estimate: difference in activity shortfall between failed and other assessments, enrolment and assessment fixed effects, student-clustered SE, in units of the SD of the measure over comparison windows (week +1). Positive = less activity around failed assessments.

| week | days from cut-off | fixed-effects estimate [95% CI] | paired d_z [95% CI] | mean daily clicks failed / other |
|---|---|---|---|---|
| -4 | -28 to -22 | 0.102 [0.067, 0.136] | 0.316 [0.266, 0.383] | 3.32 / 7.24 |
| -3 | -21 to -15 | 0.092 [0.060, 0.124] | 0.275 [0.232, 0.322] | 3.17 / 7.04 |
| -2 | -14 to -8 | 0.097 [0.068, 0.126] | 0.232 [0.154, 0.318] | 3.02 / 6.84 |
| -1 | -7 to -1 | 0.224 [0.193, 0.255] | 0.383 [0.341, 0.428] | 5.10 / 10.00 |
| +1 | 0 to 6 | 0.078 [0.035, 0.120] | 0.057 [0.017, 0.103] | 4.54 / 7.52 |
| +2 | 7 to 13 | 0.048 [0.014, 0.082] | -0.015 [-0.052, 0.027] | 3.73 / 6.51 |
| +3 | 14 to 20 | 0.051 [0.023, 0.078] | 0.041 [-0.000, 0.086] | 3.09 / 6.01 |
| +4 | 21 to 27 | 0.038 [0.006, 0.070] | -0.044 [-0.081, -0.004] | 3.60 / 6.33 |
| +5 | 28 to 34 | -0.008 [-0.037, 0.021] | 0.048 [0.008, 0.092] | 3.72 / 7.05 |

- Change from weeks -4..-2 to week +1 (fixed effects): -0.019 [-0.064, 0.026]
- Change from week -1 to week +1 (fixed effects): -0.146 [-0.197, -0.095]
- Composite (as reported) with enrolment and assessment fixed effects: b = 0.085 [0.050, 0.119], n = 73,362 windows
- Latency in days, fixed effects: 0.51 [0.27, 0.74]
- Mean daily clicks in the 7-day window, fixed effects: -0.82 [-1.20, -0.45]
- Cut-off day: failed assessments mean 134, other assessments 117
- Submitted after the cut-off date: failed 35.9%, other 17.3%; banked results: failed 0.8%, other 1.0%; scores of zero among failed: 149 (3.8%)
- Unregistration within 21 days after the cut-off: failed 2.0%, other 0.3%; windows from enrolments that end in withdrawal: failed 18.1%, other 5.6%

## 2. Sensitivity of the H1 contrast (paired g, 95% bootstrap CI)
- E2 within one enrolment: students 2361 (of 2412 with both kinds overall); with the enrolment as the unit d_z = 0.093 (n = 2434)
- E1 within one enrolment: students 12553 (of 12606 with both kinds overall); with the enrolment as the unit d_z = 0.015 (n = 13159)
| analysis | composite | activity shortfall | latency | students | setback windows |
|---|---|---|---|---|---|
| E2 as reported (cut-off date, days 0-6) | 0.106 [0.065, 0.149] | 0.057 [0.017, 0.103] | 0.113 [0.074, 0.153] | 2,412 | 3,948 |
| E2 window starts 7 days after the cut-off date | 0.082 [0.042, 0.122] | -0.015 [-0.052, 0.027] | 0.141 [0.103, 0.180] | 2,412 | 3,948 |
| E2 window starts 14 days after the cut-off date | 0.138 [0.098, 0.180] | 0.041 [-0.000, 0.086] | 0.185 [0.145, 0.223] | 2,412 | 3,948 |
| E2 window starts 21 days after the cut-off date | 0.063 [0.021, 0.104] | -0.044 [-0.081, -0.004] | 0.153 [0.115, 0.193] | 2,412 | 3,948 |
| E2 window starts 28 days after the cut-off date | 0.157 [0.116, 0.200] | 0.048 [0.008, 0.092] | 0.203 [0.164, 0.242] | 2,412 | 3,948 |
| E2 window starts 0 days after the student's submission date | 0.142 [0.101, 0.183] | 0.090 [0.047, 0.139] | 0.131 [0.090, 0.169] | 2,407 | 3,917 |
| E2 window starts 7 days after the student's submission date | 0.115 [0.075, 0.158] | -0.004 [-0.043, 0.039] | 0.181 [0.142, 0.221] | 2,407 | 3,917 |
| E2 window starts 14 days after the student's submission date | 0.154 [0.113, 0.195] | 0.034 [-0.007, 0.073] | 0.217 [0.177, 0.255] | 2,407 | 3,917 |
| E2 window starts 21 days after the student's submission date | 0.099 [0.059, 0.144] | -0.027 [-0.063, 0.014] | 0.194 [0.155, 0.234] | 2,407 | 3,917 |
| E2 excluding enrolments that end in withdrawal | 0.101 [0.058, 0.148] | 0.057 [0.014, 0.106] | 0.107 [0.067, 0.147] | 2,093 | 3,235 |
| E2 excluding windows with unregistration within 42 days | 0.104 [0.062, 0.147] | 0.053 [0.010, 0.099] | 0.112 [0.072, 0.152] | 2,312 | 3,727 |
| E2 excluding banked results | 0.122 [0.082, 0.164] | 0.075 [0.034, 0.120] | 0.120 [0.082, 0.157] | 2,407 | 3,917 |
| E2 excluding scores of zero | 0.094 [0.052, 0.138] | 0.050 [0.007, 0.095] | 0.101 [0.062, 0.140] | 2,346 | 3,799 |
| E2 assessments submitted by the cut-off date only | 0.079 [0.032, 0.128] | 0.038 [-0.009, 0.086] | 0.091 [0.042, 0.136] | 1,564 | 2,499 |
| E1 as reported | 0.012 [-0.005, 0.030] | 0.005 [-0.012, 0.022] | 0.015 [-0.002, 0.032] | 12,606 | 24,519 |
| E2 with activity shortfall on log1p daily clicks (pre-specified transform) | 0.172 [0.132, 0.214] | 0.182 [0.141, 0.224] | 0.113 [0.074, 0.153] | 2,412 | 3,948 |
| E1 with activity shortfall on log1p daily clicks (pre-specified transform) | 0.025 [0.008, 0.043] | 0.028 [0.011, 0.045] | 0.015 [-0.002, 0.032] | 12,606 | 24,519 |
| E1 with assessment-weighted prior mean (pre-specified) | 0.008 [-0.008, 0.026] | 0.001 [-0.016, 0.019] | 0.012 [-0.004, 0.031] | 12,895 | 23,901 |
| E1 with at least two prior assessments and no 5-point floor on the SD | 0.016 [-0.005, 0.037] | 0.008 [-0.012, 0.030] | 0.019 [-0.002, 0.041] | 8,783 | 16,440 |
| E2 comparison within the same enrolment only | 0.098 [0.057, 0.143] | 0.054 [0.012, 0.101] | 0.103 [0.063, 0.144] | 2,361 | 3,948 |
| E1 comparison within the same enrolment only | 0.013 [-0.004, 0.031] | 0.006 [-0.012, 0.025] | 0.015 [-0.002, 0.032] | 12,553 | 24,519 |

## 3. Linear mixed model for H1 (pre-specified model; random intercept for student, module-presentation fixed effects)
- E1: b = 0.025, 95% CI [0.013, 0.037], z = 4.13, two-sided p = 3.6e-05; windows 73,362; students 20,305
- E2: b = 0.084, 95% CI [0.058, 0.110], z = 6.38, two-sided p = 1.8e-10; windows 73,362; students 20,305

## 4. Relative engagement (clicks / own baseline) after failed and after other assessments (E2)
- day 0: failed 4.75 (SE 0.83); other 2.31 (SE 0.05)
- day 7: failed 1.36 (SE 0.10); other 1.10 (SE 0.02)
- day 14: failed 0.71 (SE 0.06); other 0.76 (SE 0.01)
- day 20: failed 0.76 (SE 0.06); other 0.78 (SE 0.01)
- days 0-6: failed 1.50 (SE 0.19); other 1.13 (SE 0.01)
- days 7-13: failed 0.77 (SE 0.03); other 0.83 (SE 0.01)
- days 14-20: failed 0.57 (SE 0.02); other 0.69 (SE 0.00)

## 5. Withdrawal (H4): model as reported and a landmark version
- E1: enrolments with at least one setback 15601; analysed 15534 (excluded: largest setback magnitude not positive, or baseline mean of zero so that relative activity is undefined)
- E1 as reported: HR = 1.32 [1.20, 1.46], p = 1.83e-08; withdrawals 1661/15534
    withdrawals with an end date earlier than 21 days after the last setback: 209 of 1661; of these, end date before the cut-off date of the last setback: 46
- E1 landmark (enrolments still registered 21 days after the cut-off date of the last setback; follow-up starts at that day, delayed entry): HR = 1.41 [1.27, 1.56], p = 1.59e-10; withdrawals 1435/14661
- E2: enrolments with at least one setback 2907; analysed 2854 (excluded: largest setback magnitude not positive, or baseline mean of zero so that relative activity is undefined)
- E2 as reported: HR = 1.13 [0.95, 1.35], p = 0.169; withdrawals 493/2854
    withdrawals with an end date earlier than 21 days after the last setback: 85 of 493; of these, end date before the cut-off date of the last setback: 10
- E2 landmark (enrolments still registered 21 days after the cut-off date of the last setback; follow-up starts at that day, delayed entry): HR = 1.20 [0.99, 1.46], p = 0.0639; withdrawals 404/2500

## 6. Activity proportions (H5): test as reported and restricted to windows with at least one click
- E1: windows without any click: setback 16.3%, comparison 15.0%
    as reported (all windows): T2 = 5.0, F = 2.5, p = 0.082, students 12,606; mean proportions content/forum/admin: setback 0.42/0.15/0.27, placebo 0.40/0.17/0.28
    windows with at least one click: T2 = 5.5, F = 2.7, p = 0.065, students 10,723; mean proportions content/forum/admin: setback 0.50/0.18/0.32, placebo 0.48/0.20/0.33
- E2: windows without any click: setback 20.1%, comparison 15.2%
    as reported (all windows): T2 = 19.9, F = 9.9, p = 5e-05, students 2,412; mean proportions content/forum/admin: setback 0.42/0.11/0.27, placebo 0.41/0.17/0.27
    windows with at least one click: T2 = 60.5, F = 30.2, p = 1.2e-13, students 1,935; mean proportions content/forum/admin: setback 0.53/0.13/0.34, placebo 0.48/0.20/0.32

## 7. Composite with other weights of activity shortfall (weight 0 = latency only, 1 = activity shortfall only)
- E1 d_z by weight: 0: 0.015; 0.25: 0.015; 0.5: 0.012; 0.75: 0.008; 1: 0.005
- E2 d_z by weight: 0: 0.113; 0.25: 0.115; 0.5: 0.106; 0.75: 0.084; 1: 0.057

