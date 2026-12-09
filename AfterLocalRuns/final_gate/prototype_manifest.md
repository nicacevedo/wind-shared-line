# Prototype manifest

## Submission archive

| | |
|---|---|
| File | `final_gate/prototype/Wargame_Prototype.zip` |
| Size | 8,593,684 bytes (8.6 MB; about 21 MB unpacked) |
| SHA-256 | `e86152455b6f991f83c081386aacccb0e4594694a6e1af24f192376f2ce50255` |
| Files | 998: 997 files, each listed with its SHA-256 in `Wargame_Prototype/SHA256SUMS`, plus `SHA256SUMS` itself |
| Clean-run command | `unzip Wargame_Prototype.zip && cd Wargame_Prototype && bash run_smoke.sh` |
| Verified | 997/997 file hashes OK; smoke test 9/9 PASS, exit 0, 110 s including building both environments from the pinned lists with Python 3.13.18 (macOS 26.6, arm64, 8 Dec 2026). Log: `logs/smoke_fresh_env.log`. |

**Why an archive:** repositories A and B are public, but the course package (C) is in a private repository; the earlier report linked to it, and that link returns 404 to anyone outside the team. Deliverable 3 asks for runnable prototype code, so the team should upload this ZIP as the code submission. No repository visibility was changed.

## Contents and provenance

| Path in archive | Source | How it was made |
|---|---|---|
| `repos/A_2c542f3/` | A `alcohol-freeWhisky/colocated-wind-storage-wargame` @ `2c542f3d733c2d76a79e57013b801dced9c2a47c` (public) | `git archive`, excluding A's legacy `archive/` folder (92 MB of superseded results; no documented command, test or adapter reads it). Includes `data/processed/*.parquet` (ERCOT-derived inputs, as published in the public repository). |
| `repos/A_e98a794/archive/docs/workshop1/report.md` | A @ `e98a794ae22c13500390699804d2a2fae5731042` | `git show` of the archived Workshop 1 results summary (cited in the report) |
| `repos/B_eb7beea/` | B `subhamsaha1997/wargame` @ `eb7beeaf015ac673aab0f662ceb4ab32eb7376f4` (public) | `git archive` (Game 2 historical pin; not moved to a newer commit) |
| `repos/B_3460693/` | B @ `3460693dc81741f0129da4a4f4d7b0320a566549` (branch `paper/operational-storage`) | `git archive` (experiment 55) |
| `repos/B_59fbe09/` | B @ `59fbe095119364b793e1398a83d5b1603a4d66af` | `git archive` (fleet 71–78, controlled 64–66) |
| `inputs/B_historical_prepared/` | B adapter `historical/prepare.py --mode cached` at `eb7beea`, run on a git checkout of A @ `2c542f3` | Output copied as is. `manifest.json` records `verified: true`, and its three files equal A's committed outputs by SHA-256; the smoke test re-checks this. |
| `course_package/` | Parent repo `nicacevedo/wind-shared-line` (private), `WargameOverfitVersion/course_final` @ `a79cdc0` (unchanged at branch head `4cf4701`) | `git archive`, verbatim. Its logs contain the original local paths (user name only), kept so that C's recorded hashes still match. |
| `report/` | This gate | Final `report.pdf` and `report.tex`; `fleet_paired.pdf` and `fleet74_paired.csv` from `make_figure.py` |
| `verification/` | This gate | `claims_verified.csv`; verification, comparison, smoke-check and manifest scripts; `scripts/gate_runners/` (the shell scripts that produced the logs); evidence tables; environment lists; logs with local paths replaced by `<scratch>`/`<workspace>`; the submitted Workshop 1 report PDF and its extracted text |
| `examples/fleet_episode.py` | This gate | Command-line wrapper around B's `fleet.episode` for one Game 3 episode; no model logic. 100 replications reproduce the B74 stationary/D2 arm exactly. |
| `slides_assets/` | This gate | B72 learning figure regenerated from the B72 summary at `59fbe09` |
| `README.md`, `DEMO.md`, `run_smoke.sh`, `SHA256SUMS` | This gate | Course README (also `final_gate/COURSE_README.md`), 12-minute demo guide, smoke test, file hashes |

Not included: `.git` folders (commit identity is recorded above and checked through the adapter manifest), A's legacy `archive/`, virtual environments, and the gate's scratch rerun outputs (their comparisons are in `verification/evidence/`).

## Dependencies

* Python 3.13. Two environments are pinned by `pip freeze` lists in `course_package/env/`:
  * `requirements_A_py313.txt`: Game 1, the course scripts, B experiments 55, verification. This matches the gate's environment exactly.
  * `requirements_figures_py313.txt`: figures, course tests, demo trace.
* B's experiments need only numpy and scipy (Game 2) or the standard library (Game 3); the environments above include them. Saved B outputs record numpy 2.5.5; numpy 2.5.4 from the A list changes only the version header line.
* Solver: HiGHS through CVXPY (default). `gurobipy` is installed for the optional Gurobi cross-check and uses Gurobi's free restricted licence.
* Optional: Tectonic or another LaTeX engine to rebuild the PDF; Node 18+ only for the course package's legacy multi-generator comparison (not used by the report).

## Data and redistribution

* Game 1 and Game 2 use ERCOT public market data, processed into `repos/A_2c542f3/data/processed/` exactly as published in public repository A. Nothing private or personal is included.
* Game 3 is synthetic.
* The submitted Workshop 1 report (`verification/evidence/workshop1/`) is the team's own coursework. It is included so that the page-1 statements about Workshop 1 can be checked. Remove it if the team prefers not to resubmit it.

## Checks run on the archive

| Check | Result |
|---|---|
| Smoke test, fresh unzip, environments built from the pinned lists | 997/997 file hashes OK; smoke test 9/9 PASS, exit 0, 110 s including building both environments from the pinned lists with Python 3.13.18 (macOS 26.6, arm64, 8 Dec 2026). Log: `logs/smoke_fresh_env.log`. |
| Smoke test, fresh unzip, gate environments | 9/9 PASS in about 40 s |
| README section 3 batch commands from an unpacked copy | 60-day HiGHS (87 s) and Gurobi (91 s) runs, statistics, learning reanalysis and 2-day smoke: 24/24 comparisons equal to saved. A's five scripts (with `PYTHONPATH=code`): all exit 0 in 209 s, and `diff -r` against the archive copy is empty. Controlled 64–66: all 434 numbers identical. Fleet 71–78: 8/8 PASS. Figure: identical data. Experiment 55: identical data. |
| Bundle left unmodified by the smoke test | yes, apart from `__pycache__` folders |

## Known issues (none affects a reported number)

* B's unittest suite: 3 plotting-backend errors (missing dataset for the `make` figure step in a clean checkout).
* `course_package/COURSE_README.md` (verbatim C): its A-scripts command lacks `PYTHONPATH=code`, and its belief-path sentence about the demo day is inaccurate at hour 6. The archive README and `DEMO.md` are correct.
* `course_package/report_candidate/` is an earlier draft that C's tests read. The submitted report is `report/report.pdf`.
