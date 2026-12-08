#!/bin/bash
# Runs the six multi_generator scripts with the rerun dir as argv[2]; logs command, exit code, wall seconds.
set -u
CLONE=${B_CLONE:?set B_CLONE to repo B at eb7beea}
CF=${CF:-$(cd "$(dirname "$0")/../.." && pwd)}
OUT=$CF/results/B_multi_generator/rerun
LOGS=$CF/logs
NODE=${NODE:-node}
mkdir -p "$OUT" "$LOGS"
RUNLOG=$LOGS/B_multigen_runs.log
JSONL=$CF/results/B_multi_generator/.runs.jsonl
: > "$JSONL"
{
  echo "# B multi_generator rerun  $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "# clone=$CLONE commit=$(git -C "$CLONE" rev-parse HEAD)"
  echo "# node=$($NODE --version) cwd=$CLONE out=$OUT"
  echo "# script | exit_code | wall_seconds | command"
} > "$RUNLOG"
now() { perl -MTime::HiRes=time -e 'printf "%.3f", time'; }
cd "$CLONE" || exit 1
for s in benchmark diagnostics plot_data coupled coupled_contrasts coupled_plot_data; do
  cmd="$NODE multi_generator/$s.cjs $OUT"
  t0=$(now)
  $NODE multi_generator/$s.cjs "$OUT" > "$LOGS/B_multigen_$s.log" 2>&1
  rc=$?
  t1=$(now)
  wall=$(perl -e "printf '%.3f', $t1-$t0")
  echo "$s | $rc | $wall | (cd $CLONE && $cmd)" >> "$RUNLOG"
  printf '{"script":"multi_generator/%s.cjs","command":"cd %s && %s","exit_code":%d,"wall_seconds":%s,"stdout_stderr_log":"%s"}\n' \
    "$s" "$CLONE" "$cmd" "$rc" "$wall" "$LOGS/B_multigen_$s.log" >> "$JSONL"
done
echo "done" >> "$RUNLOG"
