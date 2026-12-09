#!/usr/bin/env bash
# usage: invalid.sh PY OUTDIR ; run from archive root. Prints exit code and last stderr line for each invalid input.
PY=$1; O=$2
t() { desc=$1; shift
  "$PY" -I examples/fleet_episode.py "$@" --out "$O/inv" > "$O/inv.stdout" 2> "$O/inv.stderr"; rc=$?
  last=$(tail -1 "$O/inv.stderr"); tb=$(grep -c Traceback "$O/inv.stderr")
  printf '%-34s | args: %-40s | exit=%s | traceback=%s | stderr_last: %s | stdout_last: %s\n' "$desc" "$*" "$rc" "$tb" "$last" "$(tail -1 "$O/inv.stdout")"
}
t "unknown policy"              --policy greedy
t "unknown defense"             --defense D9
t "unknown scenario"            --scenario storm
t "non-integer horizon"         --horizon abc
t "non-numeric fine"            --fine lots
t "unknown flag"                --audits 5
t "reps = 0"                    --reps 0
t "reps negative"               --reps -3
t "horizon = 0"                 --horizon 0
t "horizon negative"            --horizon -5
t "budget negative"             --budget -1
t "budget > 3 x horizon (200>150)" --budget 200
t "budget 151 (just above 3H)"  --budget 151
t "budget 0"                    --budget 0
t "fine negative"               --fine -100
t "fine = 0"                    --fine 0
t "seed negative"               --seed -1
t "seed >= 2^32"                --seed 5000000000
t "rep negative"                --rep -2 --reps 1
t "horizon 1, budget 1"         --horizon 1 --budget 1
