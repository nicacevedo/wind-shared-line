#!/bin/bash
# Gate-1 reruns of course-package (C) scripts against A@2c542f3, outputs to scratch only.
SCR=<scratch>
CF=<workspace>/WargameOverfitVersion/course_final
A=$SCR/wt/A_2c542f3_input; PY=$SCR/venvs/A/bin/python; PYF=$SCR/venvs/F/bin/python; L=$SCR/runlogs; O=$SCR/rerun
export PYTHONDONTWRITEBYTECODE=1
mkdir -p $O
run(){ name=$1; shift; s=$(date +%s); echo "## CMD: $*" > $L/$name.log; echo "## CWD: $(pwd)" >> $L/$name.log; echo "## START: $(date -Iseconds)" >> $L/$name.log; "$@" >> $L/$name.log 2>&1; rc=$?; e=$(date +%s); echo "## EXIT: $rc" >> $L/$name.log; echo "## DURATION_S: $((e-s))" >> $L/$name.log; echo "$name rc=$rc dur=$((e-s))s"; }
cd $CF
run C_smoke_A_matched_benchmark $PY -I scripts/A_matched_benchmark.py --upstream $A --out $O/smoke --limit 2 --workers 2
run C_rerun_A_matched_benchmark_highs $PY -I scripts/A_matched_benchmark.py --upstream $A --out $O/A_rule_benchmark/highs --workers 4
run C_rerun_A_matched_benchmark_gurobi $PY -I scripts/A_matched_benchmark.py --upstream $A --out $O/A_rule_benchmark/gurobi_crosscheck --workers 4 --solver GUROBI
run C_rerun_A_benchmark_analysis $PY -I scripts/A_benchmark_analysis.py --bench $O/A_rule_benchmark --committed $A/results/coordination_information/daily.csv --out $O/A_rule_benchmark/analysis
run C_rerun_A_learning_analysis $PY -I scripts/A_learning_analysis.py --upstream $A --out $O/A_learning
run C_demo_trace $PYF -I scripts/demo_trace.py --day 2025-04-15 --regime switch
rm -rf $SCR/cf_copy; cp -R $CF $SCR/cf_copy; cd $SCR/cf_copy
run C_course_final_tests $PYF -m unittest discover -s tests -v
echo "A clean after: $(git -C $A status --porcelain | wc -l)"
