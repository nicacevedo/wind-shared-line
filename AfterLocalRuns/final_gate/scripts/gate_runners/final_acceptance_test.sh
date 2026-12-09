#!/bin/bash
# Final acceptance test: unzip into an empty folder, check hashes, build fresh environments, run the smoke test.
SCR=<scratch>; FG=<workspace>/AfterLocalRuns/final_gate; T=$SCR/finaltest
rm -rf $T && mkdir -p $T && cd $T && unzip -q $FG/prototype/Wargame_Prototype.zip && cd Wargame_Prototype
{
  echo "## Final acceptance test of prototype/Wargame_Prototype.zip (sha256 $(shasum -a 256 $FG/prototype/Wargame_Prototype.zip | cut -c1-64))"
  echo "## unzip into an empty folder; shasum -a 256 -c SHA256SUMS; then PYTHON=python3.13 bash run_smoke.sh with no existing environments"
  echo "## START: $(date -Iseconds)"; s=$(date +%s)
  ok=$(shasum -a 256 -c SHA256SUMS 2>&1 | grep -c ': OK$'); bad=$(shasum -a 256 -c SHA256SUMS 2>&1 | grep -vc ': OK$')
  echo "## integrity: $ok files OK, $bad not OK"
  PYTHON=python3.13 bash run_smoke.sh > $T/smoke_stdout.txt 2>&1; rc=$?
  grep -v '^\[notice\]' $T/smoke_stdout.txt | grep -v '^$'
  echo "## EXIT: $rc"
  echo "## DURATION_S (environment build + smoke): $(( $(date +%s)-s ))"
} > $T/final_smoke.log 2>&1
sed -e "s|$SCR|<scratch>|g" $T/final_smoke.log > $FG/logs/smoke_fresh_env.log
cat $FG/logs/smoke_fresh_env.log
