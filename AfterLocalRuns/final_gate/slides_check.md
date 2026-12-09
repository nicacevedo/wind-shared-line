# Slides and demo check

**Status: Open.** No existing deck matches the final report. The demonstration workflow is ready and tested (`prototype/DEMO.md`).

Deliverable 3 asks for slides submitted by December 9 and a 12-minute presentation on December 10 covering the research question, mathematical model, solution approach, a prototype demonstration and the main findings. The gate asks that the slides match the final report's numbers, without redesigning the deck unnecessarily.

## Decks found

Each deck's text was searched for 27 of the report's headline numbers (for example 6,241, 1,343, 593, 18.1%, 73.83, 26,278, 23.81, 355, 15/480). None of the four decks contains any of them.

| Deck | Pages | What it presents | Matches final report? |
|---|---|---|---|
| `final-documents/workshop-2/slides.pdf` (latest, 8 Dec 10:48) | 14 | "Who gets the last megawatt? Reserve commitments and monitoring": McCoy example, two line-sharing contracts ($57,530 vs $58,114), WIND2 learning on 11 April, reserve-floor contest (141 flagged hours, +$90), reporting game, value-weighted screens, Stackelberg inspection | No. Reserve-contract framing. Only the section f numbers (141 hours, $90) coincide with the report. No Table 1 benchmark, no Game 3 fleet results, no D0–D3 comparison. |
| `final-documents/revised/slides.pdf` | 17 | Same framing as above, earlier revision | No |
| `final-documents/Strategic_Compliance_Final_Slides.pdf` | 38 | Earlier "strategic compliance" research deck | No |
| `colocated-wind-storage-wargame/Clean Start/Our References/update_20261120/Slides_Submitted_Wargame2.pdf` | 11 | Workshop 1 deck | Not applicable (Workshop 1) |

## Stale figures and labels to avoid

* **B72 learning figure.** The teammate's labels 74.8% / 42.5% / 26.4% (belief learner at 20/50/100 windows) are stale. The current B72 summary at B `59fbe09` gives **73.83% / 41.72% / 26.13%** (belief), **23.02% / 26.60% / 26.59%** (action-value) and **100%** (fixed). A regenerated figure is in `slides_assets/b72_learning.pdf` / `.png`, with data in `b72_learning_data.csv`, made by `make_b72_learning_figure.py`.
* The teammate's `manuscript/final-report.tex` on B `origin/main` still says "Belief violations fall from 74.8% to 26.4%". Its gnuplot source reads `results/72-fleet-learning.dat`, which is not committed. Do not copy numbers from it.
* B74 uses 100 paired seeds; B78 uses 50. Do not mix them on one slide without saying so.

## Number crosswalk for a deck aligned to the final report

Every value below is verified in `claims_verified.csv` (claim ID in brackets).

| Slide topic | Value to use | Claim |
|---|---|---|
| Setting | 5 owners, shared POI K = 156.95 MW; ERCOT West Hub, March–April 2025 | a1, c3, b1 |
| Game 1 result (Table 1) | Informed ε-Nash vs fixed rule: +$6,241/day [3,524; 10,320], 50/60 days better, +11.3%; attempted overflow 154 vs 417 MWh/day (63% less) | d7, d9, h3 |
| Equilibrium vs heuristic | Rival information +$1,343/day over the zero-rival optimizer; central coordination adds $593/day (about 1%) | d10, d11 |
| Equilibrium verification | Converged every informed hour, at most 16 sweeps, max residual $0.997; Gurobi agrees within $0.015/day | d2, d3 |
| Held-out check | Last 30 days: +$8,380/day [3,301; 16,388] | d8 |
| Learning (Game 1) | 94 exact / 310 censored / 76 empty observations of 480; 15/480 focal decisions changed, 0/1,920 peer decisions; focal net −$2.85/day [−23.89; +14.42] | e1, e6, e3 |
| Learning (Game 3, B72) | Belief learner 73.83% → 41.72% → 26.13% violations at 20/50/100 windows; action-value about 23–27%; fixed 100% | e12–e14 |
| Contested: reserve | Relaxed reserve floor: focal +$90.11/day [+2.31; +186.82]; SOC telemetry flags 141 relaxed hours, 0 compliant | f1, f6 |
| Contested: monitoring | B41 gross gain $1,347/day without audits → $1,111 / $711 / $245 at budgets 1/3/6 | f8, f9 |
| Resilient design (Figure 1) | Stationary learners: D2 cuts mean unrecovered gain 18.1% ($32,082 → $26,278/episode), p95 −17.6%, same 50 audits | g12, g10 |
| Design tradeoff (B78) | Optional verification saves 14.84 nominal audits but raises contested exposure by $3,320.29; break-even $23.81/audit at p = .1 | g19 |
| Sensing design (B55) | Contested detection power (5% honest alarm rate): aggregate 5.00%, + endpoint SOC 10.68%, + full SOC path 19.74%, component meters 21.59% | g1 |
| Prototype | Smoke test 9/9 PASS; 116/116 report claims recomputed from source | `prototype/run_smoke.sh`, h1–h9 |

## Demo status

`prototype/DEMO.md` gives three commands, about 2 minutes in total: a Game 1 dispatch and belief trace, a Game 3 D0-vs-D2 comparison, and the claim check. Every expected output in it was produced in this gate from the unpacked archive.
