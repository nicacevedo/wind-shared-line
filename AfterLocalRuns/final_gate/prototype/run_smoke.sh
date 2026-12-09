#!/usr/bin/env bash
# Wargame prototype smoke test (about 2 minutes once the environments exist).
#
#   bash run_smoke.sh                      # builds two Python 3.13 venvs on first run (needs pip/internet, ~3 min)
#   PY_A=/path/python PY_F=/path/python bash run_smoke.sh    # reuse existing interpreters
#
# PY_A needs course_package/env/requirements_A_py313.txt; PY_F needs requirements_figures_py313.txt.
# Everything is written to $OUT (default ./smoke_out); the bundle itself is never modified.
set -u
cd "$(dirname "$0")" || exit 2
ROOT=$PWD
OUT=${OUT:-$ROOT/smoke_out}
mkdir -p "$OUT"
PYTHON=${PYTHON:-python3.13}

mkenv() {
  if [ ! -x "$OUT/$1/bin/python" ]; then
    echo "building $1 from $2 with $PYTHON ..."
    "$PYTHON" -m venv "$OUT/$1" && "$OUT/$1/bin/pip" install -q -r "$2" || { echo "FAIL  could not build $1 (set PY_A/PY_F to existing interpreters)"; exit 2; }
  fi
}
if [ -z "${PY_A:-}" ]; then mkenv venvA course_package/env/requirements_A_py313.txt; PY_A=$OUT/venvA/bin/python; fi
if [ -z "${PY_F:-}" ]; then mkenv venvF course_package/env/requirements_figures_py313.txt; PY_F=$OUT/venvF/bin/python; fi
export PY_A PY_F ROOT OUT

pass=0; fail=0
step() {
  label=$1; shift; t0=$(date +%s)
  if bash -c "$*" > "$OUT/$label.log" 2>&1; then
    pass=$((pass + 1)); printf 'PASS  %-28s %4ss  %s\n' "$label" "$(( $(date +%s) - t0 ))" "$(tail -1 "$OUT/$label.log")"
  else
    fail=$((fail + 1)); printf 'FAIL  %-28s %4ss  see %s\n' "$label" "$(( $(date +%s) - t0 ))" "$OUT/$label.log"
  fi
}

# 1. Repository A unit tests (Game 1 physics, LP solver, realization): expect 23 passed.
step 1_A_tests 'cd "$ROOT/repos/A_2c542f3" && PYTHONPATH=code "$PY_A" -m pytest -q -p no:cacheprovider'

# 2. Matched benchmark for 2 days x 4 policies (central, eps-Nash, zero-rival, rule), compared with the saved 60-day run.
step 2_benchmark_2days '"$PY_A" -I course_package/scripts/A_matched_benchmark.py --upstream repos/A_2c542f3 --out "$OUT/bench" --limit 2 --workers 2 && "$PY_A" -I verification/scripts/smoke_check.py bench --smoke "$OUT/bench" --saved course_package/results/A_rule_benchmark/highs'

# 3. Demonstration trace: one day of eps-Nash dispatch and the focal owner's belief path.
step 3_demo_trace '"$PY_F" -I course_package/scripts/demo_trace.py --day 2025-04-15 --regime switch'

# 4. Course-package tests (reproduction gates and quoted numbers), run on a copy so the bundle is untouched.
step 4_course_tests 'rm -rf "$OUT/course_copy" && cp -R course_package "$OUT/course_copy" && cd "$OUT/course_copy" && "$PY_F" -m unittest discover -s tests -v'

# 5. Game 2 (historical reporting game): check the prepared adapter inputs, then rerun experiments 39/41/45.
step 5_game2_historical '"$PY_A" -I verification/scripts/smoke_check.py adapter --prepared inputs/B_historical_prepared --a-root repos/A_2c542f3 && cd "$ROOT/repos/B_eb7beea" && mkdir -p "$OUT/game2" && for x in 39-historical-strategic-response 41-historical-sequential-budget 45-historical-monitor-design; do "$PY_A" experiments/$x.py --input-dir ../../inputs/B_historical_prepared --runs 100 --seed 20261207 --output "$OUT/game2/$x.dat" || exit 1; done && cd "$ROOT" && "$PY_A" -I verification/scripts/smoke_check.py hist --rerun "$OUT/game2" --saved course_package/results/B_historical'

# 6. Fleet experiment 74 (Game 3 defenses D0-D3, six conditions, 100 paired seeds) vs B's archived fingerprint.
step 6_fleet_74 'cd "$ROOT/repos/B_59fbe09" && mkdir -p "$OUT/fleet" && "$PY_A" simulation/experiments/74-fleet-resilience.py --runs 100 --seed 20261210 --output "$OUT/fleet/74-fleet-resilience.dat" && cd "$ROOT" && "$PY_A" -I verification/scripts/smoke_check.py fleet --dat "$OUT/fleet/74-fleet-resilience.dat" --b-root repos/B_59fbe09'

# 7. Report figure regenerated from B's committed fleet summaries (asserts the derived numbers quoted in section g).
step 7_report_figure '"$PY_F" -I report/make_figure.py --b-root repos/B_59fbe09 --out-dir "$OUT/figure" && cmp report/fleet74_paired.csv "$OUT/figure/fleet74_paired.csv" && echo "figure data identical to report/fleet74_paired.csv"'

# 8. Claim-level verification of every number in the report: expect 112 claim rows, 112 pass.
step 8_claims '"$PY_A" -I verification/scripts/verify_claims.py --cf course_package --a repos/A_2c542f3 --a-w1 repos/A_e98a794 --b59 repos/B_59fbe09 --b55 repos/B_3460693 --logs verification/logs/runs --evidence verification/evidence --fig-csv "$OUT/figure/fleet74_paired.csv" --out "$OUT/claims_verified.csv"'

# 9. One Game 3 episode with explicit controls (owner policy, defense, condition), saving its per-window trace.
step 9_fleet_single_episode '"$PY_A" -I examples/fleet_episode.py --policy belief --defense D2 --scenario stationary --reps 2 --out "$OUT/fleet_episode"'

echo "smoke test: $pass passed, $fail failed (logs in $OUT)"
[ "$fail" -eq 0 ]
