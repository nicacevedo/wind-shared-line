# Workshop 2 report and reproducibility supplement

**Review-ready, not submission-certified.** The report is eight content pages followed by one references page. The team-name field must be completed and Workshop 1 feedback incorporated. Do not attach this supplement to the eight-page report unless the instructors confirm it is permitted. It is intended for code submission and team verification.

## Reproduce the new independent checks

From this directory, Python 3 with NumPy, SciPy, and Matplotlib:

```sh
python -m pip install -r requirements.txt
python nominal_benchmark.py --runs 60 --seed 6974 --out .
python defensive_stress.py --runs 1000 --seed 6974 --out .
python inspection_check.py
python make_figure.py
pdflatex -interaction=nonstopmode -halt-on-error report.tex
pdflatex -interaction=nonstopmode -halt-on-error report.tex
```

The new studies do not require a network or upstream datasets. They are not a re-execution of either existing repository. `nominal_benchmark.py` uses the same planned-payoff form but a normalized synthetic, open-loop model; no realized dispatch is simulated. `defensive_stress.py` is a fixed-input, abstract reliability/verification comparison. `inspection_check.py` is an independent aggregate textbook inspection-game check based on the documented dimensionless experiment 25, not a strategy for any physical asset. Its output is aggregate only. The code tests budget constraints, count conservation and/or unilateral improvements as applicable.

- `nominal_summary.csv`, `nominal_episodes.csv`, `nominal_trace.csv`, `nominal_metadata.json`: 60 paired synthetic days; planning payoff and overflow, not actual settlements. Trace shows one day for each policy.
- `stress_summary.csv`, `stress_episodes.csv`, `stress_trace.csv`, `stress_metadata.json`, `paired_cost.csv`: 24 configurations, 1,000 independent episodes in each configuration, paired across policies; 24,000 policy-episode records. Loss is unverified-case count weighted by stipulated severity; no physical recovery or actual damages inferred. Trace shows one episode per configuration.
- `inspection_summary.csv`: exact expected aggregate outcomes for the abstract finite-horizon check. No Monte Carlo samples used.
- `stress_figure.pdf`: generated figure used in report; reproduce with `make_figure.py`.

## Source provenance and remaining original-repository verification

A: https://github.com/alcohol-freeWhisky/colocated-wind-storage-wargame

- `docs/study_results.md`: model, results, assumptions and uncertainty intervals.
- `data/processed/README.md`: provenance and exclusions.
- `code/scripts/coordination_information.py`, `opponent_learning.py`, `strategic_violations.py`, `violation_summary.py`, `monitor_records.py`: documented existing runs. See repository README for environment and execution instructions.
- `results/coordination_information/daily.csv`, `results/matched_beliefs/daily.csv`: file headers and existence accessible, complete rows not retrievable in this environment.

B: https://github.com/subhamsaha1997/wargame

- `docs/historical.md`: pinned upstream commit `2c542f3d733c2d76a79e57013b801dced9c2a47c`; cached vs fresh historical preparation.
- `docs/generator-monitor.md`, `docs/claims.md`, `experiments/25-sequential-budget.py`, `experiments/45-historical-monitor-design.py`, `core/policy.py`: implementation and documented limits reviewed.
- `paper/operational-storage` branch: experiment 55, reported executed results in `docs/operational-storage.md`. Not on main at the time inspected.

Accessed Dec. 8, 2026. The original Git clones were blocked by DNS/network restrictions. Branch listings and multiple raw result endpoints were inaccessible. No original-repository test pass, branch enumeration, or independent reproduction is claimed. Existing results are attributed to documentation. To certify the report, use actual local checkouts (including branches and cached results) and the documented runners; record exact commits, environment and result hashes. Confirm experiment 55 is included in the submitted prototype.

## Report evidence map

| Requirement | Report location | Status |
|---|---|---|
| D3 a: setting / questions | p1 | addressed |
| D3 b: literature / current practice | p1, refs p9 | addressed with verified external references; reconcile prior bibliography |
| D3 c: game formulation | pp2–3 | addressed; reduced-form integration explicit |
| D3 d: solution / outcomes | pp3–4 | addressed; exact potential check independently run |
| D3 e: learning | pp4–5 | documented results and equations; original code not rerun; no convergence claim |
| D3 f: contested conditions | p5 | documented operational results and executed abstract inspection check |
| D3 g: redesign, nominal and contested, tradeoffs | pp6–7 | documented sensing experiment plus executed fixed-input defensive study |
| D3 h: prototype | p8 | description and three independently runnable diagnostic checks |
| D3 title and team names | p1 | names required from team |
| D3 build on Workshop 1 feedback | p8 | feedback unavailable; add actual revisions |
| Scope strategic, heuristic, learning classes | pp3–5 | addressed; normalized open-loop benchmark is not historical dispatch |
| Scope attacker choice and limited defender resources | pp2–3,5 | documented existing models; abstract numerical check, historical policy results not independently verified |
| Scope nonstrategic disruption | p5,7 | documented matched fault; separate fixed synthetic disturbance |
| Scope adaptive or unseen attacker | pp5,8 | strategic response to commitment modeled; held-out strategic response remains open |
| Scope resilience/stress | pp6–7 | 24 fixed-input configurations, variability, empirical 95th percentile, worst values saved; not strategic generalization |
| Scope action traces, batches, parameters | p8, bundle | new checks run and save traces; original pipeline needs verification |

## Corrections and decisions relative to the earlier audit

- Scope asks questions *such as* the nine listed; its numerical dimensions are approximate targets, not mandatory thresholds. The eight-page report excludes references only. Keep supplemental material out of the submission PDF unless confirmed.
- The direct planning benchmark compares a true fixed rule with a potential-maximizing Nash solution under identical normalized inputs. It does not turn the historical zero-rival forecast into nonstrategic dispatch, nor establish a closed-loop Nash equilibrium.
- Existing learning results demonstrate recognition and decision changes, not long-run convergence. Daily resets and possible opponent misspecification are explicit.
- Monitoring experiment 55 is a fixed-profile sensing comparison, not a strategic response to each alternative sensor. The new robustness study also uses exogenous scenarios. A held-out severity distribution is not an unseen attacker.
- The tradeoff uses a stipulated normalized loss proxy plus verification costs; nominal cost difference is included. It is not measured social welfare, a grid reliability metric, an empirical cost or an actual operational recommendation.
- All newly selected parameters, page allocation and three research questions are proposed team choices. Review consistency with the Workshop 1 report and actual instructor feedback.

## Before submitting

1. Fill in all team names and incorporate actual Workshop 1 feedback (briefly state what changed).
2. Upload or supply complete repositories with branches, data and result outputs; verify and pin the exact versions and match final report metrics. Obtain historical committed-policy output and check whether a genuinely held-out strategic-response comparison already exists. Do not label the fixed severity test as that requirement.
3. Review the synthetic studies as a team; retain them only if you understand, validate and can explain them under the course AI policy. The report is an initial version, not a guarantee of full marks.
4. Submit final report, runnable prototype (both repositories plus approved supplements), and slides by Dec. 9; present Dec. 10. Slides are not included here.
