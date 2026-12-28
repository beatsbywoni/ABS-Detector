#!/usr/bin/env bash
# Full ABS-Detector pipeline: data tables, features, tests, robustness checks, figures.
# Real run:        bash run_all.sh            (expects data_raw/ from download_oulad.sh)
# Validation run:  bash run_all.sh --synthetic (generates + uses synthetic data)
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
PY=python3
SYNTH=0; [[ "${1:-}" == "--synthetic" ]] && SYNTH=1

step(){ echo ""; echo "==================== $* ===================="; }

# --- ensure Python dependencies (first run on a fresh machine) ---
deps_ok(){ $PY - <<'EOF' >/dev/null 2>&1
import importlib.util as u, sys
mods=["yaml","numpy","pandas","pyarrow","scipy","lifelines","matplotlib","tabulate"]
sys.exit(1 if [m for m in mods if u.find_spec(m) is None] else 0)
EOF
}
if ! deps_ok; then
  step "setup: installing Python dependencies (one-time)"
  $PY -m pip install -r requirements.txt \
    || $PY -m pip install --user -r requirements.txt \
    || $PY -m pip install --break-system-packages -r requirements.txt
  deps_ok || { echo "ERROR: dependency install failed. Try: $PY -m pip install -r requirements.txt"; exit 1; }
fi

if [[ $SYNTH -eq 1 ]]; then
  step "D2a generate synthetic OULAD"
  $PY src/collect/make_synthetic_oulad.py --students "${STUDENTS:-5000}"
  DATA=data_raw_synth; FLAG=--synthetic
else
  DATA=data_raw; FLAG=""
  [[ -f "$DATA/studentVle.csv" ]] || { echo "ERROR: $DATA/ missing. Run: bash src/collect/download_oulad.sh"; exit 1; }
fi

step "cleanup: remove any stale tagged/derived artifacts (avoid cross-regime contamination)"
rm -f data_derived/windows_sw_*.parquet data_derived/recovery_panel_sw_*.parquet \
      data_derived/survival_sw_*.parquet results/d4_5_event_counts_sw_*.md 2>/dev/null || true

step "D2 load + integrity + Table 1"
$PY src/collect/load_oulad.py $FLAG --data-dir "$DATA"

step "D3-D7 features (events, baseline/placebo, outcomes)"
$PY src/features/build_features.py

step "D8-D9 hypotheses H1-H6 + verdict (E1 primary)"
$PY src/analysis/test_hypotheses.py --B "${B:-5000}"

step "D8b secondary: objective failure, a robustness definition in the plan (E2 <40)"
$PY src/features/build_features.py --event E2 --tag E2
$PY src/analysis/test_hypotheses.py --tag E2 --B "${B:-5000}"

step "D10 robustness battery m1-m6"
$PY src/robustness/robustness_battery.py

step "figures (Figs 1, 2, 5 and S1 Fig)"
$PY src/figures/make_figures.py

step "analyses added in review: A1-A8, within-setting reproducibility, post-run checks"
$PY src/analysis/revision_analyses.py
$PY src/analysis/context_reproducibility.py
$PY src/analysis/postrun_checks.py

step "revision v3: window variants + timing, sensitivity and pre-specification checks (S3, S4 Tables, Fig 4)"
$PY src/features/build_window_variants.py
$PY src/analysis/timing_and_prespec_checks.py

echo ""
echo "Done. Tables: results/ ; figures: manuscript/figures/ ; supporting tables: results/supporting_tables/"
