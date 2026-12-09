#!/bin/bash
# Independent reproduction of B historical experiments 39/41/45 at eb7beea with documented settings.
SCR=<scratch>
B=$SCR/wt/B_eb7beea; PY=$SCR/venvs/B/bin/python; L=$SCR/runlogs; OUT=$SCR/rerun/B_historical; mkdir -p $OUT
cd $B
run(){ name=$1; shift; s=$(date +%s); echo "## CMD: $*" > $L/$name.log; echo "## CWD: $(pwd) HEAD=$(git rev-parse HEAD)" >> $L/$name.log; echo "## START: $(date -Iseconds)" >> $L/$name.log; "$@" >> $L/$name.log 2>&1; rc=$?; e=$(date +%s); echo "## EXIT: $rc" >> $L/$name.log; echo "## DURATION_S: $((e-s))" >> $L/$name.log; echo "$name rc=$rc dur=$((e-s))s"; }
export WARGAME_UPSTREAM=$SCR/wt/A_2c542f3_input
run Beb_prepare $PY historical/prepare.py --mode cached
for x in 39-historical-strategic-response 41-historical-sequential-budget 45-historical-monitor-design; do
  run Beb_$x $PY experiments/$x.py --input-dir $B/results/historical/baseline --runs 100 --seed 20261207 --output $OUT/$x.dat
done
run Beb_unittest $PY -m unittest discover -s tests -v
