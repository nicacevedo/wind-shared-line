# STATUS: Wargame final submission evidence package

*Prepared 2026-12-08 for the 9 December 2026 deadline. Location: `WargameOverfitVersion/course_final/`, a new directory. Nothing outside it was modified.*

## Summary

Every Deliverable 3 section (a–h) and all nine Scope questions now have computed evidence from the two pinned repositories, plus clearly labeled synthetic studies where no historical counterpart exists. The candidate report compiles to **7 main-body pages + 1 page of references + 1 optional appendix page**: `report_candidate/report.pdf`. Its numbers are checked against `results/` by `tests/`.

Main changes from the V2 report:
1. A **matched historical rule benchmark** replaces the synthetic one (P1). It uses A's own rule and solver on the same 60 days: ε-Nash beats the rule by \$6,241/day [3,524, 10,320] (median \$2,792; 50/60 days), and the central planner adds \$593/day.
2. **Learning reproduced byte-for-byte and characterized** (P2): weak recognition (8/20 vs 5/20), no forecast or payoff gain, contraction to 0.5 when data are uninformative, and no long-run claims (daily resets kept).
3. **Repository B historical results computed** (P3): budget and audit-cost trade-offs (41/45) and the misspecified screen (39, 24.2%), plus identifiability of fault vs strategic curtailment.
4. **Experiment 55 rerun with corrected denominators**, and the standalone stress test reproduced (P4).
5. Model corrections: information-cell labels; the zero-rival cell is not a Nash equilibrium; the exact-potential argument applies to the historical game; open-loop receding-horizon solution concept; `prior` semantics. See `report_updates.md` §3.

Requirement status (32 ids): Satisfied: 21, Satisfied (synthetic): 8, Blocked: 1, Partial: 1, Not applicable/guidance: 1.

## Blockers (team input required)

| Item | Status | What is needed |
|---|---|---|
| Written Workshop 1 feedback (D3FMT) | **Blocked** | Not found in the repos, `docs/`, `class_references/` or the context files. The candidate has a red placeholder in section a. Paste the feedback points, one sentence each on how they were addressed. |
| Team names (D3FMT) | Needs confirmation | Taken from the Workshop 1 report: Nicolas Acevedo Villena, Subham Saha, Ziqi Wei. Confirm spelling and order. |
| Slides (D3SLIDES) | Partial | Figures and a demonstration trace (`scripts/demo_trace.py`) are ready; the deck was not part of this task. |
| Page-limit interpretation | Decision recorded | Deliverable 3 says "up to 8 pages, excluding references" and does not mention appendices. The team's reading is that only the main body counts. The main body is 7 pages and self-contained, so the 1-page appendix can be dropped with no loss of required content. |

## Tests and runs

| Run | Result | Log |
|---|---|---|
| Repo A tests at `2c542f3` (Python 3.13 venv) | 23/23 pass | `logs/A_pytest_venv313.log` |
| Repo A documented scripts (learning, violations, summary, monitor records) | exit 0; all 18 committed result files **byte-identical** | `logs/A_documented_rerun.log` |
| Rule benchmark, 60 days × 4 policies, HiGHS | exit 0, 63 s; committed cells reproduced to 3e-11 \$/day | `logs/A_matched_benchmark.log` |
| Same, Gurobi 14 (restricted license) | exit 0; ≤ \$0.015/day from HiGHS | same |
| Smoke run (2 days) | exit 0, 9 s | `logs/smoke_A_matched_benchmark.log` |
| Repo B tests at `eb7beea` | 28/31 pass; **3 known failures** (plotting tests at the `make` figure step) | `logs/B_unittest.log` |
| B historical prepare + experiments 24/25/39/41/44/45 | all exit 0; inputs verified by SHA-256 against A@2c542f3 | `logs/B_prepare.log`, `logs/B_runs.log` |
| B experiment 55 tests + 5 runs + analysis | 3/3 tests pass; runs exit 0; duplicate run byte-identical | `logs/B_exp55_*.log` |
| B multi-owner benchmark (Node 22) | 6 scripts exit 0; outputs byte-identical or equal to ≤ 5e-13; gnuplot steps skipped (not installed) | `logs/B_multigen_*.log` |
| Standalone V2 studies | 6 scripts exit 0; stress and inspection outputs byte-identical to the V2 bundle; nominal-benchmark files (no longer used in the report) equal to ≤ 1.4e-14 | `logs/V2_rerun.log` |
| course_final tests | 10/10 pass | `logs/course_final_tests.log` |
| Report compile (tectonic 0.17) | exit 0, no overfull boxes | `logs/report_compile.log` |

## Requirement status (full columns in `requirements_verified.csv`)

| ID | Status | Justification | Evidence |
|---|---|---|---|
| M1 | Satisfied | Five owners, explicit actions/information/payoffs on 60 historical days; exact potential game; eps-Nash residual <= $0.997 on 60/60 days; HiGHS vs Gurobi <= $0.015/day. | `results/A_rule_benchmark/` |
| M2 | Satisfied | Belief-based learner vs frozen 50/50 and persistence on same 20 days; reproduced byte-for-byte; observation types, belief paths, forecast error characterized. | `results/A_learning/` |
| M3 | Satisfied | Sequential committed-policy game with hard daily budget {1,3,6}, alarm-only vs uniform policy classes, backward-induction owner response; exact expectations on 20 days x 6 windows. | `results/B_historical/41-*.dat, 45-*.dat` |
| M4 | Satisfied (synthetic) | Four observation designs on identical synthetic trajectories (nominal and contested) + priced dual-diagnostic stress test. Historical-input design comparison is policy-level only (B45). | `results/B_exp55/` |
| Q1 | Satisfied | Same inputs/days: eps-Nash minus rule +$6,241/day [3,524, 10,320], median $2,792, 50/60 days; held-out 30 days +$8,380 [3,301, 16,388]. | `tables/table1_dispatch.csv` |
| Q2 | Satisfied | Historical residual max $0.997 (median $0.14); eps-Nash beats zero-rival heuristic by $1,343/day [976, 1,739] and rule; central adds $593 [353, 863]. No universal-superiority claim (10/60 days rule better). | `results/A_rule_benchmark/analysis/benchmark_checks.json, matched_policy_comparison.csv` |
| Q3 | Satisfied | Recognition 8/20 switch vs 5/20 control; afternoon belief +0.049 [0.009, 0.098]; 94 exact/310 bound/76 none observations; no forecast (+0.10 MW) or payoff (-$2.85 [-23.89, 14.42]) gain. | `results/A_learning/recognition_recomputed.csv, belief_by_hour_quantiles.csv, observation_types.csv` |
| Q4 | Satisfied | Finite-horizon characterization: <=2 crossings of 0.5/day, 15/480 decision changes, uninformative-update contraction verified on 228 updates; daily resets -> no asymptotic or collusion claim. Synthetic: simultaneous BR 2-cycle … | `results/A_learning/belief_dynamics_*.csv` |
| Q5 | Satisfied | Modeled vulnerabilities only: incentive conflict (focal +$90, peers -$133, fleet -$43/day), unobservable availability (fault vs strategic curtailment identical records), misspecified screen (24.2% windows violated vs 0%). No … | `results/A_violations/` |
| Q6 | Satisfied | Owner knows committed policy and remaining budget; best response by backward induction; gain 1,347 -> 1,111/711/245 $/day at B=1/3/6. Commitment response, not online learning of an unknown policy (stated). | `results/B_historical/41-*.dat, 45-*.dat` |
| Q7 | Satisfied (synthetic) | Frozen mixed policy selected on forward-looking class keeps cost 1.49 vs held-out myopic class; alarm-based 0.15 vs 7.52. Omitted-hour screen exploited 100/100 vs 0/100 at equal 2.5% alarm rate. Historical: best policy depends … | `results/V2_standalone/inspection_generalization.csv` |
| Q8 | Satisfied (synthetic) | Nominal cost +0.010 units/episode, routine saving 0.3915 (SE 0.0244), break-even C*=0.4015p-0.0100 (normalized units); exp55 shows no nominal false-alarm cost; B45 audit-cost dependence on historical inputs. | `results/V2_standalone/paired_cost.csv, stress_summary.csv` |
| Q9 | Satisfied (synthetic) | Rare high-impact: mean saving 1.28 but p95 10 and worst 20 unchanged; halved budget worst 8 vs 7; held-out severity and heavy tails tested; historical misspecification: persistence-proxy screen leaves 24.2% violating windows. | `results/V2_standalone/stress_summary.csv` |
| S1 | Satisfied | 5 owners + controller + monitor; 24 hourly periods; SOC/belief/budget state; partial (censored) information; learning; strategic and nonstrategic disruptions; multiple defenses; 60/20 historical days, 100 synthetic weeks, 1,000 … | `report_candidate/report.pdf (c, A.1)` |
| S2 | Satisfied | Single (one day / --limit) and batch runs, policy/solver/parameter selection via CLI, metrics/traces documented, figures regenerate from results/. | `COURSE_README.md` |
| S3 | Satisfied | Agents, state, actions, timing, information, uncertainty, transitions, payoffs and termination given for both games, checked against code (allocation, sanction, likelihood sd, thresholds). Reduced-form link between games stated … | `report_candidate/report.tex section c` |
| S4 | Satisfied | Simple benchmark (price-threshold rule), strategic (eps-Nash), adaptive (belief learner) all run on historical inputs and compared. | `tables/table1_dispatch.csv, table2_learning.csv` |
| S5 | Satisfied (synthetic) | Nonstrategic disruption (wind fault), strategic attacker (reserve violation, misreporting), adaptive/unseen attacker (synthetic held-out myopic class; adaptive learners), multiple defenses (alarm-only/uniform, sensing designs). … | `results/A_violations/` |
| S6 | Satisfied (synthetic) | Structural information-structure intervention (SOC/component telemetry); measured nominal vs contested; efficiency trade-off priced; assumptions stated (fixed profile, synthetic weeks). | `tables/table4_design.csv` |
| S7 | Satisfied (synthetic) | 24 fixed-input configurations x 1,000 paired episodes (nominal, contested, stochastic, rare, misspecified reference, held-out severity) with mean/SD/p95/worst; plus historical grids (B39 32, B41 16, B45 24 configurations). | `tables/table5_stress.csv` |
| D3A | Satisfied | Contested system, strategic dependence, three question-linked RQs with metrics; Workshop 1 design reconciled. Written feedback tracked under D3FMT. | `report_candidate/report.pdf section a` |
| D3B | Satisfied | Documented practice vs assumptions table; contribution; 8 external references verified (Kiekintveld page range not found, cited without pages; NP6-785-ER title unconfirmed, cited by ID as in repo A README). Workshop 1 … | `report_candidate/report.pdf section b and references` |
| D3C | Satisfied | Definitions match code: product feasible sets, equal-split fee, proportional realization, information cells (FULL=individual=aggregate results), Game 2 allocation/sanction/test; reduced-form scope explicit. | `report_candidate/report.pdf section c` |
| D3D | Satisfied | Exact potential argument, damped BR monotonicity, eps=$1, convergence stats, solver cross-check, open-loop receding-horizon caveat; backward induction for Game 2; interpreted results with units and CIs. | `report d` |
| D3E | Satisfied | Verified learning loop (observation -> Bayes update -> best response), matched comparisons, recognition, convergence characterization; not RL; daily resets kept. | `report e` |
| D3F | Satisfied | Strategic violation, physical disruption, strategic misreporting under budget; system-level implications (externality, identifiability, budget, misspecification). | `report f` |
| D3G | Satisfied (synthetic) | Original vs revised observation design under nominal and contested conditions; quantified benefit and cost trade-off; tails and budget limits stated. | `report g` |
| D3H | Satisfied | Prototype components, data flow, pins, reproduction; documented A scripts regenerate committed outputs byte-for-byte. | `report h` |
| D3FMT | Blocked | Self-contained, 7 main-body pages + 1 reference page (+1 optional appendix page). BLOCKED on team input: written Workshop 1 feedback not located (visible placeholder in a); team names taken from the Workshop 1 report and need … | `report_candidate/report.pdf` |
| D3CODE | Satisfied | Runnable, commented, with run and interpretation instructions; smoke run verified. Submission packaging (which files to upload) is a team decision. | `COURSE_README.md` |
| D3SLIDES | Partial | Evidence, figures and a demonstration trace are ready; the slide deck itself was not produced in this task. | `figures/*.pdf` |
| DEADLINE | Not applicable/guidance | Administrative: report, code and slides due Dec 9, 2026; presentation Dec 10. | `n/a` |

## Pre-existing state and process notes

* **Pre-existing changes (recorded, untouched):** the parent repo is on branch `final-report-presentation` with untracked `AGENTS.md`, `WargameOverfitVersion.zip`, `WargameOverfitVersion/`, `class_references/`, `extra_references.md` and `final-documents/`. Repo A's working copy is on `integration-20261208` (HEAD `e98a794`; the pin `2c542f3` = origin/main is an ancestor). Repo B's working copy is on `nacevedo/work` (HEAD `91471ed`; pins `eb7beea` = origin/main and `3460693` = origin/paper/operational-storage).
* **Isolation:** all runs used scratch clones at the pinned commits and separate virtual environments. No working copy, branch or original data file was modified, and nothing was committed or pushed. `course_final/` lives inside the untracked `WargameOverfitVersion/` folder, so it is not under version control yet.
* **Solvers:** A's pinned CVXPY + HiGHS (not SciPy's LP) for all reported numbers; Gurobi as an independent cross-check.
* **Subagents** ran the repository B experiment batches. Their outputs were checked here against the committed outputs, input hashes and duplicate runs before use.
* **Citations** were verified on the web (2026-12-08). The Kiekintveld et al. page range was not found, so the paper is cited without pages. The title of ERCOT product NP6-785-ER was not confirmed, so it is cited by ID, as in repo A's data README. The Workshop 1 from-memory references were not used.
* **Not done, by design:** no RL, no removal of daily resets, no new market or network model, no favorable-result search. Security results stay at the aggregate classroom-model level.
