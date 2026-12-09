# Gate P: runnable prototype archive

Date: 2026-12-09. Host: macOS 26.6 arm64. Interpreter: `/Users/nacevedo/miniconda3/envs/data-center-jupyter/bin/python3.13` (3.13.18).
Scratch copy: `/private/tmp/claude-501/s/644672273264/scratch/gateP/Wargame_Prototype`. The original ZIP and all git repositories were left unmodified.
Every command, with its cwd, exit code and duration, is in `commands.log`. Full output for each one is in `logs/NN_*.log`. Helper scripts are in `scripts/`.

## Verdict

**Gate P: PASS, with gaps.** The archive unpacks cleanly and matches its hashes. Following the documented instructions builds both environments, and the smoke test passes 9/9. The Game 3 runner works across every documented control. It reproduces all 167 committed arms of B71–B78, not only B74 stationary/D2, and gives byte-identical output for the same seed. The gaps concern logging depth, input validation, documentation accuracy and comment density. None of them changes a reported number.

## Results

| # | Check | Command (cwd = archive root unless stated) | Result | Evidence |
|---|---|---|---|---|
| 1a | Archive hash | `shasum -a 256 Wargame_Prototype.zip` | PASS: `e8615245…0255`, 8,593,684 bytes, matches the manifest | logs/01 |
| 1b | File hashes | `shasum -a 256 -c SHA256SUMS` | PASS: 997 OK, 0 FAILED; files on disk equal the listed files | logs/03 |
| 1c | Bundle untouched after all runs | same command, rerun at the end | PASS: 997 OK, 0 FAILED. New files only in `smoke_out/`, `out/`, `demo/` and `__pycache__` | logs/34 |
| 2 | Environments from the pinned lists | `PYTHON=…/python3.13 PIP_LOG=… bash run_smoke.sh` (builds venvA and venvF) | PASS: both built. Network: 36 PyPI index requests (all HTTP 304); 0 wheel downloads, all wheels from the local pip cache | logs/04_run_smoke_fresh.log, logs/04_pip_network_summary.txt |
| 3 | Smoke test | same command | PASS: 9 passed, 0 failed, 0 skipped. Exit 0 in 63 s, including the environment builds | logs/04, logs/smoke_out_step_logs/ |
| 4a | Game 3: one episode, 5 reps, 100 reps | `$PY -I examples/fleet_episode.py --policy belief --defense D2 --scenario stationary --reps 1/5/100` | PASS. The 1-rep run writes 1 episode row and 50 trace rows | logs/11–14 |
| 4b | 100 reps reproduce B74 stationary/D2 exactly | wrapper output compared with `74-fleet-resilience-summary.json` | PASS: unrecovered gain 26277.553848540803, violation rate 0.4172 and all 16 compared fields are exactly equal. D0 is also exact ($32,082; 49.0%). The 50-window path matches a freshly run B74 `.dat` exactly | logs/17, logs/23 |
| 4c | Every control (8 policies, 9 defenses, 7 conditions, horizon 20/50/100, budget 0–150, fine 600/1200/2400) | `sweep_fleet.py`: CLI run of every arm of B71–B78 (100 reps; 50 for B78) | PASS: 167/167 arms reproduce 16/16 summary fields bit-exactly | logs/18, fleet_wrapper_vs_B71-78_all_arms.csv |
| 4d | Same seed twice | 2× `--policy q --defense D3 --scenario shift --horizon 40 --budget 60 --fine 900 --reps 7 --seed 12345`, plus 2× the default 100-rep run | PASS: `cmp` finds both CSVs byte-identical. `--rep 3` equals row 3 of a 5-rep batch; a different seed gives different output | logs/19, logs/20 |
| 4e | Invalid arguments | 20 cases | PARTIAL: an unknown policy, defense or scenario, a non-numeric value or an unknown flag gives exit 2 and a clear argparse message. `--reps 0`/`-3`, `--horizon 0`/`-5`, `--budget -1`/`151`/`200` give exit 1 with a raw traceback (IndexError, ZeroDivisionError, bare AssertionError). `--fine -100`, `--seed -1` and `--seed 5e9` are accepted silently | logs/21, logs/22 |
| 5a | Game 3 per-owner actions per window | inspected the code and outputs | **ABSENT**: see gap G1 | fleet.py:100–173 |
| 5b | Game 1 owner-hour actions | inspected the CSV files | PRESENT for the learning and violation experiments; ABSENT for the 60-day rule benchmark (Table 1). See below | — |
| 6 | Invariants in fleet.py | read the code; ran all of the above | Asserts exist (listed below). None fired in any valid run: 167 arms, the demos and a custom arm. They fire only on invalid input | fleet.py; logs/22 |
| 7a | B unittest | `cd B_copy && venvA/bin/python -m unittest discover -s tests -v` | FAIL (as expected): 36 tests, 3 errors, 0 failures, 0 skipped. The 3 errors are all subtests of `test_makefile.MakefileTests.test_plotting_backends` (FISH, PLOTTER, paper) | logs/24 |
| 7b | Root cause of 7a | `TMPDIR=<real path> … -m unittest -v tests.test_makefile` | That test passes (1/1 OK). The errors come from macOS mapping `/var` to `/private/var`, which breaks the mock's `$(pwd)` comparison. They are **not** caused by a missing dataset, as the manifest says | logs/25 |
| 7c | A pytest | smoke step 1: `PYTHONPATH=code $PY_A -m pytest -q` | PASS: 23 passed, 0 failed, 7 warnings (CVXPY falls back to the SciPy backend) | smoke_out_step_logs/1_A_tests.log |
| 8a | README section 2 Game 1 and Game 2 commands | `A_matched_benchmark.py --limit 1 --workers 1`; `41-historical-sequential-budget.py …` | PASS: Game 1 writes 20 owner-day rows. B41 matches the saved file apart from the `# script=` version line | logs/26, logs/27b |
| 8b | DEMO.md sequence in order | steps 1, 2 and 3 as written | PASS: D0 $32,082 / 49.0%, D2 $26,278 / 41.7%; 116 claims pass. Step 3 run on its own fails with FileNotFoundError because `demo/` does not exist yet | logs/29, logs/28 |
| 8c | COURSE_README defects corrected? | ran the A script without and with `PYTHONPATH=code`; compared with the demo trace | Confirmed. Without `PYTHONPATH`, 4 of 5 A scripts fail with ModuleNotFoundError. The demo trace moves the belief at hour 6 (0.500 to 0.958). Top-level README line 100 and DEMO.md correct both; COURSE_README still contains the errors | logs/30–32, smoke 3_demo_trace.log |
| 8d | Comment density | `comment_density.py` | See below | logs/33 |
| 9 | Paths and secrets | grep | No tokens, keys, licence files or credentials. Local paths remain (gap G8) | logs/09a, logs/09b |
| — | A's 60-day reruns, the B71–78 `run-all`, the stress and inspection test, experiment 55 | — | NOT RUN: time budget. Fleet 71–78 is covered by 4c | — |

## Agent-action logging

* **Game 3: missing.** `fleet.episode` computes each owner's choice (`chosen[i]` indexes `A`), the audit set `selected`, gains `gs[i]`, `sanction`, `alarms[i]` and exports `xs[i]` inside the window loop. It returns only the fleet totals per window: `trace.append([unrec, viol, over, under, mixed, ab, len(selected)])`. Nothing in `trace.csv`, `episodes.csv`, the `.dat` files or the summary JSONs identifies an owner.
* **Game 1: present.**
  * `repos/A_2c542f3/results/matched_beliefs/hourly.csv`: 16,800 rows with columns `day, hour, farm, method, regime, prior, posterior, charge_request, discharge_request, curtail_request, request, accepted, soc, energy_margin, net`.
  * `results/strategic_violations/hourly.csv`: 7,200 rows with `request, export, charge, discharge, soc, deficit, outage`.
  * `results/monitor_records/outage_hourly_records.csv`: 600 rows.
  * The 60-day central/ε-Nash/rule benchmark saves only `owner_day.csv` and `policy_day_diagnostics.csv`.

## Invariants (fleet.py)

| Line | Assert |
|---|---|
| 90 | gain bound ≤ loose bound |
| 134 | `budget>=0 and slots<=3 and len(selected)<=slots`: audits per window are capped at 3 and the budget never goes negative |
| 135 | audit propensities sum to the expected count |
| 158 | likelihood normaliser > 0 |
| 161 | rival aggregate lies on the grid |
| 164 | `prop[i]>0` for an audited owner |
| 170 | `unused>=-1e-8 and 0<=x<=q[i][t]`: each export is within its capability, and total export ≤ min(K, honest total) |
| 174 | the budget is spent exactly (non-optional defenses) |
| 189–190 | `campaign` gain monotonicity |

Line 134 fires for `--budget -1`. Line 174 fires for a budget above 3×horizon or a negative horizon. These are plain asserts, so `python -O` would disable them; no documented command uses `-O`.

## Comment density

| File | Lines | Module docstring | Function docstrings | Inline comments |
|---|---|---|---|---|
| `fleet.py` | 207 | 1 line | 0 of 10 | 2 |
| `fleet_episode.py` | — | 17 lines; covers controls and outputs | — | 0; 4 of 10 options have help text |
| A `game.py` | — | 1 line | 6 of 7 | — |
| A `agent_lp.py` | — | 1 line | 3 of 6 | — |
| A `realize.py` | — | 1 line | 4 of 4 | — |
| A `opponent.py` (learning) | — | 1 line | 1 of 6 | 1 |
| A `code/scripts/*` | — | 1 line each | 0 | — |

`fleet.py` uses one-letter names throughout. `docs/fleet.md` (21 lines) explains defenses D0–D3. A's solver modules are adequately documented; the Game 3 kernel is weak against "comments in the code where needed".

## Gaps and suggested fixes

* **G1. No per-owner Game 3 action log.** The lead agent is building an instrumented logger. It should log, per (rep, window, owner): `q1, q2`, `action = A[chosen[i]]`, `alarm`, `risk`, `audited = i in selected`, `prop[i]`, `gain = gs[i]`, `sanction`, `export = xs[i]`, and `budget` after the window.
* **G2. `fleet_episode.py` validation.** Insert after line 44:
  ```python
  if a.reps < 1: ap.error("--reps must be >= 1")
  if a.horizon < 1: ap.error("--horizon must be >= 1")
  if not 0 <= a.budget <= 3*a.horizon: ap.error("--budget must be in [0, 3*horizon]")
  if a.fine < 0: ap.error("--fine must be >= 0")
  if not 0 <= a.seed < 2**32: ap.error("--seed must be uint32")
  ```
  B's own runner already enforces the seed rule. The `--budget` help text says "hard cap", but the model spends the budget exactly. Say so, and add help text for `--fine` ($ per verified violation) and `--seed`.
* **G3. Manifest explanation of B's test errors.** The manifest and known-issues text say "missing dataset". The actual cause is the macOS `/var` symlink in the test harness. Correct the text and give the workaround (`TMPDIR=$PWD/tmp`).
* **G4. COURSE_README errors.** Line 48 lacks `PYTHONPATH=code`; line 83 is wrong about hour 6. The top-level README already flags both. Optionally add an erratum note at the top of COURSE_README; it is hash-pinned, so do not edit it.
* **G5. Stale and order-dependent instructions.**
  * `run_smoke.sh` line 57 says "expect 112 claim rows"; the actual count is 116. Change it to 116.
  * DEMO step 3: prefix the command with `mkdir -p demo &&`, or create the parent directory in `verify_claims.py`.
  * DEMO Part 2 wording: hours 21–22 only decay the belief (0.758 to 0.738); hour 23 alone moves it to 0.794. The fleet also discharges at hours 5–8 (SOC 113.6 to 6.2), not only in the evening.
* **G6. README section 4.** It does not define the `episodes.csv` columns `raw`, `net`, `distortion` or `surplus`. Section 3 maps commands to report section letters, not to Tables 1–7 and Figure 1. Add a Table/Figure column; `claims_verified.csv` already carries the mapping.
* **G7. Git calls from the archive.** `A_matched_benchmark.py` prints `fatal: not a git repository` and records `upstream_commit: ""` in `metadata.json`. Cosmetic: fall back to the pinned hash.
* **G8. Local paths in shipped files.**
  * `/Users/nacevedo/…`: 107 occurrences in 10 files (`course_package/logs/B_*.log`, `course_package/results/{B_exp55,B_historical,B_multi_generator}/runs.json`). The manifest says these are intentional, to keep C's hashes.
  * `/private/tmp/claude-501/…` scratch paths: 11 `course_package` files.
  * `/var/folders/c3/…` temporary paths: `verification/logs/runs/B59_unittest.log` (33) and `Beb_unittest.log` (3). The manifest says verification logs were sanitised; these were missed.
  * `course_package/STATUS.md:83` names the branch `nacevedo/work`.
  * No secrets were found.
