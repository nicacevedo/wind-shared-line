# Report updates: V2 report → verified candidate

**How to apply.** `report_candidate/report.tex` is the complete, compiled, paste-ready replacement. It builds to 7 main-body pages, 1 page of references and 1 optional appendix page. `report_patch.diff` applies every change below to `Local CLI/Wargame_V2_Report.tex` (sha256 `72a8835b…654d`); the original is untouched. Every number in the candidate comes from a file under `results/`, and `tests/test_course_final.py` checks the quoted values against those files.

## 1. Section-by-section replacements (candidate TEX line ranges)

| Section | Lines | What changed and why |
|---|---|---|
| Title, names | 21–23 | Team names taken from the Workshop 1 report (`colocated-wind-storage-wargame/archive/docs/workshop1/report.md`). **Team to confirm spelling** (that report writes "Nicolas", without an accent). |
| a) Setting and RQs | 26–35 | Same three RQs. Adds "Building on Workshop 1" (the 14-cell design → what was kept and added) and a visible **TEAM INPUT REQUIRED** slot for the written feedback, which was not found. |
| b) Literature and practice | 36–45 | Citations re-verified. Adds Monderer–Shapley (potential games) and Avenhaus–von Stengel–Zamir (inspection games); removes the repository self-citations from the practice claims. ERCOT claims are limited to what the cited pages and data products show. Practice-vs-assumption table now lists K = 0.6 × nameplate, battery ratios, the HSL proxy, perfect foresight and the stipulated fee. |
| c) Game formulation | 46–70 | Game 1 written as implemented: product feasible sets, charging from own wind only, equal-split fee, realization rule, and the three information cells (FULL = individual plans; aggregate cell gives identical results). Adds the nonstrategic rule definition. Game 2 is now concrete: focal WIND2, report grid {0, 2.5, 5, 10, 20}⁴ MW, allocation min(q, l, Kl/(l+S)), one-sided linear test, committed alarm-only/uniform policies, hard budget, \$50 fine + disgorgement, monitor objective = gain + audit cost. |
| d) Solution and RQ1 | 71–83 | **Replaces the synthetic normalized benchmark with the historical matched rule benchmark** (Table 1, Fig. 1). Adds the exact-potential argument for the historical equal-split game, monotonicity of damped best responses, historical ε-Nash residuals, and the Gurobi cross-check. |
| e) Learning | 84–96 | Algorithm details checked against code (rule-B thresholds, sd = 8% of rival nameplate, all owners learn in the adaptive regime). New characterization: observation types, belief paths (Fig. 2), forecast error, uninformative-update contraction verified on data, and B's synthetic cycling and learning-trap results for Q4. |
| f) Contested conditions | 97–106 | Repository B's historical results replace "rankings require reproduction": experiments 41/45 (budget and audit-cost trade-offs) and 39 (misspecified screen). Adds the fault-vs-strategic-curtailment identifiability case and the transfer tests (inspection game; omitted-hour screen). |
| g) Resilient design | 107–116 | Experiment 55 rerun at the pinned branch with corrected denominators (Table 4). Stress test kept and reproduced exactly (Fig. 3b); full table moved to appendix A.3. |
| h) Prototype + Scope table | 117–140 | Pins, data flow, user-selectable options and verification status. All nine Scope answers updated to historical evidence where it now exists. |
| Appendix | 158– | Parameters, verification log, full stress table. Optional; the main text is self-contained. |

## 2. Old → new numbers

| Quantity | V2 report | Verified now | Units / denominator | Source |
|---|---|---|---|---|
| Fleet margin: central / ε-Nash (rival plans) / zero-rival | 61,950.65 / 61,357.58 / 60,014.90 | unchanged (reproduced to 3e-11) | \$/day, mean of 60 days | `results/A_rule_benchmark/analysis/reproduction_vs_committed.csv` |
| Attempted overflow, same cells | 0.00 / 154.09 / 460.14 | unchanged | MWh/day, 60 days | same |
| Central − ε-Nash | \$593/day (0.96%) | \$593.07 [353.03, 863.23]; 60/60 days positive | \$/day, paired bootstrap over 60 days | `matched_policy_comparison.csv` |
| Value of rival information | \$1,343/day, −306.05 MWh/day | \$1,342.68 [975.75, 1,739.42]; overflow −306.06 | \$/day; MWh/day | same |
| **Nonstrategic rule (new, historical)** | synthetic only: all-wind 26.11, battery rule 19.92 normalized units | rule margin \$55,117.07, net \$13,424.52, overflow 416.93 MWh/day | \$/day, 60 days | `table1_dispatch.csv` |
| ε-Nash − rule | synthetic +23.76 [20.79, 26.73] / +29.95 [27.74, 32.16] | **+\$6,240.51 [3,523.80, 10,320.18]**, median \$2,792, 50/60 days > 0, worst −\$758.60; held-out 30 days +\$8,380 [3,301, 16,388] | \$/day, paired by day | `table1_dispatch.csv` |
| Zero-rival − rule; central − rule | — | +\$4,897.83 [2,173, 8,993], 43/60; +\$6,833.58 [4,111, 10,889], 55/60 | \$/day | same |
| Net settlement (after fee): rule / zero-rival / ε-Nash / central | — | 13,425 / 14,001 / 45,949 / 61,951 | \$/day | same |
| Equilibrium residual | synthetic < 1e-6 | historical: max \$0.997, median of daily max \$0.14, 0/60 non-converged, ≤ 16 sweeps; Gurobi vs HiGHS ≤ \$0.015/day | \$ unilateral gain | `benchmark_checks.json` |
| Learning: focal changes, peer changes | 15/480; 0/1,920 | unchanged (same for tolerances 1e-6 to 1e-2 MW) | hours | `paired_summary_recomputed.csv` |
| Focal net, update − frozen | −\$2.85 [−23.89, 14.42] | unchanged; 13/20 days exactly 0 | \$/day, 20 days | same |
| Predictor − persistence | −\$1,777.53 | −\$1,777.53 [−2,968.12, −762.14] | \$/day | same |
| Recognition | 8/20 switch, 5/20 fixed | unchanged; afternoon belief switch − fixed +0.049 [0.009, 0.098] | days; belief | `learning_checks.json` |
| Rival-forecast MAE, update − frozen | — | +0.10 [−0.02, 0.22] MW (adaptive) | MW, 20 days | `forecast_error_paired.csv` |
| Observation types (focal) | — | 94 exact / 310 bound / 76 none | hours of 480 | `observation_types.csv` |
| Reserve floor removed: focal / peers / fleet net | +90.11 / −133.03 [−312.79, 27.85] / −42.91 | unchanged; focal CI [2.31, 186.82], fleet CI [−287.22, 187.89]; shortfall +40.06 [27.91, 53.60] MWh/day | \$/day, 20 days | `results/A_violations/paired_summary.csv` |
| Telemetry screen | 141 flagged, 0 compliant | 141 TP, 0 FP (hour level) | hours | `reserve_detection_score.csv` |
| Exp. 41 gain at B = 1/3/6, p = 1 | "requires reproduction" | 1,111.42 / 710.82 / 245.33 (no audits: 1,346.98) | \$/day, exact expectation over 20 days × 6 windows | `results/B_historical/41-*.dat` |
| Exp. 45 objective, alarm-only vs uniform | "requires reproduction" | B=1: 1,111 vs 1,051 (cost 0), 1,192 vs 1,151 (cost 100); B=3: 711 vs 655, 858 vs 955; B=6: 245 vs 0, 276 vs 600 | \$/day | `45-*.dat` |
| Exp. 39 violating windows, \$500 fine, p = 1 | — | true weights 0.0%; persistence-proxy weights 24.2% | share of 120 windows | `39-*.dat` |
| Exp. 55 honest alarm | 5.03 / 5.00 / 4.95 / 4.97 % | unchanged (Monte Carlo) | % of 4,200 windows | `analysis_default_H168_T4.json` |
| Exp. 55 discrepancy alarm | 5.03 / 10.66 / 19.68 / 21.57 % (MC) | analytic 5.00 / 10.68 / 19.74 / 21.59 % (MC values unchanged); windows with a visible shift 0 / 28.0 / 40.3 / 37.0 %; alarm given visible shift — / 25.3 / 41.6 / 49.9 % | % of 4,200 windows | same |
| Inspection game cost (mixed; alarm-based) | 1.49 both, 0.67 honest; 7.52 / 0.15 | unchanged | normalized | `inspection_generalization.csv` |
| Stress test | 0.3915 (SE 0.0244); 56.7→71.0%; C* = 0.4015p − 0.0100 | unchanged (rerun identical) | normalized per episode | `paired_cost.csv`, `stress_summary.csv` |
| Multi-owner synthetic (new) | — | simultaneous BR 2-cycle 38/49, sequential converges 49/49; no exploration 0/100 correct (regret \$425/round) vs 2% exploration 100/100 (\$25.67); omitted-hour screen 100/100 overstate vs 0/100, alarm 2.5% | starting profiles; runs | `results/B_multi_generator/rerun/summary.json` |
| Fault vs strategic curtailment (new) | stated qualitatively | identical event-hour records (max diff 3.6e-6) at hour 10 (6.325 MW) and 23 (95.55 MW) | MW / MWh | `outage_record_differences.csv` |

## 3. Model and algorithm corrections

1. **Information-cell labels.** V2's "Decentralized, aggregate rival plans" row is A's `D_P_EQ_FULL` cell, which reveals individual plans. The aggregate-only cell (`D_P_EQ_PRICE`) gives identical results on every day. The label is now "ε-Nash, rival plans known (individual or aggregate)".
2. **The zero-rival cell is not a Nash equilibrium.** Each owner optimizes against Q₋ᵢ = 0 (it converges in one sweep because nothing couples the owners). It is now labeled a heuristic ("optimizing, zero-rival forecast").
3. **Potential game.** V2 used the exact-potential argument only for its synthetic normalized game. It holds exactly for the historical equal-split planning game at every hour: separable local terms, an equally shared overflow charge and product feasible sets. The potential is concave, so a pure NE exists, and every damped best-response step weakly raises it. The causal (injection-share) allocation from Workshop 1 is *not* covered and is not used.
4. **Solution concept.** Each hour's remaining-horizon open-loop game is solved to ε = \$1 and executed in receding horizon; it is not a feedback equilibrium. The central planner is a benchmark, not a player.
5. **Learning `prior` semantics.** In A's trace the column `prior` is bₜ, the belief carried into hour t. The mixed prior pₜ = 0.02 + 0.96 bₜ is formed inside `update()`, and the column `posterior` is bₜ₊₁. The likelihood sd is 0.08 × the rivals' summed nameplate. In the adaptive regime all five owners learn; only the focal owner's arm is switched between update, frozen and persistence.
6. **Experiment 55 description.** The rates are window averages over all 4,200 windows, including windows where the discrepancy is invisible to the design. The aggregate design's discrepancy alarm rate equals α exactly because the shift is invisible to it (the profile keeps net export unchanged). The profile is the offline gain-maximizer against the aggregate test and is not re-optimized against the new designs. New per-window denominators are reported.
7. **Experiments 39/41/45 are exact expectations** over the Gaussian reference noise on 20 days × 6 four-hour windows (analytic alarm probabilities, backward induction), not Monte Carlo estimates. Focal owner WIND2; audit cost \$1 in 41; {0, 5, 25, 100} in 45. In 45 the chosen audit probability is 1 at every budget.
8. **Game 2 is reduced-form.** Rival requests are fixed at Game 1 compliant values, reports do not change dispatch, and audits are perfect. No closed-loop dispatch/reporting equilibrium is claimed.
9. **The synthetic nominal benchmark was removed** from the main text. The matched historical rule benchmark answers Scope Q1–Q2 directly.

## 4. Response to Workshop 1 feedback

**Blocked.** No written Workshop 1 feedback was found in the repositories, `docs/`, `class_references/` or the context files. The candidate carries a visible red placeholder in section a. The only direction on record is the instructor guidance relayed by the team (prioritize complete compliance with the Wargame instructions and correct course concepts over novelty or operational realism), and the candidate follows it: structure a–h, the nine Scope answers, and course-correct terminology (exact potential game, ε-Nash, commitment/leader–follower, Bayesian belief learning). The team should replace the placeholder with the actual feedback points and one sentence per point.

## 5. Final claims (supported) and limitations

**Claims.** (i) On 60 historical days with identical inputs, ε-Nash dispatch with rival information beats a nonstrategic price rule by \$6,241/day and comes within \$593/day of central coordination. Most of the value of coordination comes from optimization and rival information. (ii) Belief learning from censored settlements weakly detects a rival switch but does not change decisions or payoffs. (iii) The modeled vulnerabilities are an incentive conflict, unobservable availability or SOC, and screen misspecification. The best audit policy depends on budget and audit cost. Extra telemetry raises detection at no nominal false-alarm cost but leaves tail risk and budget limits.

**Limitations.** Perfect foresight; stipulated overflow charge; HSL used as availability; no AC network; no feedback from reports to dispatch; perfect audits; synthetic sensing, stress and transfer tests; daily belief resets (no long-run convergence or collusion claims); no real misconduct inferred; Workshop 1 feedback missing.
