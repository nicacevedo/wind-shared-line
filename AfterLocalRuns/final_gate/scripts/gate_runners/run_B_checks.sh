#!/bin/bash
# Gate-1 rerun of repo B documented checks at fleet pin 59fbe09, isolated clone + venv.
SCR=<scratch>
B=$SCR/wt/B_59fbe09; PY=$SCR/venvs/B/bin/python; L=$SCR/runlogs
cd $B
run(){ name=$1; shift; s=$(date +%s); echo "## CMD: $*" > $L/$name.log; echo "## START: $(date -Iseconds)" >> $L/$name.log; "$@" >> $L/$name.log 2>&1; rc=$?; e=$(date +%s); echo "## EXIT: $rc" >> $L/$name.log; echo "## DURATION_S: $((e-s))" >> $L/$name.log; echo "$name rc=$rc dur=$((e-s))s"; }
run B59_check_repository $PY tools/check-repository.py
run B59_python_checks $PY simulation/multi-generator/python_checks.py
run B59_unittest $PY -m unittest discover -s tests -v
git status --short > $L/B59_git_status_after.txt; echo "git status lines: $(wc -l < $L/B59_git_status_after.txt)"
