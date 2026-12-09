# Slide inputs for the December 10 presentation (12 min + 2 min Q&A)

**Status.** No existing deck matches the final report.
- `final-documents/workshop-2/slides.pdf` (14 pages) has a different framing: the McCoy example and line-sharing contracts.
- B's Beamer deck at `44ef53e` follows B's theorem-style manuscript and cites the FERC Rockaway case that the report no longer uses.

**Requirement.** Deliverable 3 asks the talk to cover the research question, mathematical model, solution approach, a prototype demonstration and the main findings.

**This file.** A slide plan aligned to the report candidate. Every number carries its ledger ID (`report_inputs/claim_ledger.csv`) and every figure has a path. **A person must build the deck and run a timed rehearsal.**

Figure paths (inside `prototype/Wargame_Prototype_v2.zip` unless noted):

| Asset | Path | Use |
|---|---|---|
| Figure 1 (D2 vs D0 paired reductions) | `report/fleet_paired.pdf` | slide 9 |
| L1 within-episode learning (violations and audit-risk estimate, 100 windows) | `gate2/results/figures/L1_B72_within_episode.pdf` (also `experiment_results/figures/` here) | slide 6. **Replaces** `slides_assets/b72_learning.pdf`: its "separate cold starts" bars are now shown to be prefixes of one learning path |
| L2 defender switch (identical first halves, then divergence) | `gate2/results/figures/L2_B77_switch.pdf` | slide 7 |
| Tables 1, 5, 6, 7 | `report/report.tex` (copy the rows) | slides 4, 8, 9 |

## Slide plan (11:40 of speaking plus 20 s buffer)

| # | Time | Title / message | Content and numbers (ledger) |
|---|---|---|---|
| 1 | 0:40 | **Who controls a shared grid connection?** | Five wind–battery owners share one point of interconnection with K = 156.95 MW (P-c3); ERCOT West Hub, March–April 2025 (P-b1). RQ1 strategy and information; RQ2 learning; RQ3 monitoring and design under strategic reporting |
| 2 | 1:00 | **Three linked games** | Game 1: hourly dispatch, exact potential game. Game 2: historical reporting vs committed inspection (leader–follower). Game 3: 10 owners × 50 windows, private capability, noisy references, scarce audits, monitors D0–D3. One line each on players, information, actions and payoffs. Show k = min{ℓ, Kℓ/(ℓ+R)} and L_k = Σ(1−A)G⁺. Say "linked, not one jointly solved game" |
| 3 | 0:50 | **Solution concepts** | The potential gives a pure NE. Sequential best responses converge in at most 16 sweeps with residual ≤ $0.997, and Gurobi agrees within $0.015/day (P-d2, P-d3): an ε-Nash of the hourly planning game. Game 2: backward induction. Game 3: without audits, the (+5, −5) report weakly dominates (7,200 cases) and is the unique stage equilibrium under nominal conditions (D-stage-*). Learners are simulated, not solved |
| 4 | 1:00 | **RQ1: strategy and information** | Table 1: informed ε-Nash +$6,241/day [3,524; 10,320] vs the fixed rule, 50/60 days (P-d7, P-h3). Decomposition: zero-rival optimizer with own-path foresight +$4,898, rival plans +$1,343, central coordination +$593 (P-d7, P-d10, P-d11). Attempted overflow −66.5% vs zero-rival (P-d10). Held-out 30 days: +$8,380 (P-d8) |
| 5 | 0:40 | **RQ2a: learning from settlements (Game 1)** | 94 exact / 310 censored / 76 empty observations (P-e1). 15/480 focal decisions change (P-e6). No established forecast or payoff gain; persistence beats the two-policy predictor by $1,777.53/day (P-e5). Message: belief updating is not automatically valuable |
| 6 | 1:10 | **RQ2b: learning audit risk within an episode (Game 3)** | L1 figure. Belief violations 73.83% → 20.31% → 10.54% (windows 1–20 / 21–50 / 51–100; exploration gives 7.1% in expectation), paired −63.3 pp (L1-belief-*). Violators estimate a 5.4% audit chance while 11.8% are audited (L1-belief-pooled-audit-*). Action-value learners do not fall (23.0 / 29.0 / 26.6%). Controlled games: cycles in 38/49 starts (P-e16); exploration escapes the learning trap in 100/100 runs; 49/50 policies above Nash, none pass the all-state test (P-e18) |
| 7 | 1:10 | **RQ3a: contested conditions and response to the defender** | Reserve floor: focal +$90.11/day [2.31; 186.82], SOC deficiency +40.06 MWh·h/day (P-f1, P-f4); SOC telemetry identifies all 141 deficient hours but not intent (P-f6). B41: gain without audits $1,347/day falls to $1,111 / $711 / $245 at budgets 1/3/6 (P-f8). L2 figure: after switching D0 → D2, belief violations fall 7.02 pp, $104/window less exposure at the same 1 audit/window (L2-belief-*). **B71: 94% of audits' protection is deterrence, 6% recovery** (B71-belief-decomp) |
| 8 | 0:50 | **RQ3b: structural redesign (more information for the monitor)** | Table 5 (B55): contested power 5.00% (aggregate) → 10.68% (endpoint SOC) → 19.74% (full SOC path) → 21.59% (component meters), with honest alarms about 5% (P-g1). An alarm is not an audit |
| 9 | 1:10 | **RQ3c: audit allocation, stress and transfer** | Figure 1: D2 lowers exposure vs D0 in every contested condition. Stationary −18.1% ($32,082 → $26,278), p95 −17.6% (P-g12, R-g-B74-*). B76: continuous omnibus has the lowest mean ($1,431), beating D2 by $85 [22, 149] (R-g-B76-*). Prespecified new mixture: D2 saves $3,573 [2,867, 4,279] (19.9%), not established for under-only reporters (L3-*). Historical replay: $1,883 (B81) |
| 10 | 0:50 | **Efficiency vs security; nonstrategic disruption** | B78: optional verification saves 14.84 nominal audits but costs $3,320.29 in contested exposure; break-even $23.81/audit at p = .1 (P-g19). L4: truthful owners → zero exposure, only less delivered energy (10,750 / 12,380 / 12,130 MWh); doubled noise raises honest alarms to 26.4% (D0) vs 19.5% (D2) after the midpoint (L4-*) |
| 11 | 1:30 | **Prototype demonstration** | Live, or a recorded fallback (below). The archive has pinned code for A and B, saved inputs and results, 9/9 smoke checks, a per-owner action log for Game 3 and a claim ledger covering every report number |
| 12 | 0:50 | **Conclusions and limits** | (1) Rival aggregate information captures most of the coordination value. (2) Learning helps only when feedback is informative; within an episode, adaptive owners learn to report truthfully more often. (3) Audits work mainly by deterrence, so the defense must anticipate responses. (4) Independent sensing plus continuous risk ranking are the candidates; costs and tails decide. Limits: fixed prices, stipulated charges and audits, synthetic references, no storage in the fleet, no claim about real misconduct |

## Demo script (DEMO.md v2 section 2, tested; about 1 s per command)

```sh
cd Wargame_Prototype && PY=smoke_out/venvA/bin/python && mkdir -p demo
# Figure 1's stationary comparison: the same 100 paired seeds as experiment 74
$PY -I examples/fleet_episode.py --policy belief --defense D0 --scenario stationary --reps 100 --out demo/d0
$PY -I examples/fleet_episode.py --policy belief --defense D2 --scenario stationary --reps 100 --out demo/d2
# Per-owner actions of one episode (who misreports, who is audited)
head -5 gate2/results/action_logs/B74_stationary_D2_belief_rep0_owners.csv
```

Expected output: D0 gives $32,082/episode and 49.0% violations; D2 gives $26,278 and 41.7%, an 18.1% reduction with the same 50 audits. DEMO.md section 1 (Game 1 dispatch and belief trace) is optional if time allows.

**Fallback if the live demo fails:** show `smoke_out/` logs and `gate2/results/figures/L1_B72_within_episode.pdf`. Run `bash run_smoke.sh` once before the talk so the environments exist; the first build needs internet access and takes about 3 minutes.

## Anticipated questions (short, verified answers)

| Question | Answer |
|---|---|
| Is the ε-Nash a true equilibrium of the day? | It is an equilibrium of each hour's open-loop planning game in a receding horizon, not a feedback equilibrium. The residual is ≤ $1 with a Gurobi cross-check |
| Do learners converge? | No convergence claim. B72 shows adaptation within an episode. B64 cycles under simultaneous updates. Learned above-Nash policies fail the all-state equilibrium test |
| Why is D2 not always best? | B76: continuous omnibus ranking beats D2 by $85 [22, 149]. In L3, the saving is not established for under-only reporters |
| How do you know the gains are not noise? | Paired seeds with common random numbers; normal 95% intervals over 100 seeds; bootstrap over days for Game 1; prespecified L3 |
| Is any of this real misconduct? | No. HSL is an availability proxy, and reports, audits and fines are stipulated. Intini & Waterson motivate the question; no allegation is made |
| Why 94% deterrence? | With 50 audits, belief learners' raw gain falls by $58,957 per episode (deterrence), while audits recover $3,847 (recovery). Random reporters do not adapt, so audits only recover |
| What does extra sensing cost? | B55 measures detection power, not dollars. B78's break-even is conditional on the scenario mix |

## Numbers not to use

- 74.8 / 42.5 / 26.4 (stale B72 labels). Use 73.83 / 41.72 / 26.13 whole-episode, or the L1 blocks.
- "Fixed-share design reduces exposure 99% in every condition" (not reproducible).
- B80 63.9% in place of B55.
- 31.1% for the rare-condition reduction. Use **31.0%** (unrounded) if shown.
- "Three failing B tests due to a missing dataset". The correct statement is one test with three errors from a macOS path issue.
- B74 (100 seeds) and B78 (50 seeds) on one slide without saying so.
