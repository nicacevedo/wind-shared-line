#!/usr/bin/env bash
# usage: rec.sh LABEL CWD 'command string'
# Runs command with bash -c in CWD; appends exact command, cwd, exit, duration to commands.log; full output to logs/LABEL.log
G=/Users/nacevedo/Documents/Github/wind-shared-line/SecondFinalGateReview/return_to_chatgpt/verification_logs/gate_P
label=$1; cwd=$2; cmd=$3
log="$G/logs/$label.log"
t0=$(python3 -c 'import time;print(time.time())')
( cd "$cwd" && bash -c "$cmd" ) > "$log" 2>&1
rc=$?
t1=$(python3 -c 'import time;print(time.time())')
dur=$(python3 -c "print(f'{$t1-$t0:.1f}')")
{
  echo "### [$label] $(date '+%Y-%m-%d %H:%M:%S')"
  echo "cwd: $cwd"
  echo "cmd: $cmd"
  echo "exit: $rc   duration_s: $dur   output: logs/$label.log"
  echo
} >> "$G/commands.log"
echo "exit=$rc dur=${dur}s log=$log"
exit $rc
