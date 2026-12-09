#!/bin/sh
# Fresh-unzip test of Wargame_Prototype_v2.zip. Prints a log of every check; exits nonzero on the first failure.
# Usage: PY_A=<python3.13 with A requirements> PY_F=<python3.13 with figure requirements> \
#        sh code/test_prototype_v2.sh <Wargame_Prototype_v2.zip> <package root> <empty work dir>
set -eu
ZIP=$1; PKG=$2; WORK=$3
rm -rf "$WORK"; mkdir -p "$WORK"; cd "$WORK"; unzip -q "$ZIP"; cd Wargame_Prototype
echo "## archive sha256 $(shasum -a 256 "$ZIP" | cut -c1-64)"
echo "## sha"; n=$(shasum -a 256 -c SHA256SUMS 2>/dev/null | grep -vc ': OK$' || true); echo "sha failures: $n"; [ "$n" = 0 ]
echo "## smoke"; PY_A=$PY_A PY_F=$PY_F bash run_smoke.sh 2>&1 | sed "s|$WORK|<work>|g"
P=repos/B_59fbe09/simulation/multi-generator
echo "## gate2 L1-L4"
"$PY_F" -I gate2/code/run_gate_experiments.py --pinned $P --out out/gate2/L1_L2 --only L1,L2 > /dev/null
"$PY_F" -I gate2/code/run_gate_experiments.py --pinned $P --out out/gate2/L3_L4 --only L3,L4 > /dev/null
for f in L1_L2/gate_experiments_summary.json L1_L2/L1_B72_blocks_by_seed.csv L1_L2/L2_B77_pre_post_by_seed.csv \
         L3_L4/gate_experiments_summary.json L3_L4/L3_frozen_design_by_seed.csv L3_L4/L4_truth_disruption_by_seed.csv; do
  cmp out/gate2/$f gate2/results/$f && echo "identical $f"; done
echo "## action logs"
"$PY_F" -I gate2/code/write_example_action_logs.py --pinned $P --out out/gate2/action_logs > /dev/null
for f in gate2/results/action_logs/*.csv; do b=$(basename $f); cmp out/gate2/action_logs/$b $f && echo "identical $b"; done
echo "## figure data (L1, L2 per-window series; asserts identical pre-switch curves)"
"$PY_F" -I gate2/code/make_gate_figures.py --pinned $P --out out/gate2/figures > /dev/null
for f in L1_B72_H100_per_window.csv L2_B77_per_window.csv; do cmp out/gate2/figures/$f gate2/results/figures/$f && echo "identical $f"; done
echo "## dominance and nominal uniqueness"; "$PY_F" -I gate2/code/check_stage_dominance.py --pinned $P
echo "## B71 decomposition"
"$PY_F" -I gate2/code/recompute_b71_deterrence.py --pinned $P --b71 repos/B_59fbe09/results/multi-generator/71-fleet-strategies-summary.json --out out/gate2/claims > /dev/null
cmp out/gate2/claims/B71_deterrence_decomposition.csv gate2/results/claims/B71_deterrence_decomposition.csv && echo "identical B71_deterrence_decomposition.csv"
echo "## commented engine has the pinned syntax tree"; "$PY_F" -I gate2/code/make_fleet_commented.py $P/fleet.py out/gate2/fleet_commented.py
cmp out/gate2/fleet_commented.py gate2/code/fleet_commented.py && echo "identical fleet_commented.py"
echo "## B81-84"
(cd repos/B_44ef53e && "$PY_F" simulation/run-all.py --historical-fleet-only --output-dir ../../out/hist > /dev/null 2>&1
 for f in ../../out/hist/8[1-4]-*; do b=$(basename $f); cmp -s $f results/$b && echo "identical $b" || { echo "DIFF $b"; exit 1; }; done
 "$PY_F" -m unittest tests.test_historical_fleet 2>&1 | tail -3)
echo "## fleet_episode argument validation"
for a in "--reps 0" "--horizon 0" "--budget -1" "--budget 151" "--seed -1" "--rep -2" "--fine -5"; do
  if "$PY_F" -I examples/fleet_episode.py ${a} --out out/bad > out/err.txt 2>&1; then echo "accepted $a (FAIL)"; exit 1; else echo "$a -> $(tail -1 out/err.txt | sed 's/.*error: //')"; fi; done
echo "## equivalence (13,100 episodes) and claim recompute"
"$PY_F" -I gate2/code/verify_equivalence.py --pinned $P --results repos/B_59fbe09/results/multi-generator --out out/gate2/equivalence > /dev/null
cmp out/gate2/equivalence/equivalence_summary.json gate2/results/equivalence/equivalence_summary.json && echo "equivalence summary identical"
"$PY_F" -I gate2/code/recompute_fleet_claims.py --pinned $P --b55 course_package/results/B_exp55/analysis_default_H168_T4.json --out out/gate2/claims
cmp out/gate2/claims/fleet_and_B55_claims_recomputed.csv gate2/results/claims/fleet_and_B55_claims_recomputed.csv && echo "claims csv identical"
echo "## all checks passed"
