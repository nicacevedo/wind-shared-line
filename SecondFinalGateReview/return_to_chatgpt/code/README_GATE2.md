# gate2: second evidence gate for Game 3 (learning, adaptation, transfer, truthful controls)

These checks use repository B's fleet engine at `59fbe09` (`repos/B_59fbe09/simulation/multi-generator/fleet.py`) without changing it.
`code/fleet_logged.py` is a copy of `fleet.episode` with logging added. It has two optional extensions, both off by default:
per-owner policy mixtures, and the `random-derate` truthful-control scenario.
`verify_equivalence.py` shows that its metrics and traces equal the unmodified engine on all 167 arms of experiments 71–78 (13,100 episodes, 0 mismatches).
The unit of analysis is the seed (one episode). Owner-windows are never treated as independent samples.
Intervals are normal 95% intervals across seeds, the engine's convention. p95 is the nearest-rank value `sorted[ceil(.95n)-1]`.

Run from the archive root with any Python 3.13 (standard library only, except matplotlib for figures):

```sh
P=repos/B_59fbe09/simulation/multi-generator
python3 -I gate2/code/verify_equivalence.py --pinned $P --results repos/B_59fbe09/results/multi-generator --out out/gate2/equivalence   # ~1 min
python3 -I gate2/code/run_gate_experiments.py --pinned $P --out out/gate2/L1_L2 --only L1,L2     # ~5 s on 8 cores
python3 -I gate2/code/run_gate_experiments.py --pinned $P --out out/gate2/L3_L4 --only L3,L4     # ~3 s
python3 -I gate2/code/write_example_action_logs.py --pinned $P --out out/gate2/action_logs
python3 -I gate2/code/check_stage_dominance.py --pinned $P          # weak dominance (7,200 cases) and nominal uniqueness of the no-audit stage equilibrium
python3 -I gate2/code/recompute_b71_deterrence.py --pinned $P --b71 repos/B_59fbe09/results/multi-generator/71-fleet-strategies-summary.json --out out/gate2/claims
python3 -I gate2/code/make_fleet_commented.py $P/fleet.py out/gate2/fleet_commented.py   # proves the commented copy has the pinned syntax tree
python3 -I gate2/code/recompute_fleet_claims.py --pinned $P --b55 course_package/results/B_exp55/analysis_default_H168_T4.json --out out/gate2/claims   # B71-78 report numbers + extended-report Appendix C table (133 pass)
python3 -I gate2/code/make_gate_figures.py --pinned $P --out out/gate2/figures                    # needs matplotlib
for f in L1_L2/gate_experiments_summary.json L3_L4/gate_experiments_summary.json; do cmp out/gate2/$f gate2/results/$f && echo "identical $f"; done
```

| Check | Question (Scope) | Design | Saved output |
|---|---|---|---|
| L1 | Does Game 3 learning change behavior within an episode? (Q3, Q4) | B72 arms (D2, one audit per window), H = 20, 50, 100. Checks that the shorter runs reproduce the first 20 and 50 windows of the 100-window run (reports, audits, learner states; remaining budget differs by design), then reports window blocks 1–20, 21–50 and 51–100 over 100 seeds | `results/L1_L2/`, `results/figures/L1_*` |
| L2 | Do owners respond to a change of defender? (Q6) | B77, D0 throughout vs. a switch from D0 to D2 at window 26. Checks that windows 1–25 are identical, then reports paired post-switch differences (behavior vs. recovery) | `results/L1_L2/`, `results/figures/L2_*` |
| L3 | Does the D2 benefit transfer to policy populations not used in B71–78? (Q7, Q9) | Prespecified (`code/prereg_L3_L4.json`; its hash was recorded before any run, locally, not in a public registry). Fresh seed 20261209. MIX5 = two owners each of belief / action-value / over-only / under-only / random; UNDER and OVER as secondary populations. D0, D2 and omnibus are frozen | `results/L3_L4/L3_*` |
| L4 | Nonstrategic disruption baseline in the fleet (Scope stress-testing) | Truthful owners only, D0/D2: stationary, shift, rare, noise, and a random-derate extension (K = 90 MW with probability 0.1 per window) | `results/L3_L4/L4_*` |
| B71 | How do audits protect: deterrence or recovery? (Q1, Q6) | Belief, random and no-audit-Nash reporters with 0 vs 50 audits under D0. Splits the exposure reduction per seed into lower raw gain (deterrence) and audited gain (recovery) | `results/claims/B71_deterrence_decomposition.csv` |
| Logs | Saved Game 3 actions | Per-owner/per-window records for four example episodes, each checked against the unmodified engine | `results/action_logs/` |
| Ledger | Every report number | `ledger/claim_ledger.csv`: prior 116 claims + delta + recompute + L1–L4 | `ledger/` |

Disclosure: after its hash was recorded, `run_gate_experiments.py` received a statistics-only fix (`mstat` returns NaN when no seed has a defined value) and lost a stray unused line. The fix followed a first attempt that crashed in the L1 summary step (`ZeroDivisionError` for the fixed policy, which has no truthful windows) before writing any output. Seeds, populations, designs, metrics and the verdict rule did not change. A fresh rerun of the final script reproduces all six saved output files byte for byte (`logs/fresh_rerun_byte_compare.log`).
