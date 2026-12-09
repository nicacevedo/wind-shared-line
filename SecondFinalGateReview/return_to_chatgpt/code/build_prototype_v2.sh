#!/bin/sh
# Build Wargame_Prototype_v2.zip from the verified v1 archive without modifying v1.
# Adds: B @ 44ef53e snapshot (B81-84), gate2/ (L1-L4 code, prespecified plan, outputs, logs,
# example Game 3 action logs, figures, consolidated claim ledger), README/DEMO/run_smoke fixes.
# Usage: sh code/build_prototype_v2.sh <v1 zip> <wargame git repo> <package root> <work dir>
set -eu
V1=$1; BREPO=$2; PKG=$3; WORK=$4
EXPECT=e86152455b6f
got=$(shasum -a 256 "$V1" | cut -c1-12); [ "$got" = "$EXPECT" ] || { echo "v1 hash mismatch: $got"; exit 1; }
rm -rf "$WORK"; mkdir -p "$WORK"; cd "$WORK"
unzip -q "$V1"
R="$WORK/Wargame_Prototype"; [ -d "$R" ] || { echo "unexpected archive layout"; exit 1; }
cd "$R"
shasum -a 256 -c SHA256SUMS > /dev/null && echo "v1 SHA256SUMS ok"
# 1. B @ 44ef53e (historical five-farm replay, experiments 81-84); manuscript/presentation omitted
mkdir -p repos/B_44ef53e
git -C "$BREPO" archive 44ef53e7cd064afaa2d4df8e918896f50980455c | tar -x -C repos/B_44ef53e --exclude=manuscript --exclude=presentation --exclude=.github
# 2. gate2: code, prespecified plan, outputs, logs
mkdir -p gate2/code gate2/results gate2/logs gate2/ledger
for f in fleet_logged.py verify_equivalence.py run_gate_experiments.py make_gate_figures.py write_example_action_logs.py \
         recompute_fleet_claims.py check_stage_dominance.py recompute_b71_deterrence.py fleet_commented.py make_fleet_commented.py \
         prereg_L3_L4.json prereg_hashes_before_runs.txt; do
  cp "$PKG/code/$f" gate2/code/
done
cp -R "$PKG/experiment_results/." gate2/results/
for f in "$PKG/verification_logs/gate_L/"*.log; do case $(basename "$f") in v2_*) ;; *) cp "$f" gate2/logs/ ;; esac; done   # v2_* logs test this archive itself
cp "$PKG/report_inputs/claim_ledger.csv" "$PKG/report_inputs/claim_ledger.json" gate2/ledger/
cp "$PKG/code/README_GATE2.md" gate2/README.md
find gate2 -name __pycache__ -prune -exec rm -rf {} +
# 3. text fixes; wrapper with argument validation (examples/ was written by the first gate, not by the team)
cp "$PKG/code/prototype_v2_fleet_episode.py" examples/fleet_episode.py
sed -i '' 's/expect 112 claim rows, 112 pass/expect 116 claim rows, 116 pass/' run_smoke.sh
cp "$PKG/code/prototype_v2_README.md" README.md
# report/: the current report candidate (replace with the final pdfLaTeX build via code/finalize_prototype_report.sh)
cp "$PKG/report_inputs/candidate/report_candidate.tex" report/report.tex
cp "$PKG/report_inputs/candidate/report_candidate.pdf" report/report.pdf
cp "$PKG/report_inputs/candidate/appendix.tex" report/appendix.tex
cmp -s "$PKG/report_inputs/candidate/fleet_paired.pdf" report/fleet_paired.pdf || { echo "figure differs from report candidate"; exit 1; }
cp "$PKG/code/prototype_v2_DEMO.md" DEMO.md
# 4. hashes for every file (sorted), excluding SHA256SUMS itself and any smoke_out
find . -type f ! -name SHA256SUMS ! -path './smoke_out/*' ! -name .DS_Store | sed 's|^\./||' | LC_ALL=C sort | while IFS= read -r f; do shasum -a 256 "$f"; done > SHA256SUMS
echo "files hashed: $(wc -l < SHA256SUMS)"
cd "$WORK"; rm -f Wargame_Prototype_v2.zip
zip -qrX Wargame_Prototype_v2.zip Wargame_Prototype -x '*/.DS_Store' '*/__pycache__/*'
shasum -a 256 Wargame_Prototype_v2.zip
