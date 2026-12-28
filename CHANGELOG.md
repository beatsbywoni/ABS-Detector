# Change log

## v3.0 (28 December 2026; revision of PONE-D-26-45358; doi: 10.5281/zenodo.25703541)
- **Correction.** In the analysis at the level of individual assessments, an assessment was identified by the student's own count of submitted tutor-marked assessments. When a student had skipped an assignment, later assignments were grouped with the wrong assessment. `build_features.py` now stores `id_assessment` for every window, and `context_reproducibility.py` and `postrun_checks.py` group by it. Under objective failure the estimate is positive in 53 of 63 assessments (v2: 47 of 63), I2 is 38.6% (v2: 53.9%) and the random-effects mean is 0.118 (v2: 0.119). The windows themselves, the pooled estimates and the analyses by module and by module-presentation are identical to v2.
- Added `src/features/build_window_variants.py` and `src/analysis/timing_and_prespec_checks.py`: sample flow from all enrolments to the analysed windows; week-by-week difference around the cut-off date; sensitivity to the start of the window and to exclusions; the specifications of the analysis plan that had not been followed; relative activity after failed and other assessments; the withdrawal model with delayed entry; the test of activity proportions without zero-click windows. Outputs in `results/revision_v3/` and `results/supporting_tables/` (S3 to S5 Tables).
- Terms: "placebo window" is now "comparison window" and the paired effect size is written d_z in figure labels and in the column names of the tables of results. The analysis plan and the configuration in `prereg/` are unchanged and keep the original terms.
- Figures: comparison curve added to the figure of relative daily activity; legends of the within-setting figure moved outside the panels; rows of the robustness figure labelled in words; the activity-proportion figure is drawn from the objective-failure windows with at least one click (v2 drew it from the windows of the first definition).
- **Correction.** In the robustness check for scores well above the student's own mean (`robustness_battery.py`, m6), the comparison windows included 13,915 of the 13,957 windows being compared. The two sets are now disjoint; the estimate is -0.016 [-0.037, 0.005] (v2: -0.016 [-0.035, 0.003]).
- The figure of activity proportions shows student means for the 1,935 students who enter the test restricted to windows with at least one click. The within-setting figure marks the one estimate outside the plotted range with an arrow and its value.
- `timing_and_prespec_checks.py` adds the comparison within single enrolments (S4 Table) and reports which enrolments enter the withdrawal model.
- **Correction.** `revision_analyses.py` summarised the Schoenfeld test of the withdrawal model by its smallest p-value over the terms. Under the first definition the assumption holds for the low-slope indicator (p = 0.24) and is violated for setback magnitude (p < 0.001); the script now keeps the p-value of each term.
- Removed `src/analysis/journal_gate.py`, an internal planning script that did not produce any result.
- `context_reproducibility.py` prints the Q statistic for the paired estimates.
- Added `src/manuscript/make_tracked_changes.py`, `number_refs.py` and `finalize_md.py`.

## v2 (7 September 2026)
- Corrected the step that attaches each tutor-marked assessment to its module-presentation. v1 attached it through the student's enrolment (student and module), which duplicated the assessments of the 4.1% of student-module pairs with two presentations. v2 attaches it through the assessment identifier. Every number that changed is listed in `results/changes_v1_to_v2.csv`.
- Added the within-setting reproducibility analysis.

## v1 (15 June 2026)
- First build from the configuration in `prereg/`.
