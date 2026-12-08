# Wargame prototype: how to run it and read the output

This is the course-facing guide for the 6.S974 / 2.S988 / 1.S980 Wargame submission. Everything reported in `report_candidate/report.pdf` can be regenerated from two pinned repositories plus the scripts in this folder.

| Component | Pin | What it does |
|---|---|---|
| Repo A: `alcohol-freeWhisky/colocated-wind-storage-wargame` | `2c542f3` (origin/main) | Game 1. ERCOT inputs, each owner's linear program, ε-Nash by damped best responses, POI realization, information cells, belief learning, reserve and outage counterfactuals. |
| Repo B: `subhamsaha1997/wargame` | `eb7beea` (origin/main) | Game 2. Generator–monitor game, historical adapter (reads A's outputs and checks their SHA-256), experiments 39/41/44/45, synthetic multi-owner benchmark (Node.js). |
| Repo B, branch `paper/operational-storage` | `3460693` | Experiment 55: observation designs for operational storage. |
| `course_final/` (this folder) | — | Rule benchmark, analyses, standalone stress and inspection studies, figures, tables, tests, manifest. |

## 1. Setup (about 5 minutes)

```sh
export CF=$PWD                     # this course_final folder
export WORK=$(mktemp -d)
git clone https://github.com/alcohol-freeWhisky/colocated-wind-storage-wargame $WORK/A && git -C $WORK/A checkout 2c542f3
git clone https://github.com/subhamsaha1997/wargame $WORK/B && git -C $WORK/B checkout eb7beea
git -C $WORK/B worktree add $WORK/B_ops 3460693          # experiment 55 branch
export A_PIN=$WORK/A B_CLONE=$WORK/B B_OPS=$WORK/B_ops

python3.13 -m venv $WORK/venvA && $WORK/venvA/bin/pip install -r env/requirements_A_py313.txt
python3.13 -m venv $WORK/venvF && $WORK/venvF/bin/pip install -r env/requirements_figures_py313.txt
python3 -m venv $WORK/venvB && $WORK/venvB/bin/pip install -r $B_CLONE/requirements.txt   # numpy, scipy
export B_PY=$WORK/venvB/bin/python
```

The A data (`data/processed/*.parquet`) is committed in repo A, so nothing needs downloading. The default solver is CVXPY with HiGHS (A's pinned configuration). `--solver GUROBI` uses the free restricted Gurobi license and is only a cross-check. Node 18+ is needed for B's multi-owner benchmark. Tectonic (or any LaTeX) is needed only to rebuild the PDF.

## 2. Smoke test (under 1 minute)

```sh
$WORK/venvA/bin/python -I scripts/A_matched_benchmark.py --upstream $A_PIN --out $WORK/smoke --limit 2 --workers 2
$WORK/venvF/bin/python -I scripts/demo_trace.py --day 2025-04-15 --regime switch
$WORK/venvF/bin/python -m unittest discover -s tests -v
```

The first command solves 2 days × 4 policies (8 rows in `policy_day_diagnostics.csv`; logged run: `logs/smoke_A_matched_benchmark.log`). The second prints a demonstration trace. The third checks every reproduction gate and every number quoted in the report (10 tests).

## 3. Batch runs: the essential results only

| Result (report section) | Command | Time |
|---|---|---|
| A tests | `cd $A_PIN && $WORK/venvA/bin/python -m pytest -q` (23 pass) | 35 s |
| Rule vs ε-Nash vs central, 60 days (d) | `$WORK/venvA/bin/python -I scripts/A_matched_benchmark.py --upstream $A_PIN --out results/A_rule_benchmark/highs --workers 4` | 1 min |
| Solver cross-check (d) | same with `--solver GUROBI --out results/A_rule_benchmark/gurobi_crosscheck` | 1 min |
| Statistics, reproduction and convergence checks (d) | `$WORK/venvA/bin/python -I scripts/A_benchmark_analysis.py --bench results/A_rule_benchmark --committed $A_PIN/results/coordination_information/daily.csv --out results/A_rule_benchmark/analysis` | 5 s |
| Learning, violations and monitor records (e, f) | `cd $A_PIN && for s in opponent_learning strategic_violations violation_summary monitor_records; do $WORK/venvA/bin/python code/scripts/$s.py; done && git status --short` (empty output = byte-identical to the committed results) | 2 min |
| Learning characterization (e) | `$WORK/venvA/bin/python -I scripts/A_learning_analysis.py --upstream $A_PIN --out results/A_learning` | 20 s |
| Game 2 on historical inputs (c, d, f) | `cd $B_CLONE && WARGAME_UPSTREAM=$A_PIN $B_PY historical/prepare.py --mode cached && $B_PY $CF/scripts/B_runners/run_B.py` | 10 s |
| Experiment 55, observation designs (g) | `$B_PY scripts/B_runners/b_exp55_runner.py && $B_PY scripts/B_runners/b_exp55_analyze.py` | 30 s |
| Multi-owner synthetic benchmark (e, f) | `bash scripts/B_runners/run_B_multigen.sh && node scripts/B_runners/compare_B_multigen.cjs $B_CLONE/multi_generator/results results/B_multi_generator/rerun results/B_multi_generator/reproduction_check.csv results/B_multi_generator/reproduction_detail.csv` | 1 min |
| Standalone stress test and inspection game (f, g) | `mkdir -p $WORK/v2 && cp scripts/v2_standalone/*.py $WORK/v2 && cd $WORK/v2 && for s in "nominal_benchmark.py --runs 60 --seed 6974 --out ." "defensive_stress.py --runs 1000 --seed 6974 --out ." inspection_check.py inspection_generalization.py verify_bundle.py make_figure.py; do $WORK/venvF/bin/python -I $s; done && cp *.csv *.json *.pdf $CF/results/V2_standalone/` (the scripts read and write their working folder) | 20 s |
| Figures and tables | `cd figures && $WORK/venvF/bin/python -I make_figures.py; cd ../tables && $WORK/venvF/bin/python -I make_tables.py` | 5 s |
| Report PDF | `cd report_candidate && tectonic -X compile report.tex` | 10 s |
| Manifest | `$WORK/venvF/bin/python -I scripts/build_manifest.py --a-pin $A_PIN --b-clone $B_CLONE --py-a $WORK/venvA/bin/python --py-fig $WORK/venvF/bin/python --py-b $B_PY` | 5 s |

Every command, its exit code and its wall time from the recorded runs is in `run_manifest.json` and `logs/`. Failures are logged too: 3 of B's plotting tests fail at the `make` figure step because no plotter is installed, and gnuplot figure steps are skipped. Neither affects any reported number.

## 4. Choosing policies, scenarios and parameters

* **Policies (Game 1):** `A_matched_benchmark.py` runs `C_P` (central planner), `D_P_EQ_FULL` (ε-Nash with rival plans known), `D_P_EQ_NONE` (each owner optimizes against a zero-rival forecast) and `RULE_A` (price-threshold rule). Rule thresholds are the 50th/75th percentiles of the first 30 days' real-time prices; days 31–60 are held out.
* **Days:** `--limit N` runs the first N days. Repo A's `config/base.yaml` sets the window (1 March–30 April 2025), battery ratios, the POI factor `kappa_K`, the \$100/MWh overflow charge, damping and the \$1 equilibrium tolerance. Copy the config and edit it for sensitivity runs; never edit the pinned file in place.
* **Solver:** `--solver GUROBI` (or any installed CVXPY solver) overrides HiGHS in memory only.
* **Game 2:** B's experiments take `--seed`, `--sigma` (reference-meter sd, MW), `--alpha`, `--fine`, `--audit-cost` and `--report-reward`. The policy grids (audit probabilities, budgets) are listed in each `.dat` header.
* **Experiment 55:** `--horizon`, `--window-hours`, `--runs`, `--draws`, `--sigma`, `--seed`.
* **Stress test:** `defensive_stress.py --runs --seed`. Scenarios are defined at the top of the script and recorded in `stress_metadata.json`.

## 5. Reading the output

| File | Unit and meaning |
|---|---|
| `results/A_rule_benchmark/highs/owner_day.csv` | One row per day × policy × owner. `operating_margin` = Σ price × accepted export − \$10 × discharge (\$/day). `fee_share` = \$100 × attempted overflow / 5. `net_settlement` = margin − fee share. `threshold_calibration_day` = True for the 30 days used to set the rule. |
| `.../policy_day_diagnostics.csv` | `attempted_overflow_mwh` (Σ requests above K); `realized_overflow_mwh` (≈0 by construction); `max_unilateral_gain_usd` (ε-Nash residual); `converged`; terminal-SOC gap; simultaneous charge and discharge hours. |
| `results/A_rule_benchmark/analysis/matched_policy_comparison.csv` | Paired same-day differences with 95% bootstrap (10,000 draws over days, seed 6974) and t intervals, 5th-percentile and worst day, and days positive. |
| `results/A_learning/committed_matched_beliefs/hourly.csv` | Hourly trace per day/regime/method/farm. `prior` = belief b_t used for the hour-t plan; `posterior` = b_{t+1}. `request`/`accepted` reveal the rival aggregate (exact if cut back, bound if fully accepted, nothing if request = 0). |
| `results/A_violations/hourly.csv` | Hourly dispatch for the compliant, reserve-floor-removed and announced-outage cases. `deficit` = reserve shortfall (MWh). |
| `results/B_historical/*.dat` | gnuplot-style tables. Every header lists the inputs' SHA-256, parameters and column definitions. All values are exact expectations over the reference noise (20 days × 6 four-hour windows), in \$/day unless stated. |
| `results/B_exp55/analysis_default_H168_T4.json` | Per-design honest and discrepant alarm rates across 100 weeks, plus per-window denominators (share of windows where the discrepancy is visible, and alarm rate given it is visible). |
| `results/V2_standalone/stress_summary.csv` | Normalized cost, loss mean/SD/p95/worst, verified fraction and audits per scenario × design (1,000 episodes). |
| `figures/fig*_data.csv`, `tables/table*.csv` | The exact numbers plotted and tabulated. |

**Demonstration (for the presentation):** `scripts/demo_trace.py` prints one day of ε-Nash dispatch for the fleet: requests hit K = 156.95 MW, overflow appears at the evening wind peak, and SOC returns to its initial level. It then prints the focal owner's belief path. Before noon, exact observations leave the belief at 0.5 because both candidate rival models predict the same aggregate. Uninformative hours then pull the belief back toward 0.5 by the factor 0.96.

## 6. Scope of the claims

All results come from offline simulations on historical ERCOT inputs or on synthetic data. Fees, reports, meters, audits and fines are stipulated model elements. No real misconduct, detection rate or market rule is inferred. The ε-Nash solution is an equilibrium of each hour's open-loop planning game, executed in receding horizon; it is not a feedback equilibrium. Beliefs reset daily, so no long-run learning claim is made.
