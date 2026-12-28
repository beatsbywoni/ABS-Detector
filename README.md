# ABS-Detector

Code, configuration and result tables for

> Jeong H. Relative underperformance, assessment failure and learning activity across seven distance-learning modules. PLOS ONE (under review, PONE-D-26-45358).

Archived release: version 3.0, doi: [10.5281/zenodo.25703541](https://doi.org/10.5281/zenodo.25703541). Source: https://github.com/beatsbywoni/ABS-Detector. The analysis plan and configuration deposited before the analysis, and the v2 files, remain unchanged at doi: [10.17605/OSF.IO/8BN3J](https://doi.org/10.17605/OSF.IO/8BN3J).

ABS-Detector (Academic-setback Behavioural-Signature Detector) compares each student's click activity in the week beginning on the cut-off date of an assessment that was a setback with the same student's activity in the same week of other assessments. It was applied to the Open University Learning Analytics Dataset (OULAD). The difference it estimates is found around failed assessments; the article does not claim that it measures academic buoyancy or that it is a response to failure.

## Contents

| Path | Content |
|---|---|
| `prereg/` | Analysis plan and configuration file as deposited on the Open Science Framework on 15 June 2026 (doi: 10.17605/OSF.IO/8BN3J), unchanged |
| `src/collect/` | Download of OULAD, integrity checks, conversion to parquet |
| `src/features/build_features.py` | Setbacks, windows, baseline, measures, composite (the main pipeline) |
| `src/features/build_window_variants.py` | The same windows with alternative anchors and offsets (v3) |
| `src/analysis/test_hypotheses.py` | Pre-specified hypotheses H1 to H6 |
| `src/analysis/revision_analyses.py` | Analyses added in the first review (components, continuous model, cluster-robust estimates, Cox details, activity proportions) |
| `src/analysis/context_reproducibility.py`, `postrun_checks.py` | Within-setting reproducibility (Table 4, Fig 3, S1 and S2 Tables) |
| `src/analysis/timing_and_prespec_checks.py` | Timing, sensitivity and pre-specification checks (S3 and S4 Tables, Fig 4) |
| `src/robustness/` | Pre-specified robustness checks (S1 Fig) |
| `src/figures/` | Figs 1, 2 and 5, S1 Fig (Fig 4 is written by `timing_and_prespec_checks.py`) |
| `src/manuscript/` | Formatting helpers for the manuscript files |
| `_shared/p1lib.py` | Paired effect size, bootstrap, permutation test, trend test |
| `results/` | Output of the reported run: `supporting_tables/` (S1 to S5 Tables), `context_reproducibility/`, `revision_v3/`, `m_battery.csv`, `changes_v1_to_v2.csv` |
| `manuscript/figures/` | Figures as produced by the scripts |
| `data_manifest.md` | SHA-256 of the source files and the record of access |
| `environment.txt`, `requirements.txt` | Software versions |

## Reproduction

```bash
pip install -r requirements.txt
bash src/collect/download_oulad.sh     # fetches OULAD into data_raw/
bash run_all.sh                        # roughly half an hour on a laptop
```

`run_all.sh` runs every step in order and writes all tables and figures. Seeds are fixed. Bootstrap intervals can differ in the third decimal place between scripts that use different numbers of resamples (the number is stated in each script).

The data are not redistributed. OULAD: Kuzilek J, Hlosta M, Zdrahal Z. Open University Learning Analytics dataset. Sci Data. 2017;4:170171 (CC BY 4.0).

## Variable names

The code keeps the names used when it was written. In the article, `event` is a setback window, `placebo` a comparison window, `shock_mag` setback magnitude, `disengage_mag` and `mag_*` activity shortfall, `paired g` or `g` the effect size d_z, `context` a setting, and `E1`/`E2` the confirmatory definition and objective failure, which the plan listed as a robustness definition.

## What was and was not pre-specified

`prereg/` was deposited on 15 June 2026. According to the author's local records the data were downloaded later on the same day; these records cannot be verified independently. The plan is kept exactly as deposited, including notes that are no longer current (target journal, wording of the AI-use statement). The deposit is a public project, not a registry registration. `results/supporting_tables/S5_Table_differences_from_analysis_plan.csv` lists every respect in which the analysis departs from the plan. The within-setting analysis and everything in `timing_and_prespec_checks.py` were added during peer review.

## Licence

Code: MIT. Tables, figures and documentation: CC BY 4.0. See `LICENSE`.

## Use of generative AI

A large language model (Claude, Anthropic) was used under the author's direction to write and restructure the code and to draft documentation. The author reviewed the code and checked the results.

## Figure files

| File in `manuscript/figures/` | Figure in the article |
|---|---|
| `fig2_recovery_curve.png` | Fig 1 |
| `fig3_dose_response.png` | Fig 2 |
| `fig1_context_reproducibility.png` | Fig 3 |
| `figS1_event_time_profile.png` | Fig 4 |
| `fig4_composition.png` | Fig 5 |
| `fig5_robustness_forest.png` | S1 Fig |

Files in `results/context_reproducibility/` keep the labels of the code (`event`, `placebo`, `g`, "preregistered primary" for E1).

## Reproduction check

On 28 December 2026 the scripts of this release were run in a clean directory from the tables written by `load_oulad.py` (`data_derived/*.parquet`) to the end of `run_all.sh`. Every table in `results/` and every derived window table was identical to the ones used for the article. `load_oulad.py` itself is unchanged since v2. `S5_Table_differences_from_analysis_plan.csv` is a documentation table written by hand; all other tables are written by the scripts.
