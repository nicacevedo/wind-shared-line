#!/bin/bash
# usage: runlog.sh <cwd> <logfile-for-output> <command...>
LOG=/Users/nacevedo/Documents/Github/wind-shared-line/SecondFinalGateReview/return_to_chatgpt/verification_logs/gate_V/commands.log
CWD="$1"; shift; OUT="$1"; shift
START=$(date -u +%Y-%m-%dT%H:%M:%SZ)
cd "$CWD" || exit 99
bash -c "$*" > "$OUT" 2>&1
RC=$?
END=$(date -u +%Y-%m-%dT%H:%M:%SZ)
printf '[%s -> %s] cwd=%s\n  $ %s\n  exit=%s output=%s\n' "$START" "$END" "$CWD" "$*" "$RC" "$OUT" >> "$LOG"
exit $RC
