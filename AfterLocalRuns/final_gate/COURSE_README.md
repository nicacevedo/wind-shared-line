# Wargame prototype: wind–storage owners sharing a grid connection

6.S974 / 2.S988 / 1.S980, Wargame Deliverable 3 (Workshop 2). Team: Nicolás Acevedo Villena, Subham Saha, Ziqi Wei.
The final report is `report/report.pdf`. This archive holds the code, inputs, saved results and checks behind every number in it.

## What is in this archive

| Folder | Contents | Source |
|---|---|---|
| `report/` | Final report (`report.pdf`, `report.tex`), its figure `fleet_paired.pdf`, the figure data `fleet74_paired.csv` and the script `make_figure.py` that regenerates both | this gate |
| `repos/A_2c542f3/` | **Game 1** dispatch model: ERCOT inputs (`data/processed/*.parquet`), each owner's LP, ε-Nash by damped best responses, realization, belief learning, reserve/outage counterfactuals, committed results | repo A `alcohol-freeWhisky/colocated-wind-storage-wargame` @ `2c542f3` (public), without its legacy `archive/` folder |
| `repos/B_eb7beea/` | **Game 2** historical reporting game (experiments 39/41/45) and the adapter that reads A's records | repo B `subhamsaha1997/wargame` @ `eb7beea` (public) |
| `repos/B_3460693/` | Experiment 55: observation designs (aggregate meter, SOC telemetry, component meters) | repo B @ `3460693` |
| `repos/B_59fbe09/` | **Game 3** synthetic repeated fleet game (experiments 71–78) and controlled learning benchmarks (64–66) | repo B @ `59fbe09` |
| `repos/A_e98a794/` | The archived Workshop 1 report (one file) | repo A @ `e98a794` |
| `inputs/B_historical_prepared/` | Game 2 inputs written by B's adapter from A @ `2c542f3`, with its manifest (`verified: true`) | adapter run in this gate |
| `course_package/` | Matched rule benchmark, learning reanalysis, stress and inspection studies, saved traces, figures, tables, tests, environment files, logs | private team repo C @ `a79cdc0`, copied verbatim |
| `examples/fleet_episode.py` | Runs one Game 3 episode with chosen controls and saves its trace | this gate (wrapper around B's `fleet.episode`, no model changes) |
| `verification/` | `claims_verified.csv` (every report number mapped to its source), verification scripts and the shell runners that produced the logs, rerun comparisons, logs, environment lists, and the submitted Workshop 1 report (`evidence/workshop1/`) | this gate |
| `slides_assets/` | B72 learning figure regenerated from the current B72 summary, for the presentation | this gate |
| `run_smoke.sh`, `DEMO.md` | Smoke test, and a short demonstration workflow for the 12-minute presentation | this gate |

`course_package/report_candidate/` is an earlier report draft that the course-package tests read. **The submitted report is `report/report.pdf`.**

## 1. Smoke test (about 2 minutes, plus about 3 minutes to build environments the first time)

Requirements: Python 3.13 and internet access for `pip` on the first run. Everything is written to `./smoke_out`; the archive files are not modified.

```sh
bash run_smoke.sh                                   # builds smoke_out/venvA and smoke_out/venvF from course_package/env/
PY_A=/path/to/python PY_F=/path/to/python bash run_smoke.sh   # or reuse interpreters that already have those packages
```

Expected output (from a fresh unzip with newly built environments this took about 2 minutes in total; `verification/logs/smoke_fresh_env.log` has the recorded run):

```
PASS  1_A_tests                  23 passed
PASS  2_benchmark_2days          40 owner-day rows matched (expected 40); max |diff| 0
PASS  3_demo_trace               (one day of dispatch and beliefs)
PASS  4_course_tests             OK  (10 tests)
PASS  5_game2_historical         39/41/45 identical to saved outputs (version header line aside)
PASS  6_fleet_74                 fingerprint dbc35e15, reference dbc35e15
PASS  7_report_figure            figure data identical to report/fleet74_paired.csv
PASS  8_claims                   116 claim rows; 116 pass; 0 mismatch
PASS  9_fleet_single_episode     wrote episodes.csv and trace.csv
smoke test: 9 passed, 0 failed
```

`course_package/env/requirements_A_py313.txt` (Game 1, B scripts, verification) and `requirements_figures_py313.txt` (figures, course tests) are `pip freeze` lists of the environments that produced the results. Game 2 and Game 3 need only the Python standard library plus numpy/scipy. `gurobipy` is included only for the optional Gurobi cross-check (free restricted licence); the default solver is HiGHS.

## 2. Running one game, with scenario and strategy controls

Paths below are relative to the archive root. `$PY` is an interpreter with `course_package/env/requirements_A_py313.txt` and `$PY_F` one with `requirements_figures_py313.txt` (after the smoke test: `smoke_out/venvA/bin/python` and `smoke_out/venvF/bin/python`).

**Game 1: one day of dispatch (five owners, 24 hours).**

```sh
$PY -I course_package/scripts/demo_trace.py --day 2025-04-15 --regime switch      # prints dispatch and the belief path
$PY -I course_package/scripts/A_matched_benchmark.py --upstream repos/A_2c542f3 --out out/g1 --limit 1 --workers 1
```

* Policies: `C_P` (central planner), `D_P_EQ_FULL` (ε-Nash, rival plans known), `D_P_EQ_NONE` (zero-rival forecast) and `RULE_A` (price-threshold rule). Rule thresholds are the 50th/75th price percentiles of the first 30 days; days 31–60 are held out.
* `--limit N` runs the first N days of 1 March–30 April 2025. `--solver GUROBI` swaps the LP solver.
* Belief regimes in `demo_trace.py`: `fixed`, `switch` (the largest rival changes at noon), `adaptive`.
* Model parameters (battery ratios, POI factor, $100/MWh overflow charge, damping, $1 ε tolerance) are in `repos/A_2c542f3/config/base.yaml`. For sensitivity runs, copy and edit the copy.

**Game 2: historical reporting game against a committed audit policy.**

```sh
cd repos/B_eb7beea
$PY experiments/41-historical-sequential-budget.py --input-dir ../../inputs/B_historical_prepared --runs 100 --seed 20261207 --output ../../out/41.dat
```

Controls: `--seed`, `--sigma` (reference-meter SD, MW), `--alpha` (screen size), `--fine`, `--audit-cost`, `--report-reward`, `--day`, `--audit-p`. The policy grid (audit probabilities, daily budgets 1/3/6) is listed in each `.dat` header.

To re-prepare the inputs with the adapter's own commit check, use a git clone of A (the archive copy has no `.git`):
`git clone https://github.com/alcohol-freeWhisky/colocated-wind-storage-wargame A && git -C A checkout 2c542f3`, then
`cd repos/B_eb7beea && WARGAME_UPSTREAM=<path to A> $PY historical/prepare.py --mode cached --output-dir ../../out/prepared`.
The smoke test instead checks that the three prepared files equal A's committed outputs by SHA-256.

**Game 3: one synthetic fleet episode (10 owners, 50 windows, audit budget 50).**

```sh
$PY -I examples/fleet_episode.py --policy belief --defense D2 --scenario stationary --reps 5 --out out/fleet
```

* Owner policies: `truth random fixed nash0 belief q over under` (`belief` = belief learner, `q` = contextual action-value learner).
* Defenses: `D0` binary alarm, `D1` fixed weights, `D2` learned weights, `D3` protected floor with clipped weights, plus `uniform`, `omnibus-risk`, `weighted-uniform`, `optional-omnibus`, `optional-economic`.
* Conditions: `nominal stationary shift noise rare holdout defense-switch`. Also `--horizon`, `--budget`, `--fine`, `--rep`, `--reps`, `--seed`.
* Replication `r` with `--seed 20261210` is exactly replication `r` of experiments 71–78. For example, 100 replications of the command above reproduce the B74 stationary/D2 summary (mean unrecovered gain $26,277.55/episode, violation rate 41.72%, 50 audits).

## 3. Reproducing the report's results

| Report section | Command (from the archive root unless stated) | Time measured in this gate |
|---|---|---|
| d: rule vs ε-Nash vs central, 60 days | `$PY -I course_package/scripts/A_matched_benchmark.py --upstream repos/A_2c542f3 --out out/bench/highs --workers 4` | 85 s |
| d: Gurobi cross-check | the same with `--solver GUROBI --out out/bench/gurobi_crosscheck` | 87 s |
| d: paired statistics, convergence checks | `$PY -I course_package/scripts/A_benchmark_analysis.py --bench out/bench --committed repos/A_2c542f3/results/coordination_information/daily.csv --out out/bench/analysis` | 2 s |
| e: learning reanalysis | `$PY -I course_package/scripts/A_learning_analysis.py --upstream repos/A_2c542f3 --out out/learning` | 5 s |
| c, e, f: A's documented scripts (learning, violations, monitor records) | copy `repos/A_2c542f3` elsewhere, then in the copy `for s in coordination_information opponent_learning strategic_violations violation_summary monitor_records; do PYTHONPATH=code $PY code/scripts/$s.py; done`; `diff -r` against the archive copy shows no change. (`course_package/COURSE_README.md` omits `PYTHONPATH=code`; it is required.) | 3.6 min |
| c, d, f: Game 2 experiments 39/41/45 | as in section 2 with each experiment name, `--runs 100 --seed 20261207` | 5 s |
| g: experiment 55 (observation designs) | `cp -R course_package out/cp && B_OPS=$PWD/repos/B_3460693 B_PY=$PY CF=$PWD/out/cp $PY -I course_package/scripts/B_runners/b_exp55_runner.py && B_OPS=$PWD/repos/B_3460693 CF=$PWD/out/cp $PY -I course_package/scripts/B_runners/b_exp55_analyze.py` | 17 s |
| e: controlled benchmarks 64–66 | `cd repos/B_59fbe09 && $PY simulation/experiments/64-multi-stage-games.py --output ../../out/multi/64-multi-stage-games.dat` (same for 65, 66) | 1 min |
| e, f, g: fleet experiments 71–78 | `cd repos/B_59fbe09 && $PY simulation/run-all.py --fleet-only --output-dir ../../out/fleet && $PY simulation/multi-generator/check-baselines.py ../../out/fleet --suite fleet` | 2 min |
| f, g: fixed-input stress test and inspection game | see `course_package/COURSE_README.md`, row "Standalone stress test and inspection game" | 20 s |
| g: report figure | `$PY_F -I report/make_figure.py --b-root repos/B_59fbe09 --out-dir out/figure` | 1 s |
| all: claim check | `$PY -I verification/scripts/verify_claims.py --cf course_package --a repos/A_2c542f3 --a-w1 repos/A_e98a794 --b59 repos/B_59fbe09 --b55 repos/B_3460693 --logs verification/logs/runs --evidence verification/evidence --fig-csv report/fleet74_paired.csv --out out/claims.csv` | 1 s |

The report's tables are typeset in `report.tex`. `verification/claims_verified.csv` maps each tabulated or quoted number to its source file, row or aggregation, sample and units, and `verify_claims.py` recomputes it from the lowest-level saved record.

## 4. Reading the output

| File | Meaning and units |
|---|---|
| `course_package/results/A_rule_benchmark/highs/owner_day.csv` | One row per day × policy × owner. `operating_margin` = Σ price × accepted export − $10 × discharge ($/day). `fee_share` = $100 × attempted overflow / 5. `net_settlement` = margin − fee share. `threshold_calibration_day` marks the 30 days used to set the rule. |
| `.../policy_day_diagnostics.csv` | `attempted_overflow_mwh` (requests above K), `max_unilateral_gain_usd` (ε-Nash residual), `converged`, terminal-SOC gap. |
| `course_package/results/A_learning/committed_matched_beliefs/hourly.csv` | Hourly trace per day, regime, method and farm. `prior` is the belief used for the hour's plan; `posterior` is the updated belief. A curtailed `accepted` reveals the rival aggregate exactly; full acceptance gives only a bound; zero request gives nothing. |
| `course_package/results/A_violations/hourly.csv` | Hourly dispatch for compliant, reserve-floor-removed and announced-outage cases; `deficit` is reserve shortfall (MWh). |
| `course_package/results/B_historical/*.dat`, `out/*.dat` | Game 2 tables. Each header lists input SHA-256s, parameters and column definitions. Values are exact expectations over reference noise (20 days × 6 windows), $/day unless stated; for example, B41's columns are budget, audit probability after an alarm, expected utility, gross gain, expected audits, verified reports, violating windows and monitor audit cost. |
| `examples/fleet_episode.py` → `episodes.csv` | One row per replication: `unrecovered` (positive misreporting gain not recovered by audits, $/episode), `violation` (share of owner-windows misreported), `audits`, `falseAlarm` (alarm rate on truthful reports), `unused` (unused feasible export, MWh/episode), `over`/`under`/`mixed` (shares of over-, under- and mixed misreports). |
| `.../trace.csv` | One row per replication × window: `unrecovered` ($), `violation`/`over`/`under`/`mixed` (counts of the 10 owners), `auditBel` (owners' learned audit probability for their chosen reports, summed), `audits`. |
| `repos/B_59fbe09/results/multi-generator/7x-*-summary.json` | Fleet summaries: one entry per arm (policy, defense, scenario, horizon, budget, fine) with means, 95% normal Monte Carlo intervals, empirical p95, and paired contrasts. B74 uses 100 paired seeds; B78 uses 50. |
| `verification/claims_verified.csv` | One row per report claim: reported value, recomputed value, result, source repo/commit/path, aggregation, sample and units, command. |

## 5. Scope of the claims

All results are offline simulations on historical ERCOT inputs (Game 1, Game 2) or synthetic data (Game 3). Fees, reports, meters, audits and fines are stipulated model elements, so no real misconduct, detection rate or market rule is inferred. The three games are linked but not one jointly solved physical game. The ε-Nash solution is an equilibrium of each hour's open-loop planning game executed in receding horizon, not a feedback equilibrium. Beliefs reset daily in Game 1, so there is no long-run learning claim.

## 6. Provenance

Commits: A `2c542f3d733c2d76a79e57013b801dced9c2a47c`; Workshop 1 archive A `e98a794ae22c13500390699804d2a2fae5731042`; B historical `eb7beeaf015ac673aab0f662ceb4ab32eb7376f4`; B experiment 55 `3460693dc81741f0129da4a4f4d7b0320a566549`; B fleet `59fbe095119364b793e1398a83d5b1603a4d66af`; course package C `a79cdc0` (private repository; included here). Commands, exit codes, durations and comparisons for every rerun are in `verification/logs/` and `verification/evidence/`; `SHA256SUMS` lists a SHA-256 hash for every file in this archive (`shasum -a 256 -c SHA256SUMS` checks them).
