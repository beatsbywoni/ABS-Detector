# D10 robustness battery (m1-m6)

| module            | desc                    |   H1_g | CI95              |   n_students |
|:------------------|:------------------------|-------:|:------------------|-------------:|
| m3_full_bootstrap | all events              |  0.012 | [-0.004,0.029]    |        12606 |
| m2_LOO_drop_AAA   | module left out         |  0.01  | [-0.008,0.028]    |        12207 |
| m2_LOO_drop_BBB   | module left out         |  0.025 | [0.009,0.043]     |         9606 |
| m2_LOO_drop_CCC   | module left out         |  0.002 | [-0.015,0.020]    |        11973 |
| m2_LOO_drop_DDD   | module left out         |  0.018 | [-0.001,0.039]    |         9618 |
| m2_LOO_drop_EEE   | module left out         |  0.015 | [-0.006,0.033]    |        11379 |
| m2_LOO_drop_FFF   | module left out         |  0.012 | [-0.010,0.032]    |         9303 |
| m2_LOO_drop_GGG   | module left out         |  0.012 | [-0.006,0.031]    |        11969 |
| m5_cohort_2013    | presentation year       | -0.017 | [-0.042,0.007]    |         6009 |
| m5_cohort_2014    | presentation year       |  0.039 | [0.014,0.063]     |         6882 |
| m6_positive_shock | discriminant (expect~0) | -0.016 | [-0.037,0.005] OK |         8328 |
| m1_E2_sd1.0_gd0   | event-def sweep         |  0.106 | [0.068,0.152]     |         2412 |
| m1_E1_sd0.5_gd0   | event-def sweep         |  0.014 | [-0.003,0.032]    |        13111 |
| m1_E1_sd1.5_gd0   | event-def sweep         |  0.021 | [0.003,0.039]     |        11221 |
| m1_E1_sd1.0_gd7   | event-def sweep         |  0.003 | [-0.014,0.020]    |        12606 |
| m1_E1_sd1.0_gd14  | event-def sweep         |  0.019 | [0.001,0.036]     |        12606 |
