#!/bin/bash
SCR=<scratch>; B=$SCR/wt/B_59fbe09; PY=$SCR/venvs/B/bin/python; L=$SCR/runlogs
cd $B
for x in 64-multi-stage-games 65-multi-censored-learning 66-multi-repeated-learning; do
  s=$(date +%s)
  { echo "## CMD: python simulation/experiments/$x.py (documented defaults) --output <scratch>/rerun/multi/$x.dat"; echo "## CWD: $B HEAD=$(git rev-parse HEAD)"; echo "## START: $(date -Iseconds)";
    $PY simulation/experiments/$x.py --output $SCR/rerun/multi/$x.dat; echo "## EXIT: $?"; echo "## DURATION_S: $(( $(date +%s)-s ))"; } > $L/B59_rerun_$x.log 2>&1
  n=${x%%-*}
  ( cd simulation/multi-generator && $PY -c "
import sys; from pathlib import Path
from importlib import util
spec=util.spec_from_file_location('cb','check-baselines.py'); cb=util.module_from_spec(spec); spec.loader.exec_module(cb)
from python_checks import fingerprint
p=Path('$SCR/rerun/multi/$x.dat')
print('fingerprint', fingerprint(cb.read_rows(p)) if p.exists() else None, 'reference', cb.BASELINE[$n])
" ) >> $L/B59_rerun_$x.log 2>&1
  tail -3 $L/B59_rerun_$x.log
done
