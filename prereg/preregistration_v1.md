# Preregistration — ABS-Detector (P1 OULAD Academic Tilt)

> Template: Preregistration for **Secondary Data Analysis** (van den Akker et al., 2021 양식).
> OSF Project: osf.io/8bn3j · Version v1 (2026-06-15) · 단독 저자.
> Target journal: IEEE Transactions on Learning Technologies (도구 기여 프레이밍 — `00_...md`).
> **이 문서의 각 절은 OSF "Secondary Data Analysis" 등록 폼 필드에 1:1로 붙여넣도록 구성됨.**
> 🔲 = 저자(사람) 최종 승인 필요 항목 (임계값·α 등 학술적 판단).

---

## 1. Study Information

### 1.1 Title
ABS-Detector: A Preregistered Learning-Analytics Instrument for Post-Setback Disengagement from Clickstream Telemetry (OULAD).

### 1.2 Research questions
After receiving an unexpectedly low assessment score, how — and for how long — does a student's learning behavior deteriorate relative to *that same student's* typical pattern in the *same-term context*, and does failure to recover predict course withdrawal? We frame the deliverable as a reusable, preregistered **instrument** that operationalizes, from behavioral trace data alone and without human raters, the construct that the self-report Academic Buoyancy Scale (Martin & Marsh, 2008) only asks about.

### 1.3 Hypotheses
- **H1 (post-setback disengagement).** Mean engagement in the post-event window is lower than in context-matched **placebo** windows (assessments with no score shock), i.e., disengagement beyond the ordinary post-assessment dip. *Directional (one-sided).*
- **H2 (dose–response).** Larger shock magnitude (drop relative to individual expectation) produces monotonically greater disengagement. *Directional, monotone.*
- **H3 (time decay / recovery).** The base disengagement profile recovers within ~1–2 weeks; we estimate a recovery curve and its half-life. *Estimation + shape.*
- **H4 (criterion validity).** Students whose recovery slope is flat (persistent disengagement) have higher withdrawal hazard at the *same* shock magnitude — behavioral buoyancy predicts withdrawal. *Directional.*
- **H5 (execution–choice decomposition).** Engagement *quantity* decreases directionally, while activity *composition* (content ↔ forum/social ↔ admin) shifts non-directionally. *Mixed: directional quantity + non-directional composition.*
- **H6 (exploratory heterogeneity).** H1 effect is larger for students with lower prior education / multiple attempts. *Exploratory only — no confirmatory claim, reported with CIs.*

---

## 2. Data Description

### 2.1 Dataset
Open University Learning Analytics Dataset (OULAD; Kuzilek, Hlosta & Zdrahal, 2017, *Scientific Data* 4:170171). 7 modules × 22 presentations (2013–2014); 32,593 students; ~10.65M VLE interaction rows. Tables: `studentInfo`, `studentVle`, `assessments`, `studentAssessment`, `studentRegistration`, `vle`, `courses`. License: **CC-BY 4.0**, fully anonymized → no IRB required (BERA, 2024).

### 2.2 Data access & provenance
Public dataset, downloaded from the Open University repository (snapshot date and SHA-256 of each CSV recorded in `prereg/data_manifest.md` at download). Data were **collected by the Open University**, not by the author; the author has no role in data generation. Frozen raw snapshot stored read-only in `data_raw/` (not redistributed; reproducible via the public URL + recorded hashes).

### 2.3 Prior access statement
The author has **not accessed or examined the OULAD data in any form** prior to this registration — **no pilot, no descriptive EDA, no inspection** of distributions, events, outcomes, or any contrast. This is a **fully data-blind preregistration**. The dataset will be downloaded (with SHA-256 hashes recorded in `data_manifest.md`) **only after** this preregistration is archived.

### 2.4 Codebook
OULAD official codebook + our derived-feature dictionary (`data_derived/feature_codebook.md`, to be frozen with the config).

---

## 3. Variables

### 3.1 Manipulated variables
None — observational secondary data.

### 3.2 Event (setback) definitions — frozen
- **E1 (primary, "score shock").** A TMA score ≤ (within-student weighted mean of that student's prior TMA scores in the same module − 1 SD) **OR** absolute score < 40 (OU official fail). Union of the two conditions.
- **E2 (strict).** Score < 40 only (robustness).
- **First assessment** (no individual baseline): handled separately against cohort (module×presentation) expectation; not included in the within-student E1 track.

### 3.3 Measured outcome variables (execution / disengagement track)
1. **Engagement magnitude shock** — mean daily clicks in 7-day and 14-day post-event windows vs matched baseline (within-student z).
2. **Engagement latency** — days to first VLE access after the event.
3. **Initiation delay** — change in lead time (days before deadline) of the *next* TMA submission (procrastination proxy).
4. **Next performance** — next TMA score (within-student z).

### 3.4 Choice / re-allocation track (non-directional)
Shift in activity *composition*: proportions of content-learning vs forum/social vs administrative VLE activity types (isomorph of TILT-TRANSFER H5).

### 3.5 Baseline & placebo (the design spine) — frozen
Within-student, context-matched baseline. **Matching variables:** (a) **term phase** = weeks since previous assessment (pre-deadline weeks excluded/controlled because clicks spike there), (b) module×presentation, (c) weekday/weekend composition.
**Placebo windows:** the same student's post-assessment window following assessments **without** a score shock, at the same term phase → removes the ordinary post-assessment dip ("everyone rests after an assignment"). Isomorph of the game-state control in the companion sports study.

### 3.6 Indices
Composite disengagement z = preregistered weighted combination of standardized outcomes (1)–(2) [+(3) as secondary], signs aligned so positive = more disengagement; weights frozen in config.

---

## 4. Knowledge of Data (pilot declaration)
**No pilot was conducted and no data were observed.** The author has not inspected any feature of the OULAD data — descriptive or inferential — prior to registration. This is a fully data-blind preregistration; main data download and analysis begin only after archiving.

---

## 5. Analysis Plan

### 5.1 Statistical models (per hypothesis)
- **H1.** Linear mixed model on the disengagement composite: fixed effect = event(post-shock) vs placebo; random intercepts for student and module×presentation; nested random slopes where estimable. Confirmatory **permutation null** (event/placebo labels shuffled within student).
- **H2.** Dose ordered into bins (or continuous shock magnitude); monotone trend test (Jonckheere–Terpstra) + mixed model with shock magnitude as predictor.
- **H3.** Day-by-day (or week-by-week) post-event profile; preregistered functional form (exponential decay toward baseline); estimate recovery half-life with bootstrap CI.
- **H4.** Per-student recovery slope (from H3 fit) → survival analysis (Cox PH) and logistic model for Withdrawn, **controlling shock magnitude** and key covariates (prior education, IMD band as support-priority covariate, module).
- **H5.** Quantity: directional mixed model (as H1). Composition: non-directional multivariate test (e.g., distance/Aitchison on activity-type proportions) — "supported" if composition shift is present and **not** explained by quantity change alone.
- **H6 (exploratory).** Event × (prior education / num_of_prev_attempts) interaction; reported with CIs, no PASS/FAIL.

### 5.2 Transformations
Click counts: log1p before standardization. Scores standardized within-student. Composition: proportions (closed), analyzed with compositional methods. All standardization uses **baseline-window** moments only (no leakage from post-event window).

### 5.3 Inference criteria — deterministic PASS/FAIL 🔲
Given the very large N (significance is cheap), each confirmatory hypothesis requires **both** statistical significance **and** a preregistered effect-size floor.
- One-sided **α = .005** for directional tests (H1, H2, H4); two-sided α = .005 for the composition component of H5.
- **PASS rule (deterministic):**
  - **H1 PASS** ⇔ event<placebo at α=.005 in the primary mixed model **AND** permutation-null p < .005 **AND** standardized post-vs-placebo difference g ≥ **0.05** 🔲.
  - **H2 PASS** ⇔ monotone trend significant at α=.005 **AND** positive ordered slope across ≥ 3 dose bins.
  - **H3 PASS** ⇔ fitted base profile shows below-baseline dip whose CI excludes 0 at peak **AND** returns within bootstrap CI of baseline by week 2 (otherwise "persistent" profile reported).
  - **H4 PASS** ⇔ Cox hazard ratio for flat-recovery group > 1, significant at α=.005, with HR ≥ **1.2** 🔲, shock magnitude controlled.
  - **H5 PASS** ⇔ quantity decrease passes (as H1) **AND** composition shift significant (two-sided α=.005) beyond quantity.
- **FAIL / DISCONFIRM** otherwise; a registered null is reported as such (program policy: null is publishable; cascade to RSOS/EAIT if null-heavy).
- Exact α and effect floors are **author-approved** before archiving (🔲).

### 5.4 Data exclusion & contingency (program "corpus-rescue" rule)
- Students with no prior TMA in a module (no within-student baseline) → excluded from E1 track; retained in cohort track.
- Assessments with missing submission date or missing score → excluded, logged with counts.
- Active window trimmed to `studentRegistration` (date_registration … date_unregistration).
- Modules/presentations contributing < **N_min = 50** 🔲 valid events → reported; included in main pooled analysis but flagged in m2 LOO.
- All exclusions are counted and reported in a flow table (events detected → eligible → analyzed).

### 5.5 Missing data
VLE rows are presence-coded; days with no row = 0 clicks (genuine non-engagement), not missing. Missing scores/dates handled by exclusion (§5.4), not imputation. No imputation of outcomes.

### 5.6 Feedback-timing ambiguity (registered as a designed sweep)
Feedback-receipt date is not recorded. Event time = submission date + **module-median grading-delay estimate**; robustness sweep ±0/7/14 days (m1). Secondary conservative analysis treats the entire next-assessment interval as the exposure window. This ambiguity **dilutes** effects (conservative), so detection strengthens the claim.

### 5.7 Exploratory analyses
H6 and any non-preregistered contrasts are labeled exploratory in the manuscript and excluded from confirmatory PASS/FAIL.

---

## 6. Robustness battery (m1–m6) — frozen
- **m1** event-definition sweep: E1 vs E2; within-student SD threshold {0.5, 1.0, 1.5}; grading-delay {0, 7, 14} days.
- **m2** module leave-one-out (7 modules; STEM/social-science mix = built-in domain-generality check).
- **m3** bootstrap CIs (resample at the student level).
- **m4** permutation null (shuffle event labels within student).
- **m5** presentation cohort split (2013 vs 2014).
- **m6** discriminant validity: **positive shock** (above-expectation score) window — symmetric "hype" absence/presence test (isomorph of P3's m6).

---

## 7. Other

### 7.1 Deviations policy
Registered thresholds are not changed post hoc. Any necessary change is reported as **"registered + deviation"** with rationale (program guardrail).

### 7.2 AI-use statement
Analysis scripting, figure/table generation, robustness execution, and document drafting are assisted by an AI agent (Claude, via Cowork). No human raters are used; all validation is computational (permutation, bootstrap, optional LLM-as-judge for QA only). AI use will be disclosed in the manuscript Acknowledgements with system citation per IEEE policy.

### 7.3 Data & code availability
OULAD is public (CC-BY 4.0). Derived non-identifying features, frozen config (YAML), download manifest with hashes, and full analysis code will be released in an anonymous repository at submission; OSF holds the timestamped registration.

### 7.4 Companion work
Part of a three-paper program (line A behavioral telemetry: P3 chess tilt → P1; line B policy discourse: P2). Companion papers cited as under-review/preprints; cross-citation handled to preserve double-anonymous review.
