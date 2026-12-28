#!/usr/bin/env bash
# D2 — Download OULAD (run on YOUR Mac). Tries multiple official mirrors because
# the Open University direct link has moved. Records SHA-256 + retrieval date.
#
# Usage:  bash src/collect/download_oulad.sh
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"   # p1-academic-tilt/
RAW="$HERE/data_raw"
ZIP="$RAW/oulad.zip"
FILES=(assessments.csv courses.csv studentAssessment.csv studentInfo.csv \
       studentRegistration.csv studentVle.csv vle.csv)

# Candidate sources, in order of reliability (all CC-BY 4.0, identical CSVs):
URLS=(
  "https://archive.ics.uci.edu/static/public/349/open+university+learning+analytics+dataset.zip"
  "https://analyse.kmi.open.ac.uk/open_dataset/download"
  "https://analyse.kmi.open.ac.uk/open-dataset/download"
)

mkdir -p "$RAW"
ok=0
echo "[1/4] Downloading OULAD zip (trying mirrors)"
for u in "${URLS[@]}"; do
  echo "  -> $u"
  if curl -L --fail --silent --show-error --max-time 600 -o "$ZIP" "$u"; then
    # sanity: is it actually a zip?
    if file "$ZIP" | grep -qi zip; then echo "     got zip from this source"; ok=1; break
    else echo "     not a zip (skipping)"; fi
  else echo "     failed"; fi
done
[[ $ok -eq 1 ]] || { echo "ERROR: all mirrors failed. Open https://analyse.kmi.open.ac.uk/open_dataset in a browser, download the zip manually into $RAW/ as oulad.zip, then re-run this script."; exit 1; }

echo "[2/4] Unzipping (handles nested folders)"
TMP="$RAW/_unzip_tmp"; rm -rf "$TMP"; mkdir -p "$TMP"
unzip -o "$ZIP" -d "$TMP" >/dev/null
# move the 7 expected CSVs (wherever they landed) up to RAW
for f in "${FILES[@]}"; do
  found="$(find "$TMP" -iname "$f" | head -1 || true)"
  [[ -n "$found" ]] && mv -f "$found" "$RAW/$f"
done
rm -rf "$TMP" "$ZIP"

echo "[3/4] Verifying expected tables"
missing=0
for f in "${FILES[@]}"; do
  if [[ -f "$RAW/$f" ]]; then printf '  ok   %s (%s)\n' "$f" "$(du -h "$RAW/$f" | cut -f1)";
  else printf '  MISS %s\n' "$f"; missing=1; fi
done
[[ $missing -eq 0 ]] || { echo "ERROR: missing tables — check the download/zip layout"; exit 1; }

echo "[4/4] Writing SHA-256 manifest"
MAN="$RAW/data_manifest.md"
{
  echo "# OULAD data manifest"; echo ""
  echo "- Retrieved (UTC): $(date -u +'%Y-%m-%dT%H:%M:%SZ')"
  echo "- Host: $(hostname)"; echo ""
  echo "| file | bytes | sha256 |"; echo "|---|---|---|"
  for f in "${FILES[@]}"; do
    sz=$(wc -c < "$RAW/$f" | tr -d ' ')
    if command -v shasum >/dev/null; then hash=$(shasum -a 256 "$RAW/$f" | cut -d' ' -f1);
    else hash=$(sha256sum "$RAW/$f" | cut -d' ' -f1); fi
    echo "| $f | $sz | $hash |"
  done
} > "$MAN"
echo "Done. Manifest: $MAN"
echo "Next:  bash run_all.sh"
