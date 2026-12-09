#!/bin/bash
# Runs the README section-3 batch commands from an unpacked archive copy and compares with saved outputs.
SCR=<scratch>
R=$SCR/batchtest/Wargame_Prototype; O=$SCR/batchtest/out; PY=$SCR/venvs/A/bin/python
rm -rf $SCR/batchtest && mkdir -p $SCR/batchtest $O && cp -R $SCR/proto/Wargame_Prototype $SCR/batchtest/ && cd $R
run() { label=$1; shift; s=$(date +%s); bash -c "$*" > $O/$label.log 2>&1; rc=$?; echo "$label exit=$rc dur=$(( $(date +%s)-s ))s"; }
run highs "$PY -I course_package/scripts/A_matched_benchmark.py --upstream repos/A_2c542f3 --out $O/A_rule_benchmark/highs --workers 4"
run gurobi "$PY -I course_package/scripts/A_matched_benchmark.py --upstream repos/A_2c542f3 --out $O/A_rule_benchmark/gurobi_crosscheck --workers 4 --solver GUROBI"
run analysis "$PY -I course_package/scripts/A_benchmark_analysis.py --bench $O/A_rule_benchmark --committed repos/A_2c542f3/results/coordination_information/daily.csv --out $O/A_rule_benchmark/analysis"
run learning "$PY -I course_package/scripts/A_learning_analysis.py --upstream repos/A_2c542f3 --out $O/A_learning"
run smoke "$PY -I course_package/scripts/A_matched_benchmark.py --upstream repos/A_2c542f3 --out $O/smoke --limit 2 --workers 2"
run compare_A "$PY -I verification/scripts/compare_reruns.py --saved course_package/results --rerun $O --out $O/reruns_vs_saved.csv"
tail -1 $O/compare_A.log
run A_scripts "rm -rf $O/Acopy && cp -R repos/A_2c542f3 $O/Acopy && cd $O/Acopy && for s in coordination_information opponent_learning strategic_violations violation_summary monitor_records; do $PY code/scripts/\$s.py || exit 1; done && find . -name __pycache__ -prune -exec rm -rf {} + ; diff -rq $R/repos/A_2c542f3 $O/Acopy -x __pycache__ && echo 'A results identical to archive copy'"
tail -1 $O/A_scripts.log
run multi "cd repos/B_59fbe09 && for x in 64-multi-stage-games 65-multi-censored-learning 66-multi-repeated-learning; do $PY simulation/experiments/\$x.py --output $O/multi/\$x.dat || exit 1; done"
for x in 64-multi-stage-games 65-multi-censored-learning 66-multi-repeated-learning; do $PY -I $SCR/numcmp.py $R/repos/B_59fbe09/results/$x.dat $O/multi/$x.dat; done
run fleet "cd repos/B_59fbe09 && $PY simulation/run-all.py --fleet-only --output-dir $O/fleet && $PY simulation/multi-generator/check-baselines.py $O/fleet --suite fleet"
grep -E "PASS|DIFF|failed" $O/fleet.log | tr '\n' ' '; echo
run figure "$SCR/venvs/F/bin/python -I report/make_figure.py --b-root repos/B_59fbe09 --out-dir $O/figure && cmp report/fleet74_paired.csv $O/figure/fleet74_paired.csv"
run claims "$PY -I verification/scripts/verify_claims.py --cf course_package --a repos/A_2c542f3 --a-w1 repos/A_e98a794 --b59 repos/B_59fbe09 --b55 repos/B_3460693 --logs verification/logs/runs --evidence verification/evidence --fig-csv report/fleet74_paired.csv --out $O/claims.csv"
tail -1 $O/claims.log
