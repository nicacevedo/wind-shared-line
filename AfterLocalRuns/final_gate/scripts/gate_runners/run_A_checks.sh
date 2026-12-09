#!/bin/bash
# Gate-1 rerun of repo A documented checks at pin 2c542f3, isolated clone + venv.
SCR=<scratch>
A=$SCR/wt/A_2c542f3; PY=$SCR/venvs/A/bin/python; L=$SCR/runlogs
cd $A
run(){ name=$1; shift; s=$(date +%s); echo "## CMD: $*" > $L/$name.log; echo "## START: $(date -Iseconds)" >> $L/$name.log; "$@" >> $L/$name.log 2>&1; rc=$?; e=$(date +%s); echo "## EXIT: $rc" >> $L/$name.log; echo "## DURATION_S: $((e-s))" >> $L/$name.log; echo "$name rc=$rc dur=$((e-s))s"; }
export PYTHONPATH=code
run A_pytest $PY -m pytest -q
for s in coordination_information opponent_learning strategic_violations violation_summary monitor_records; do run A_rerun_$s $PY code/scripts/$s.py; done
git status --short > $L/A_git_status_after_rerun.txt; echo "git status lines: $(wc -l < $L/A_git_status_after_rerun.txt)"
git status --short --untracked-files=no | wc -l
