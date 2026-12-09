# Final report — review, source provenance and reproduction

This is the separate technical review record, **not part of the submitted eight-page report**. `report.pdf` has eight content pages and one references page. The authors' names are taken from the supplied report and the archived Workshop 1 report. No repository was modified.

## How to build

The LaTeX source is complete with the four figure assets in this directory. From this directory:

```sh
pdflatex -interaction=nonstopmode -halt-on-error report.tex
pdflatex -interaction=nonstopmode -halt-on-error report.tex
```

`make_figures.py` regenerates the dispatch, sensing and fleet summary plots using the numerical summaries identified below (requires matplotlib and numpy). `learning_trajectories.png` is a high-resolution crop of the original course-package plot on page 4 of the supplied report PDF; it preserves the original plotted data, which could not be independently retrieved. The source script for that plot is in the team's course package, not reproduced here. The ZIP is a report-source package, not a substitute for the runnable original prototype.

## Evidence and checks

| Report section | Principal evidence | Verification in this revision |
|---|---|---|
| a–b | Original Scope, Deliverable 3, syllabus, lectures; archived Workshop 1 report; ERCOT and wind–battery literature | Reopened the uploaded course documents and lecture archive. Retrieved archived Workshop 1 report from A integration branch `e98a794ae22c13500390699804d2a2fae5731042`, `archive/docs/workshop1/report.md`. Incorporated the instructor's direction provided by the team in this conversation. Separate written feedback remains unavailable. |
| c–d | A pinned `2c542f3d733c2d76a79e57013b801dced9c2a47c`, `docs/study_results.md`, `data/processed/README.md`, `results/coordination_information/summary.csv`; attached candidate table 1 and appendix | Checked all three original optimization means and overflow values directly against CSV. The new rule benchmark, held-out split, bootstrap intervals and residual/solver verification are reported by the local agent in the supplied report; its raw run files were not accessible here. Exact-potential argument checked analytically; no feedback-equilibrium or convergence theorem claimed. |
| e | A `results/matched_beliefs/paired_summary.csv`; A `docs/study_results.md`; candidate table 2/figure 2; B `multi_generator/README.md` | Original focal/fleet payoff comparisons match source CSV; recognition counts match documentation. Additional hourly analysis, observation counts, forecast MAE and trajectory plot are from supplied candidate. B64–65 independent synthetic learning diagnostics checked against documented aggregate results. |
| f | A `results/strategic_violations/paired_summary.csv`, `results/monitor_records/reserve_interval_summary.csv`; B historical commit `eb7beeaf015ac673aab0f662ceb4ab32eb7376f4`, `historical/market_game.py`, `historical/sequential_game.py`, experiments 41/45; candidate table 3 | Reserve effects and intervals match source CSV, 141/480 relaxed hours flagged and 0/480 compliant. Corrected the reporting-game true availability to HSL rather than dispatch request, and monitor objective to gross (not unrecovered) reporting gain plus audit cost. Historical B41/45 numerical results are from the local candidate, with code semantics independently checked. The fault comparison is not asserted to prove whole-day equivalence. |
| g, p6 | B operational-storage commit `3460693dc81741f0129da4a4f4d7b0320a566549`, `docs/operational-storage.md`; candidate table 4 | Exact averaged Gaussian powers .05000, .10681, .19738, .21586 and honest MC rates .05028, .05000, .04948, .04973 checked directly. Conditional visible-shift breakdown from supplied candidate; no new optimization or empirical detection guarantee claimed. |
| g, p7 | B current commit `bc00671cdd10c6d1e6834b829b256509bb50df45`, `docs/fleet.md`, `manuscript/final_report.tex`, `multi_generator/results/74-fleet-resilience-summary.json`, `77-fleet-adaptation-summary.json`, `78-fleet-tradeoff-summary.json` | Retrieved actual checked-in summaries via GitHub. Experiment 74: 24 arms, 100 paired seeds per arm; mean, empirical p95 and paired normal intervals verified against JSON. Experiment 78: 50 paired seeds; cost formula recomputed from nominal and stationary audit counts and exposure. At p=.1, threshold 23.8116 modeled dollars/audit. The fleet is synthetic, excludes storage, and uses an alternative learning class, not a pretrained holdout. No reruns of original code claimed. |
| g, p7 supporting | Candidate appendix A.3; prior standalone single/dual defensive diagnostic study | Nominal +.010 audit cost, routine .3915 cost saving and conditional threshold .4015p-.010, normalized units only; not combined with dollar-valued fleet results. |
| h | Attached candidate appendix A.2, original repo readmes and fleet documentation | Local agent reports 23/23 A tests and 18 regenerated files; this revision does not claim independent execution of original repos. Report source compiled twice, page count and visual layout checked. |

## Main source links

- A pinned operational study: https://github.com/alcohol-freeWhisky/colocated-wind-storage-wargame/tree/2c542f3d733c2d76a79e57013b801dced9c2a47c
- A archived Workshop 1: https://github.com/alcohol-freeWhisky/colocated-wind-storage-wargame/blob/e98a794ae22c13500390699804d2a2fae5731042/archive/docs/workshop1/report.md
- B historical model: https://github.com/subhamsaha1997/wargame/tree/eb7beeaf015ac673aab0f662ceb4ab32eb7376f4
- B sensing: https://github.com/subhamsaha1997/wargame/blob/3460693dc81741f0129da4a4f4d7b0320a566549/docs/operational-storage.md
- B current fleet: https://github.com/subhamsaha1997/wargame/tree/bc00671cdd10c6d1e6834b829b256509bb50df45
- B74: https://github.com/subhamsaha1997/wargame/blob/bc00671cdd10c6d1e6834b829b256509bb50df45/multi_generator/results/74-fleet-resilience-summary.json
- B77: https://github.com/subhamsaha1997/wargame/blob/bc00671cdd10c6d1e6834b829b256509bb50df45/multi_generator/results/77-fleet-adaptation-summary.json
- B78: https://github.com/subhamsaha1997/wargame/blob/bc00671cdd10c6d1e6834b829b256509bb50df45/multi_generator/results/78-fleet-tradeoff-summary.json
- Course final branch (provided by team): https://github.com/nicacevedo/wind-shared-line/tree/final-report-presentation

## Submission verification and limitations

The GitHub connector returned 404 for the final-report repository (including its repo metadata and branch tree); direct web access also failed. Both original public repositories were accessible through the GitHub connector. Their branch listings were reviewed; the original operational model, archived Workshop 1, historical monitor, sensing and newer fleet sources were selectively examined. This is not an exhaustive review or execution of every branch and experiment. The final report uses the supplied local-agent report as evidence of the course-package results and clearly separates these from the newer B checked-in synthetic fleet summaries. No new attack mechanism, numerical run or operational model has been introduced. The newer fleet study provides stronger, more cohesive adaptive strategic stress evidence than the standalone fixed-label diagnostic; the latter is retained solely as a compact sensing cost illustration.

Before submission: confirm the course-final link is visible to graders; include the pinned prototypes and course-package scripts/results/README, not just this report ZIP. Confirm that the local candidate's matched benchmark and verification outputs are in the course-final package. If there is separate Workshop 1 written feedback, add the actual points and response (the report currently incorporates the professor's guidance communicated by the team, not invented feedback). Confirm the newest fleet commit and its results are included in the submitted prototype and presentation. As the course AI policy states, the team must understand, validate and explain every included component. No grade guarantee is possible.
