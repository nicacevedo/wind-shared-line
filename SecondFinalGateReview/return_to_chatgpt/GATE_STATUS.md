# Gate status: every REQUIREMENTS_MATRIX item

Date: 9 December 2026. Labels: **Satisfied** means the evidence was executed or read in this gate and the recommended report text (`report_inputs/candidate/report_candidate.tex`) states it correctly. **Partial** means the content is there but a named step remains. **Blocked** means only a person can close it. **Optional** means not required.
"Ledger" IDs refer to `report_inputs/claim_ledger.csv`, which has 450 rows and 0 failures. An independent Codex review of the edits was verified point by point (`verification_logs/codex_review/RESPONSE.md`).

Overall: **every content requirement is Satisfied.** Five items remain, and each needs a person or a final build:
1. Workshop 1 feedback provenance (D3-R1)
2. The final pdfLaTeX build and page check (D3-R0)
3. The slide deck and a timed rehearsal (D3-S1)
4. Submission (D3-S2)
5. A one-minute manual check of one DOI link (D3-b4)

No item depends on an unexecuted test.

## Compact L1–L5 table (local gates requested by the earlier audit)

| Gate | Question | Result | Status |
|---|---|---|---|
| L1 | Are B72's 20/50/100-window runs nested, and what happens within an episode? | The 20- and 50-window runs reproduce the first windows of the 100-window run on 100/100 seeds for belief, action-value and fixed (reports, audits, learner-state digests; remaining budget differs by design). Belief violations by window block: 73.83% [73.02, 74.64], 20.31%, 10.54% (exploration floor 7.1%). Paired change −63.29 pp [−64.26, −62.32]. Pooled over violating owner-windows, the audit estimate is 5.4% → 11.7% (windows 1–20 → 51–100), while 11.8% → 19.4% of violations are audited. Action-value: 23.02%, 29.00%, 26.58%. Fixed: 100% | Satisfied |
| L2 | Is B77's change behavioral? | Windows 1–25 are identical on 100/100 seeds for all 5 policies. Post-switch, belief learners: −7.02 pp [−8.19, −5.85]; unrecovered −$104.43/window [−121.29, −87.58], of which raw −$96.05 and recovered +$8.38. Audits are unchanged at 1/window. Action-value: −3.57 pp, −$74.97/window, under-reports +1.15 pp. Fixed: +$0.03 [−0.10, 0.15] | Satisfied |
| L3 | Does the D2 benefit transfer to a population not used to select designs? | Prespecified (plan hashed locally before the runs; not a public registry). On MIX5, D2 vs D0 saves $3,573 [2,867, 4,279] (19.9%), p95 $5,474 [bootstrap 2,255, 6,825]: **transfers**. Omnibus vs D2: −$213 [−572, 145], not established. UNDER: D2 vs D0 $23 [−8, 53], **not established**. OVER: $4,734 [4,144, 5,325], transfers. Savings differ by population (MIX5 − UNDER $3,550 [2,841, 4,260], post hoc) | Satisfied (honest mixed result) |
| L4 | Nonstrategic disruption inside the fleet | With truthful owners, all assertions pass: 0 violations, 0 exposure, 0 unused, and all 50 audits find compliance. Delivered MWh: 12,500 / 10,750 / 12,380 / 12,500 / 12,130.4 (random derate, a gate extension; p95 shortfall 630). Honest alarms: 0.462% (D0) and 0.416% (D2), equal to B74's nominal values. With noise, D0 26.41% after the midpoint | Satisfied |
| L5 | Is there a reproducible same-game structural redesign (the "fixed-share 99%" claim)? | Nothing implementing it exists in any local repo, branch or package. The 99% claim is also false for the alternative-learner arm (earlier audit: 87.6%). B55 stays the structural redesign; its 12 values are verified from the analysis JSON | Satisfied for B55; fixed-share claim **must not be used** |

## 1. Deliverable 3 and syllabus

| ID | Status | Evidence |
|---|---|---|
| D3-R0 | Satisfied (candidate); final build check required | Candidate compiles with tectonic to 9 pages: 8 body pages plus references, no overfull boxes, no undefined references (`report_inputs/candidate/build/`). Free space per page is 11 / 1 / 22 / 18 / 3 / 10 / 12 / 11 pt (natural plus shrink), measured by a probe; a tested one-line contingency cut exists for each tight page (REPORT_EDITS.md §1; `verification_logs/gate_L/page_fit.log`, `engine_line_compare.log`). The canonical PDF was built with pdfTeX, which is not installed here, so **the main agent must rebuild with pdflatex twice and confirm 8+1 pages**. The tightest pages are 5 and 8; the cut list in REPORT_EDITS.md applies if needed. Author line "Nicolás Acevedo Villena, Subham Saha, Ziqi Wei" matches the submitted Workshop 1 PDF (sha256 996ca5a2…, first gate) |
| D3-R1 | Partial: needs human input | No written Workshop 1 feedback was found in any local repo, the course package or the chat context. The canonical paragraph attributes the guidance as "oral guidance, as reported by the team". REPORT_PATCHES proposes a "December 8 discussion" wording and says the user confirmed it; this gate cannot verify that. The team chooses one wording (REPORT_EDITS.md §H1). Nothing was invented |
| D3-R2 | Satisfied | RQ1 answered in d (Table 1, decomposition 4,898 + 1,343 + 593), RQ2 in e (Table 2, L1), RQ3 in f–g (Tables 3–7, L2–L4, B55, B78); Q1–Q9 table in h |
| D3-a1 | Satisfied | p.1 setting, decisions (sell/store/curtail/discharge/report/audit) |
| D3-a2 | Satisfied | Shared limit and charge, private information, scarce verification (p.1) |
| D3-a3 | Satisfied | RQ2 now covers Games 1 and 3 (edit E1): learning, persistent errors, cycling and coordination |
| D3-b1 | Satisfied | ERCOT SCED/HSL/prices, references [2–4] (prior gate) |
| D3-b2 | Satisfied | Intini & Waterson (wind-specific) replaces the conventional-unit FERC anecdote (E2), numbered [10] in citation order. The earlier review verified it against the WRAP abstract; this gate did not re-fetch it (see D3-b4) |
| D3-b3 | Satisfied | Two-row box separates practice from assumptions. Edit E18 adds why the simplifications are used (also covers D3-c2) |
| D3-b4 | Partial: one manual click | All citations resolve (0 undefined). FERC entry removed. Intini DOI `10.1016/j.ijindorg.2023.102947` needs a one-minute browser check. B81–84 snapshot (B 44ef53e) is now in the archive. New entry [gate2] cites the gate's outputs |
| D3-c1 | Satisfied | Players, information, actions, payoffs for Games 1–3 (p.2). Owners do not see current rival reports; the monitor sees reports and references, truth only by audit (checked against fleet.py) |
| D3-c2 | Satisfied | E18 sentence plus p.8 limitations |
| D3-d1 | Satisfied | Potential-game proof, ε-Nash residual, backward induction, BNE definition. E4 adds the verified no-audit benchmark (`check_stage_dominance.py`: weak dominance in 7,200 cases, 0 failures; unique stage equilibrium under nominal conditions by iterated strict dominance) |
| D3-d2 | Satisfied | E5 separates optimization (+$4,898), information (+$1,343) and coordination (+$593) |
| D3-e1 | Satisfied | Bayesian opponent learner (A), belief and contextual action-value learners and adaptive monitor D2 (B) |
| D3-e2 | Satisfied | E6 gives the exact update rules from fleet.py (π̂ ← .8π̂ + .2A, Q ← Q + n^(−1/2)(U − Q), exploration 8%/12%) |
| D3-e3 | Satisfied | Table 2, L1 within-episode blocks, B64–66 |
| D3-f1 | Satisfied | Reserve-floor relaxation, matched physical fault, strategic reporting |
| D3-f2 | Satisfied | Tables 3–4, B39, B77 post-switch decomposition (E8), L4 truthful control (E13) |
| D3-g1 | Satisfied | B55 sensing architectures (structural), audit-allocation rules |
| D3-g2 | Satisfied | B55 nominal vs contested; B74 nominal plus 5 contested conditions; L4 nominal disruption |
| D3-g3 | Satisfied | B78 formula and break-even; B55 cost caveat; B76 ablation plus D2 − omnibus $85 [22, 149] (E10) |
| D3-h1 | Satisfied | Pipeline table, verification paragraph (E14 corrects the B-test cause) |
| D3-C1 | Satisfied | v1: fresh unpack with newly built environments, smoke 9/9 (Gate P). v2 (`prototype/Wargame_Prototype_v2.zip`, 1,368 files): fresh unzip, 0 hash failures, smoke 9/9; gate2 outputs, action logs, figure data and the B71 decomposition byte-identical; B81–84 eight files byte-identical and 4/4 tests; 13,100-episode equivalence and 133 claim recomputations identical; invalid CLI arguments give usage errors (`verification_logs/gate_L/v2_test.log`). `code/finalize_prototype_report.sh` puts the final report PDF into `report/` and re-hashes (dry run passed) |
| D3-C2 | Satisfied | `gate2/code/fleet_commented.py` is the Game 3 engine with 89 comment lines; its syntax tree is proved identical to the pinned fleet.py. A's core modules already have function docstrings (Gate P log 33) |
| D3-C3 | Satisfied | v2 README: per-table/figure commands, metric definitions (raw, net, distortion, surplus, falseAlarm, owner-log fields), known issues; DEMO with `mkdir -p demo` and an action-log step |
| D3-S1 | Partial: deck and rehearsal | No existing deck matches the report (B 44ef53e Beamer deck follows B's theorem-style report). `SLIDES_INPUTS.md` gives a 12-slide plan, number crosswalk, figures, demo script, timing and Q&A. A person must build the deck and rehearse to 12 minutes |
| D3-S2 | Blocked: human submission | Not submitted by this gate (prohibited) |

## 2. Typical wargame traits

| ID | Status | Evidence |
|---|---|---|
| O1 | Satisfied | One shared-connection setting, three linked abstractions |
| O2 | Satisfied | Owners and monitor (Games 2–3); five owners (Game 1). Clearing rule and nature are not players |
| O3 | Satisfied | 24 hourly decisions (Game 1), 6 windows (Game 2), 50 windows (Game 3; 100 in B72) |
| O4 | Satisfied | 10 assets, 9 actions per owner-window, common limit |
| O5 | Satisfied | Capacity, SOC/power, audit budget and per-window cap |
| O6 | Satisfied | Private capabilities, censored feedback, noisy references |
| O7 | Satisfied | A belief learner; B belief, action-value and adaptive monitor |
| O8 | Satisfied | Reporting noncompliance, reserve-floor relaxation, physical fault, shift/noise/rare stress, random derating (L4) |
| O9 | Satisfied | D0–D3, omnibus, uniform, optional verification, sensing architectures |
| O10 | Satisfied | B74: 24 arms × 100 seeds = 2,400 episodes. B71–78: 167 arms, 13,100 episodes, all re-executed equal to the committed summaries |

## 3. Module minimums

| ID | Status | Evidence |
|---|---|---|
| M1 | Satisfied | Game 1 exact potential game; Game 2 leader–follower; Game 3 Bayesian stage game |
| M2 | Satisfied | Updating vs frozen vs persistence (A); truth/random/fixed/no-audit Nash vs learners (B71–72) |
| M3 | Satisfied | Owners choose report direction and timing; monitor allocates scarce audits |
| M4 | Satisfied | B55, B74 (D0–D3 × 6 conditions), B76, B78, L3 |

## 4. Nine Scope questions

| Q | Status | Strongest verified answer (ledger) |
|---|---|---|
| Q1 | Satisfied | +$6,241/day vs rule (P-d7). B71 with 50 audits: random $24,317 and 127.2 MWh unused vs belief $32,082 and 41.5 MWh (R-q1a–f) |
| Q2 | Satisfied | ε-Nash +$1,343 over zero-rival; central +$593; no-audit benchmark weakly dominant and unique under nominal conditions (E4) |
| Q3 | Satisfied | Table 2 (weak recognition, no payoff gain); L1 block results (L1-belief-*, L1-belief-pooled-audit-*) |
| Q4 | Satisfied | B64 cycles 38/49; B65 trap; B66 49/50 above Nash, 0 pass all-state test. Action-value plateau about 27% (L1-q-violation) |
| Q5 | Satisfied | Fault/noncompliance ambiguity; aggregate-only sensing power 5.00%; noise misspecification alarms |
| Q6 | Satisfied | L2 decomposition. B71: 94% of the audits' effect is deterrence (B71-belief-decomp) |
| Q7 | Satisfied | B74 both learner classes (D1, D2); L3 MIX5: D2 saves 19.9%, under-only not established; B76 omnibus lowest |
| Q8 | Satisfied | B78 formula and $23.81 at p = .1 ($160.25 at p = .5); B55 sensing |
| Q9 | Satisfied | B74 tail p95; L3 prespecified new population; L4 truthful disruptions |

## 5. Suggested final deliverables

| ID | Status | Evidence |
|---|---|---|
| S1a | Satisfied | CLI: policy, defense, scenario, horizon, budget, fine, rep(s), seed. Invalid settings now give usage errors (`verification_logs/gate_L/fleet_episode_validation.log`). Game 1: `--day`, `--regime`, `--limit`, `--solver`, YAML config |
| S1b | Satisfied | 8 owner policies × 9 defenses through `examples/fleet_episode.py` |
| S1c | Satisfied | `--reps 1` or batch; same seed gives byte-identical output (Gate P log 19) |
| S1d | Satisfied | Game 1 hourly CSVs (A results; 16,800 + 7,200 rows); Game 3 per-owner/per-window logs (4 example episodes, equal to the engine) plus logger |
| S1e | Satisfied | Tables 1–7 and Fig. 1 mapped to commands (v2 README §3); all reruns match |
| S1f | Optional | CLI suffices; no GUI built |
| S2a–h | Satisfied | p.2 formulation; timing; termination at window 50 / hour 24 |
| S3a–c | Satisfied | Simple (rule, truth, random, fixed), strategic (ε-Nash, no-audit Nash), adaptive (learners, D2) |
| S4a | Satisfied | A matched physical fault plus L4 in-fleet truthful disruptions |
| S4b–d | Satisfied | Strategic reporters; adaptive response (B77/L2); new population (L3); four-plus defenses |
| S5 | Satisfied | B55 information redesign; B78 efficiency–security tradeoff |
| S6a | Satisfied | Nominal honest rows (B74; L4) |
| S6b | Satisfied | B71/B74 |
| S6c | Satisfied | L4 random derating (gate extension, labeled "an added scenario") plus A fault |
| S6d | Satisfied | Prescribed rare window (labeled as such) |
| S6e | Satisfied | B41/45 budget and cost, B73/75 budget and fine, B78 mixture |
| S6f | Satisfied | Noise/shift parameters; L3 new population |
| S6g | Satisfied | B74 24 configurations: means, SDs, p95, paired intervals |

## 6–8. Lecture language, numerical priorities, editorial rules

All checked. Specifically:
- The contextual learner is called "myopic update of Lecture 18 in four capability contexts", not stateless Q-learning (Lecture 18 slides: "each Q-value estimates today's payoff").
- B65 is called "the learning trap of Lectures 13–15", not a certified self-confirming equilibrium.
- B55 is not called persuasion.
- p95 is nearest-rank throughout. CI means a 95% interval for a mean; p95 is a quantile.
- B80 values are not used; the B80 aside was cut.
- The duplicated normalized break-even formula was cut first, as instructed.
- The table structure and the D3 a–h sections are unchanged.
