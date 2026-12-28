# Within-context reproducibility of the failure signature (R2 analysis)

Outcome: disengagement composite (placebo-SD units). Effect: event minus placebo within each context, student-cluster-robust SE. Pooling: DerSimonian-Laird random effects; prediction interval uses t(k-2). Contexts with fewer than the minimum event/placebo windows are reported but not pooled.


## E2 objective failure (score < 40)

Full-pooling (single cluster-robust OLS over all windows): b = 0.036 (SE 0.022), 95% CI [-0.007, 0.080]

### U1 module: k = 7 eligible contexts (>= 30 event and placebo windows; 0 smaller contexts listed in CSV but not pooled)

- No-pooling: median b = 0.109 (IQR 0.054 to 0.246); 7/7 positive (100%); 4 individually significant positive, 0 significant negative; 5/7 at or above the preregistered floor (0.05); sign test p = 7.81e-03
- Partial-pooling (random effects): mean b = 0.144, 95% CI [0.054, 0.234]; tau = 0.101 (tau^2 = 0.01021); I^2 = 82.9%; Q(6) = 35.2, p = 3.99e-06
- **95% prediction interval for a new context: [-0.141, 0.429]**
- Leave-one-context-out RE mean range: [0.108, 0.173]

| context | n_event | n_placebo | n_students | b | 95% CI | p | g |
|---|---|---|---|---|---|---|---|
| DDD | 1763 | 15845 | 4176 | 0.013 | [-0.031, 0.058] | 0.554 | 0.020 |
| EEE | 118 | 5468 | 2043 | 0.039 | [-0.080, 0.158] | 0.519 | 0.059 |
| BBB | 523 | 20410 | 5346 | 0.069 | [-0.182, 0.320] | 0.593 | 0.067 |
| FFF | 923 | 17577 | 5425 | 0.109 | [0.045, 0.172] | 0.001 | 0.163 |
| CCC | 423 | 4318 | 1831 | 0.187 | [0.113, 0.260] | 0.000 | 0.262 |
| AAA | 77 | 2365 | 646 | 0.304 | [0.108, 0.500] | 0.002 | 0.435 |
| GGG | 121 | 3431 | 1882 | 0.425 | [0.233, 0.617] | 0.000 | 0.381 |

### U2 module-presentation: k = 22 eligible contexts (>= 30 event and placebo windows; 0 smaller contexts listed in CSV but not pooled)

- No-pooling: median b = 0.115 (IQR 0.055 to 0.244); 18/22 positive (82%); 9 individually significant positive, 0 significant negative; 17/22 at or above the preregistered floor (0.05); sign test p = 2.17e-03
- Partial-pooling (random effects): mean b = 0.123, 95% CI [0.074, 0.172]; tau = 0.080 (tau^2 = 0.00642); I^2 = 57.0%; Q(21) = 48.8, p = 0.000531
- **95% prediction interval for a new context: [-0.052, 0.298]**
- Leave-one-context-out RE mean range: [0.112, 0.133]
- Exploratory meta-regression (weights 1/(se^2+tau^2)):
    - failure base rate in context: slope = -1.418 (p = 0.065); Spearman rho = -0.26 (p = 0.248); k = 22
    - domain: Social sciences mean b = 0.253 (k=9) vs STEM 0.079 (k=13); Welch/Student t p = 0.011

| context | n_event | n_placebo | n_students | b | 95% CI | p | g |
|---|---|---|---|---|---|---|---|
| BBB|2013B | 166 | 4668 | 1222 | -0.139 | [-0.870, 0.593] | 0.710 | -0.116 |
| EEE|2014B | 38 | 1204 | 464 | -0.032 | [-0.230, 0.165] | 0.749 | -0.054 |
| DDD|2014J | 412 | 5193 | 1326 | -0.024 | [-0.122, 0.074] | 0.630 | -0.034 |
| DDD|2014B | 367 | 2696 | 793 | -0.017 | [-0.122, 0.088] | 0.753 | -0.024 |
| DDD|2013B | 411 | 3086 | 892 | 0.040 | [-0.033, 0.113] | 0.279 | 0.070 |
| BBB|2014B | 113 | 4165 | 1085 | 0.054 | [-0.297, 0.405] | 0.763 | 0.054 |
| FFF|2013J | 335 | 5180 | 1669 | 0.058 | [-0.055, 0.170] | 0.317 | 0.083 |
| DDD|2013J | 573 | 4870 | 1334 | 0.059 | [-0.020, 0.139] | 0.145 | 0.088 |
| EEE|2014J | 36 | 2254 | 841 | 0.060 | [-0.208, 0.327] | 0.663 | 0.086 |
| EEE|2013J | 44 | 2010 | 752 | 0.084 | [-0.071, 0.239] | 0.286 | 0.128 |
| FFF|2013B | 176 | 3959 | 1244 | 0.099 | [-0.012, 0.211] | 0.080 | 0.162 |
| FFF|2014B | 177 | 3263 | 1063 | 0.130 | [-0.052, 0.311] | 0.161 | 0.189 |
| CCC|2014J | 264 | 2652 | 1140 | 0.151 | [0.061, 0.240] | 0.001 | 0.207 |
| FFF|2014J | 235 | 5175 | 1606 | 0.172 | [0.069, 0.276] | 0.001 | 0.264 |
| BBB|2013J | 128 | 6096 | 1523 | 0.198 | [0.018, 0.378] | 0.031 | 0.208 |
| AAA|2013J | 33 | 1234 | 345 | 0.229 | [-0.113, 0.572] | 0.190 | 0.332 |
| CCC|2014B | 159 | 1666 | 710 | 0.248 | [0.133, 0.364] | 0.000 | 0.359 |
| BBB|2014J | 116 | 5481 | 1586 | 0.270 | [0.089, 0.450] | 0.003 | 0.295 |
| AAA|2014J | 44 | 1131 | 318 | 0.347 | [0.119, 0.574] | 0.003 | 0.490 |
| GGG|2013J | 49 | 1335 | 738 | 0.347 | [0.029, 0.666] | 0.033 | 0.250 |
| GGG|2014B | 33 | 1112 | 610 | 0.481 | [0.125, 0.836] | 0.008 | 0.518 |
| GGG|2014J | 39 | 984 | 537 | 0.487 | [0.166, 0.809] | 0.003 | 0.565 |

### U3 module-presentation-assessment: k = 63 eligible contexts (>= 20 event and placebo windows; 21 smaller contexts listed in CSV but not pooled)

- No-pooling: median b = 0.117 (IQR 0.041 to 0.215); 53/63 positive (84%); 19 individually significant positive, 1 significant negative; 44/63 at or above the preregistered floor (0.05); sign test p = 1.69e-08
- Partial-pooling (random effects): mean b = 0.118, 95% CI [0.082, 0.154]; tau = 0.085 (tau^2 = 0.00719); I^2 = 38.6%; Q(62) = 101.0, p = 0.00128
- **95% prediction interval for a new context: [-0.055, 0.291]**
- Leave-one-context-out RE mean range: [0.111, 0.123]
- Exploratory meta-regression (weights 1/(se^2+tau^2)):
    - failure base rate in context: slope = -0.642 (p = 0.051); Spearman rho = -0.27 (p = 0.032); k = 63
    - assessment weight (%): slope = -0.001 (p = 0.644); Spearman rho = -0.01 (p = 0.956); k = 63
    - relative position of assessment in module: slope = +0.041 (p = 0.585); Spearman rho = +0.08 (p = 0.553); k = 63
    - assessment day: slope = +0.000 (p = 0.607); Spearman rho = +0.09 (p = 0.495); k = 63
    - domain: Social sciences mean b = 0.135 (k=19) vs STEM 0.088 (k=44); Welch/Student t p = 0.576


## E1 relative underperformance (preregistered primary)

Full-pooling (single cluster-robust OLS over all windows): b = 0.014 (SE 0.007), 95% CI [0.001, 0.028]

### U1 module: k = 7 eligible contexts (>= 30 event and placebo windows; 0 smaller contexts listed in CSV but not pooled)

- No-pooling: median b = 0.069 (IQR 0.017 to 0.116); 6/7 positive (86%); 4 individually significant positive, 0 significant negative; 4/7 at or above the preregistered floor (0.05); sign test p = 6.25e-02
- Partial-pooling (random effects): mean b = 0.065, 95% CI [0.020, 0.109]; tau = 0.055 (tau^2 = 0.00305); I^2 = 91.3%; Q(6) = 69.3, p = 5.58e-13
- **95% prediction interval for a new context: [-0.089, 0.218]**
- Leave-one-context-out RE mean range: [0.047, 0.078]

| context | n_event | n_placebo | n_students | b | 95% CI | p | g |
|---|---|---|---|---|---|---|---|
| DDD | 6625 | 10983 | 4176 | -0.006 | [-0.028, 0.015] | 0.560 | -0.010 |
| EEE | 2444 | 3142 | 2043 | 0.017 | [-0.018, 0.052] | 0.347 | 0.026 |
| BBB | 5248 | 15685 | 5346 | 0.017 | [-0.020, 0.054] | 0.374 | 0.017 |
| FFF | 6558 | 11942 | 5425 | 0.069 | [0.048, 0.090] | 0.000 | 0.105 |
| AAA | 602 | 1840 | 646 | 0.099 | [0.030, 0.168] | 0.005 | 0.142 |
| GGG | 961 | 2591 | 1882 | 0.134 | [0.060, 0.208] | 0.000 | 0.121 |
| CCC | 2081 | 2660 | 1831 | 0.152 | [0.113, 0.190] | 0.000 | 0.215 |

### U2 module-presentation: k = 22 eligible contexts (>= 30 event and placebo windows; 0 smaller contexts listed in CSV but not pooled)

- No-pooling: median b = 0.052 (IQR -0.001 to 0.102); 16/22 positive (73%); 9 individually significant positive, 0 significant negative; 11/22 at or above the preregistered floor (0.05); sign test p = 2.62e-02
- Partial-pooling (random effects): mean b = 0.051, 95% CI [0.024, 0.078]; tau = 0.056 (tau^2 = 0.00312); I^2 = 79.8%; Q(21) = 104.2, p = 5.27e-13
- **95% prediction interval for a new context: [-0.069, 0.171]**
- Leave-one-context-out RE mean range: [0.043, 0.056]
- Exploratory meta-regression (weights 1/(se^2+tau^2)):
    - failure base rate in context: slope = +0.002 (p = 0.990); Spearman rho = -0.03 (p = 0.911); k = 22
    - domain: Social sciences mean b = 0.068 (k=9) vs STEM 0.046 (k=13); Welch/Student t p = 0.471

| context | n_event | n_placebo | n_students | b | 95% CI | p | g |
|---|---|---|---|---|---|---|---|
| BBB|2013B | 1175 | 3659 | 1222 | -0.061 | [-0.175, 0.054] | 0.298 | -0.051 |
| DDD|2014B | 1237 | 1826 | 793 | -0.038 | [-0.090, 0.014] | 0.157 | -0.054 |
| BBB|2013J | 1536 | 4688 | 1523 | -0.031 | [-0.086, 0.025] | 0.280 | -0.032 |
| EEE|2014J | 1000 | 1290 | 841 | -0.017 | [-0.074, 0.039] | 0.547 | -0.025 |
| DDD|2013B | 1353 | 2144 | 892 | -0.006 | [-0.045, 0.034] | 0.773 | -0.010 |
| DDD|2014J | 1886 | 3719 | 1326 | -0.003 | [-0.044, 0.038] | 0.902 | -0.004 |
| FFF|2013J | 1910 | 3605 | 1669 | 0.004 | [-0.036, 0.044] | 0.833 | 0.006 |
| DDD|2013J | 2149 | 3294 | 1334 | 0.016 | [-0.023, 0.055] | 0.428 | 0.024 |
| EEE|2013J | 824 | 1230 | 752 | 0.039 | [-0.021, 0.098] | 0.202 | 0.059 |
| EEE|2014B | 620 | 622 | 464 | 0.041 | [-0.028, 0.110] | 0.242 | 0.069 |
| BBB|2014B | 993 | 3285 | 1085 | 0.046 | [-0.031, 0.123] | 0.237 | 0.047 |
| GGG|2014J | 251 | 772 | 537 | 0.057 | [-0.067, 0.182] | 0.369 | 0.066 |
| FFF|2013B | 1510 | 2625 | 1244 | 0.066 | [0.025, 0.107] | 0.002 | 0.108 |
| BBB|2014J | 1544 | 4053 | 1586 | 0.079 | [0.023, 0.135] | 0.005 | 0.087 |
| AAA|2013J | 304 | 963 | 345 | 0.091 | [-0.007, 0.189] | 0.068 | 0.132 |
| FFF|2014B | 1356 | 2084 | 1063 | 0.095 | [0.046, 0.144] | 0.000 | 0.139 |
| AAA|2014J | 298 | 877 | 318 | 0.104 | [0.007, 0.202] | 0.036 | 0.147 |
| FFF|2014J | 1782 | 3628 | 1606 | 0.116 | [0.079, 0.153] | 0.000 | 0.179 |
| CCC|2014B | 811 | 1014 | 710 | 0.118 | [0.057, 0.180] | 0.000 | 0.172 |
| GGG|2013J | 389 | 995 | 738 | 0.143 | [0.012, 0.274] | 0.033 | 0.104 |
| CCC|2014J | 1270 | 1646 | 1140 | 0.172 | [0.123, 0.220] | 0.000 | 0.239 |
| GGG|2014B | 321 | 824 | 610 | 0.186 | [0.063, 0.309] | 0.003 | 0.201 |

### U3 module-presentation-assessment: k = 84 eligible contexts (>= 20 event and placebo windows; 0 smaller contexts listed in CSV but not pooled)

- No-pooling: median b = 0.045 (IQR 0.002 to 0.106); 64/84 positive (76%); 24 individually significant positive, 1 significant negative; 40/84 at or above the preregistered floor (0.05); sign test p = 7.92e-07
- Partial-pooling (random effects): mean b = 0.056, 95% CI [0.039, 0.072]; tau = 0.051 (tau^2 = 0.00262); I^2 = 48.2%; Q(83) = 160.1, p = 7.98e-07
- **95% prediction interval for a new context: [-0.048, 0.159]**
- Leave-one-context-out RE mean range: [0.053, 0.058]
- Exploratory meta-regression (weights 1/(se^2+tau^2)):
    - failure base rate in context: slope = +0.024 (p = 0.727); Spearman rho = +0.18 (p = 0.106); k = 84
    - assessment weight (%): slope = +0.000 (p = 0.915); Spearman rho = +0.04 (p = 0.718); k = 84
    - relative position of assessment in module: slope = +0.049 (p = 0.123); Spearman rho = +0.09 (p = 0.412); k = 84
    - assessment day: slope = +0.000 (p = 0.151); Spearman rho = +0.07 (p = 0.506); k = 84
    - domain: Social sciences mean b = 0.059 (k=33) vs STEM 0.053 (k=51); Welch/Student t p = 0.755

## E2 objective failure -- paired within-student d_z per context (manuscript's headline estimator)

Full-pooling paired d_z (as in the manuscript): 0.106 [0.067, 0.151], n_students = 2,412

### U1 module: k = 7 (>= 20 paired students)
- No-pooling: median d_z = 0.099 (IQR 0.074 to 0.146); 6/7 positive (86%); 2 significant positive, 0 significant negative; 6/7 at/above floor 0.05; sign test p = 6.25e-02
- Partial-pooling RE mean d_z = 0.097 [0.057, 0.138]; tau = 0.000; I^2 = 0.0%; Q(6) = 3.74, p = 0.712
- **95% prediction interval: [0.045, 0.150]**; leave-one-out RE range [0.092, 0.103]

| context | n_pairs | d_z | 95% bootstrap CI |
|---|---|---|---|
| EEE | 97 | -0.039 | [-0.253, 0.152] |
| CCC | 199 | 0.061 | [-0.077, 0.212] |
| BBB | 362 | 0.087 | [-0.012, 0.187] |
| DDD | 1053 | 0.099 | [0.040, 0.163] |
| FFF | 559 | 0.114 | [0.026, 0.218] |
| AAA | 53 | 0.177 | [-0.101, 0.483] |
| GGG | 70 | 0.227 | [-0.010, 0.500] |

### U2 module-presentation: k = 22 (>= 20 paired students)
- No-pooling: median d_z = 0.109 (IQR 0.045 to 0.170); 18/22 positive (82%); 3 significant positive, 0 significant negative; 15/22 at/above floor 0.05; sign test p = 2.17e-03
- Partial-pooling RE mean d_z = 0.096 [0.056, 0.136]; tau = 0.000; I^2 = 0.0%; Q(21) = 12.96, p = 0.91
- **95% prediction interval: [0.054, 0.139]**; leave-one-out RE range [0.089, 0.104]
- domain: Social sciences 0.149 vs STEM 0.065, p = 0.056

| context | n_pairs | d_z | 95% bootstrap CI |
|---|---|---|---|
| EEE|2013J | 36 | -0.107 | [-0.422, 0.228] |
| EEE|2014J | 30 | -0.045 | [-0.546, 0.264] |
| BBB|2014B | 78 | -0.041 | [-0.257, 0.178] |
| BBB|2014J | 89 | -0.027 | [-0.237, 0.184] |
| DDD|2013B | 241 | 0.025 | [-0.103, 0.153] |
| CCC|2014J | 123 | 0.045 | [-0.133, 0.223] |
| FFF|2013B | 123 | 0.047 | [-0.132, 0.226] |
| EEE|2014B | 31 | 0.063 | [-0.337, 0.381] |
| FFF|2014B | 106 | 0.063 | [-0.104, 0.452] |
| CCC|2014B | 75 | 0.072 | [-0.140, 0.289] |
| AAA|2013J | 24 | 0.108 | [-0.278, 0.583] |
| DDD|2013J | 347 | 0.110 | [0.006, 0.230] |
| DDD|2014J | 273 | 0.112 | [-0.001, 0.252] |
| FFF|2013J | 200 | 0.116 | [-0.027, 0.299] |
| DDD|2014B | 215 | 0.140 | [-0.001, 0.293] |
| BBB|2013J | 93 | 0.159 | [-0.047, 0.371] |
| GGG|2014B | 20 | 0.174 | [-0.271, 0.749] |
| FFF|2014J | 146 | 0.205 | [0.036, 0.386] |
| BBB|2013B | 105 | 0.214 | [0.054, 0.401] |
| GGG|2013J | 28 | 0.233 | [-0.119, 0.768] |
| AAA|2014J | 29 | 0.244 | [-0.120, 0.658] |
| GGG|2014J | 22 | 0.273 | [-0.146, 0.785] |


## E1 relative underperformance -- paired within-student d_z per context (manuscript's headline estimator)

Full-pooling paired d_z (as in the manuscript): 0.012 [-0.004, 0.029], n_students = 12,606

### U1 module: k = 7 (>= 20 paired students)
- No-pooling: median d_z = 0.014 (IQR -0.004 to 0.057); 5/7 positive (71%); 2 significant positive, 0 significant negative; 2/7 at/above floor 0.05; sign test p = 2.27e-01
- Partial-pooling RE mean d_z = 0.032 [-0.010, 0.073]; tau = 0.048; I^2 = 80.2%; Q(6) = 30.28, p = 3.48e-05
- **95% prediction interval: [-0.104, 0.167]**; leave-one-out RE range [0.005, 0.043]

| context | n_pairs | d_z | 95% bootstrap CI |
|---|---|---|---|
| BBB | 3013 | -0.019 | [-0.050, 0.018] |
| EEE | 1381 | -0.012 | [-0.070, 0.040] |
| DDD | 3179 | 0.005 | [-0.030, 0.038] |
| GGG | 644 | 0.014 | [-0.067, 0.096] |
| FFF | 3389 | 0.019 | [-0.014, 0.055] |
| AAA | 399 | 0.094 | [0.002, 0.199] |
| CCC | 1019 | 0.166 | [0.105, 0.230] |

### U2 module-presentation: k = 22 (>= 20 paired students)
- No-pooling: median d_z = 0.025 (IQR -0.014 to 0.047); 14/22 positive (64%); 2 significant positive, 1 significant negative; 5/22 at/above floor 0.05; sign test p = 1.43e-01
- Partial-pooling RE mean d_z = 0.020 [-0.008, 0.048]; tau = 0.050; I^2 = 59.7%; Q(21) = 52.17, p = 0.000181
- **95% prediction interval: [-0.089, 0.129]**; leave-one-out RE range [0.008, 0.025]
- domain: Social sciences 0.010 vs STEM 0.031, p = 0.479

| context | n_pairs | d_z | 95% bootstrap CI |
|---|---|---|---|
| BBB|2013B | 689 | -0.070 | [-0.143, -0.002] |
| EEE|2014J | 582 | -0.062 | [-0.147, 0.019] |
| GGG|2014J | 181 | -0.062 | [-0.196, 0.073] |
| FFF|2013J | 1007 | -0.061 | [-0.120, 0.003] |
| BBB|2013J | 899 | -0.030 | [-0.094, 0.036] |
| BBB|2014B | 603 | -0.015 | [-0.087, 0.068] |
| DDD|2014B | 575 | -0.009 | [-0.095, 0.072] |
| DDD|2013J | 1031 | -0.006 | [-0.067, 0.056] |
| DDD|2013B | 677 | 0.000 | [-0.073, 0.076] |
| EEE|2013J | 486 | 0.014 | [-0.078, 0.100] |
| FFF|2013B | 784 | 0.025 | [-0.046, 0.091] |
| GGG|2014B | 204 | 0.026 | [-0.110, 0.168] |
| BBB|2014J | 836 | 0.030 | [-0.032, 0.098] |
| EEE|2014B | 317 | 0.035 | [-0.076, 0.142] |
| DDD|2014J | 968 | 0.038 | [-0.022, 0.104] |
| GGG|2013J | 260 | 0.046 | [-0.070, 0.167] |
| FFF|2014B | 651 | 0.048 | [-0.028, 0.158] |
| AAA|2013J | 202 | 0.074 | [-0.058, 0.212] |
| FFF|2014J | 982 | 0.077 | [0.017, 0.140] |
| AAA|2014J | 203 | 0.096 | [-0.034, 0.247] |
| CCC|2014B | 393 | 0.097 | [-0.005, 0.190] |
| CCC|2014J | 629 | 0.209 | [0.133, 0.293] |
