# Assessment of the final report and slide deck

*Wind Shared Line project, 8 December 2026. Covers `Strategic_Compliance_Final_Report.pdf`, `Strategic_Compliance_Final_Slides.pdf`, their source package, both repositories and their commit histories, the two source manuscripts in `docs/`, the whiteboard plans and the external sources. Repository state used: `colocated-wind-storage-wargame` at `e98a794` (branch `integration-20261208`, clean) and `wargame` at `91471ed` (clean).*

---

## 0. Verdict

**The research is sound. The documents undersell it.**

1. **The numbers hold up.** I checked about 130 numbers against the repositories, re-runs and primary sources.
   - Every number in the statistics and enforcement sections reproduces.
   - Every number in the economics and empirical sections matches the archived outputs.
   - What is left: one rounding error (39.4% should be 39.5%), one mislabelled statistic (the FERC review counts), one number I could not find ("65 dispatch-engine cases"), and three figures that exist only through a re-run.
   - Proposition 1 and the other proofs are correct. They need a few hypotheses stated explicitly (Section 5).
2. **The documents read as an evidence audit, not a research story.**
   - About one sentence in three in the main text contains a negation. "Not" appears 128 times in 5,700 words.
   - Every figure and slide ends with a disclaimer. The reader never hears a plain claim.
   - Together with the anonymous byline and phrases like "the supplied synthesis" and "archived", this gives the AI-generated feel you want to avoid.
3. **Three structural problems weaken the storyline more than any wording issue.**
   - **The two halves never meet.** The report says the bridge from the operating game to the reporting game "remains future work". Both repositories already contain it:
     - `wargame` experiment 63, committed this morning, runs the reporting monitor on Anchor's five wind farms with April 2025 historical inputs.
     - `unified/` E1/E4 in the operating repo gives the social-optimum versus legal-equilibrium comparison for the same five farms.
     - Neither appears in the report or the deck.
   - **The obligation the monitor experiments police is not the one that drives the gain.**
     - Line headroom produces 75–81% of the modeled gain.
     - Every multi-owner and audit experiment in the operating repo allows breaking only the energy floor, which produces 6–8%.
     - The report never says this.
   - **The best real evidence is buried.**
     - Terra-Gen (FERC 2026) involves two **wind farms with batteries**. They dodged regulation-down awards **only when prices were high**, and staff tracked when "CAISO was watching." It is a near-exact instance of the model, but it sits in one table row and the report doesn't say it involves wind and storage.
     - Arlington/McCoy (FERC 2024) is literally the line-headroom deviation: a controller curtailed batteries that held reserve awards so co-located solar could keep exporting under a shared POI limit.
4. **Most of the fix is editorial.** The remainder is three small analyses, of which one is done (Section 9). With the restructure in Sections 2–4, the deck can tell one story from start to finish:
   - why it matters
   - what the temptation is worth
   - what happens with no monitor
   - why reports matter
   - how to detect the gain
   - how to deter it on a budget
   - what a regulator should do

---

## 1. What the project has actually shown (findings ledger)

Confidence ratings: **High** means verified and reproducible, with clean math or data. **Med** means verified but sensitive to assumptions or the sample. **Low** means fragile or partly circular.

| # | Finding | Key number | Source | Conf. | Use in |
|---|---|---|---|---|---|
| E1 | Freeing reserve obligations is worth real money at a tight shared line | +$3,195 / +$5,652 per site-day (Anchor / Vortex), all 60 days positive | core reassessment `summary.csv` @4868e02 | High (but see R1) | Main |
| E2 | Most of it is line headroom | line only = 75% / 81% of all three | same | Med: no code for the split is committed | Main |
| E3 | Scarcity, not price spikes, drives it | nonbinding line: $873 / $1,320 (3.7–4.3× smaller); flat prices keep 81–88% | same | High | Main |
| E4 | A certain, automatic charge works | shortfall 174 → 45 → 0.7 MW·h/day at $0 / $25 / $100 per MW·h (Anchor); −74% at $25 | core REPORT, fee sweep | High (assumes perfect detection) | Main: bridge to the monitor |
| E5 | Forced all-day awards lose money; flexible offers don't | −$1,479 / −$2,729 vs +$997 / +$1,755 | fundamental games (re-run) | High | Backup or one line |
| E6 | Who controls the line matters | wind honours the reservation iff t + θ_w f ≥ m; battery-only liability cuts the Vortex award 585 → 401 MW·h/day | fundamental games (re-run) | High | One slide or backup |
| G1 | Value waterfall for Anchor's five farms (60 days) | no line limit $69,966 → shared line −$8,015 → 20% reserve −$3,656 → planner $58,295 → legal equilibrium $58,114 (C1) / $57,530 (C0) | `unified/results/e1_planners_stdout.txt`, `e4_equilibria_stdout.txt` (nico `c534b3c`) | High | Main (new) |
| G2 | Decentralization costs little; violation pays more | decentralization −$180 to −$764/day (0.3–1.3%); relaxing all floors releases $604/day | same | High | Main (new) |
| G3 | Violations don't crowd each other out | total gain $125 → $597/day for 1 → 5 violators; per member $125 → $119 | compliance_followup @f7b934a | High | Main (new) |
| G4 | Peers pay | focal owner +$90/day, peers −$133/day (20-day sample) | study_results @2c542f3 | Med (peer CI spans 0) | Main, with the CI |
| G5 | Without a charge most owners violate | 68% of owners per day (C1); 100% with a loose line | followup, no_audit_summary | Med | Main (new) |
| R1 | Pro-rata curtailment makes overclaiming pay, but only in congested, positive-margin hours | q = L = 10, K = 15: claim 15 → +60; c₊ = M₊KL/(q+L)² | report eq. (8)–(9), manuscript Lemma 1 | High | Main |
| R2 | On real inputs, profitable overstatement is common | 906 of 2,400 owner-hours (38%), Anchor five farms, April 2025 | `wargame` exp 63 | Med (HSL as truth) | Main (new) |
| R3 | The market's own check can't see it | EnergyAustralia: award = engine-computed availability in all 4 events | empirical evidence | High | Main |
| S1 | Detect the gain: minimax frontier | E* = τ‖c‖₁ + σ_c(z₁₋α + z_q̄) = 2.486 σ_c | Prop. 1 / manuscript Cor. 1 | High (classical corollary) | Main |
| S2 | Checking everything lets more through | synthetic week: omnibus 2.87×, grows as T^¼; exact payoff 1.40× | exps 58, K.2 | High | Main |
| S3 | **New:** the screens monitors actually use do worse | weekly total discrepancy 4.84×; per-hour threshold (Bonferroni) ≥ 2.5×; per-hour at 5% with no correction flags an honest operator 99% of weeks | my computation, `assessment_support/practical_screens.py` | High (per-hour figure is a lower bound) | Main |
| S4 | On real inputs the advantage is smaller but real | Anchor April 2025: $594 → $441 per daily window (−26%); −20% at equal system budget; one counterexample in 100 | exp 63 | Med | Main |
| S5 | Missing an hour can't be fixed by better meters | 31.6 vs 0.31 at 0.001 MW SD; on real inputs the lagged proxy costs +18% at 5 MW and +96% at 1 MW | exps 59, 63 | High | Main |
| S6 | Aggregate metering is blind to wind↔battery shifts | invisible gain 70.27; a generator meter gives a 45.40 → 27.49 frontier | exp 62 | High | Main |
| S7 | Offsetting reports can defeat two one-sided tests | 88.07 gain at 4.97% joint alarm; omnibus 27.9% | exp 61 | High (depends on settlement) | Backup or one line |
| D1 | Detection alone barely deters | at 80% target, omnibus allows ≥ 99.7% and the best test ≥ 59% of the maximum gain | manuscript main.tex:177 | High | Main |
| D2 | The quiet violator sets the fine | f₀* = 3.47 σ_c at μ = 0.54 (13% alarm); Anchor ≈ $1,669 per daily window | exp 60, 63 | High | Main |
| D3 | Audit the alarms once the fine is high enough | fine 7 (above 3.47σ_c): 4.97% vs 63.2% uniform; fine 4: needs 10.8% random audits | LP, re-solved | High (grid, commitment) | Main |
| D4 | Real settlements are light relative to the gain | penalty / disgorgement 0.28–0.60 (Terra-Gen 7.3) ⇒ deters only if P(proof) ≥ 63–78% | FERC orders + Becker | Med (illustration) | Main or backup |
| D5 | Targeting can backfire; fixed budgets dilute | uniform 0.71 vs conditional 1.83; 1.72 → 13.78 for 5 → 50 owners | policy validation | **Low**: n = 5 is 0 without 7 April; mechanism is the 1/n expected fine | Backup, reworded |
| X1 | Retrospective classifier AUCs | 0.941 / 0.970 | policy validation | **Low**: features generated the labels | Cut |

---

## 2. Storyline

### 2.1 What is wrong with the current one

1. **It opens defensively.**
   - The deck's fifth slide is "What do the data actually establish?", a table of what each source *does not* show.
   - The report's introduction spends its second paragraph on what the losses are *not*.
   - Neither answers the whiteboard's own question in green ink: *"Why is this even important? ISO loses money / other generators → we pay for it."*
2. **There is no running example.** Each section uses its own: Anchor / Vortex, a 100 MW line, q = L = 10, a synthetic 168-hour week, a 24-hour storage case, a scalar Gaussian. The audience never sees one system move through the whole argument. The surveillance manuscript (`docs/main (4).pdf`) did this well: a Rockaway hook and a 40 MW running example. The final version dropped it.
3. **The "game without a monitor" is missing.**
   - Whiteboard items 2.1 and 3 ("social optimum / legal equilibrium / illegal equilibrium", "profit vs number of players violating", "frequency of violation", "% of violators") all have results in the repo (G1–G5).
   - The report reduces them to one cryptic table with sign conventions that look contradictory (−42.91 vs +72.94), and the deck puts them in the appendix.
4. **The two halves are presented as unrelated.** The report states that the operating and reporting models are "complementary, not numerically interchangeable". Experiment 63 runs the reporting monitor on the operating game's own five-farm trajectories, so the two models *are* connected.
5. **Claims and caveats have equal weight.** Every result arrives wrapped in two or three qualifications. The audience cannot tell which are the three things to remember.
6. **The conclusion is generic.** The deck's slide 27 lists "Economic incentives / Statistical identification / Enforcement with limited resources" with no numbers and no recommendation.

### 2.2 The message in one sentence

> *At a shared connection the scarce asset is the line, and an operator can quietly take it back from its reserve commitments. A monitor should look where that pays, weighting every discrepancy by its value. Detection then tells it whom to audit, and the fine has to be set for the quiet violator, not the blatant one.*

Short version for the title slide: **"Detect the gain, not the error."**

Suggested titles:
- *Who gets the last megawatt? Detecting and deterring strategic use of shared wind–storage connections*
- *Detect the gain, not the error: monitoring wind and storage behind a shared connection*

The current title, "Strategic compliance in shared-connection wind and storage systems", is accurate but flat, and "strategic compliance" is ambiguous.

### 2.3 The arc, mapped to the whiteboard plan

| Whiteboard | Act | Question it answers | Evidence |
|---|---|---|---|
| 0, 1 | **Hook and stakes** | Why should anyone care? | Terra-Gen (wind + BESS, price-conditional, "CAISO was watching"); Arlington/McCoy (line headroom taken from the battery's reserve); EnergyAustralia (market check blind). Who pays: replacement reserves, CAISO customers (disgorgement goes to them), peer generators (G4). FERC FY2026 now has a battery section. |
| 1.1, 2 | **Setting** | What is shared and what is promised? | One wind farm, one battery, one line. Worked example with three limits. Three ways to break a promise: use the headroom, drain the battery, misreport. |
| 2.1 | **The temptation, measured** | How much is breaking the promise worth? | E1–E3 on 60 ERCOT days; E4 the certain-charge sweep. |
| 3, 4 | **The game without a monitor** | What do selfish owners do when they share the line? | G1 waterfall; G2 decentralization vs violation; G3 no crowding-out; G4 peers pay; G5 most owners violate. E6 control rights as a one-slide aside. |
| 3 → 5 | **From operations to reports** | Why does the monitor need independent evidence? | R1 pro-rata toy (and EirGrid uses pro-rata); R2 38% of owner-hours profitable; R3 EnergyAustralia check. |
| 5, 6 | **The monitor: detection** | What can it detect, and how? | S1 theorem with geometry; S2 + S3 "check the right thing"; S4 real inputs; S5–S6 blind spots (missed hours, aggregate meters). |
| 7 | **The monitor: enforcement** | What can it guarantee on a budget? | D1 detection alone doesn't deter; D2 the quiet violator; D3 audit the alarms; D4 real penalties; D5 (backup) targeting under strategic response. |
| 8, 9 | **What to do, and what's next** | So what? | Five recommendations (§3, slide 19); limits on one slide; three next steps. |

### 2.4 Simplest and most advanced settings

**Simplest settings.** Use both, one per half.

1. **Operating toy** (`unified/FORMULATION_v0.md` §8.3, checked in `unified/checks/examples.py`):
   - One battery over two hours: 5 MW, 4 MWh stored, a 2 MW upward reserve for one hour.
   - Prices are $100 now and $20 later; wear is $10/MWh.
   - Compliant play discharges 2 MWh; breaking the floor discharges 3 MWh.
   - The gain is **$70**: +$100 now, −$10 wear, −$20 to recharge. It is $87 with 92% efficiency.
   - It fits on one slide and makes "the reserve has an opportunity cost" concrete.
2. **Reporting toy** (report eq. 8):
   - Two farms each claim 10 MW on a 15 MW line, so each is cut to 7.5 MW.
   - Claiming 15 MW raises the farm's share to 9 MW, which is worth $60 at $40/MWh.
   - With a 25 MW line there is no gain.
   - It makes "gains only exist when the line binds" concrete, and it is the origin of the weights c_t.

**Most advanced settings.** These are layered rather than one solved game; say so once, plainly.

1. **Operating side:** the five-owner shared-line game on 60 ERCOT days under four allocation rules, with certified equilibria (`unified/` E1–E8). The policy-validation game adds 5–50 owners and audit allocation.
2. **Monitor side:** the observability frontier for a general observation map H (Theorem 1), the exact-payoff certificate, the strategic two-tail union and the budget LP. Experiment 63 applies them to the same five Anchor farms.

---

## 3. Slide deck: proposed structure

Twenty main slides plus backup, for roughly 25 minutes. The title of each slide is its claim, which keeps the assertion-evidence style the current deck already uses well. Drop the blue "takeaway" line where it repeats the title. Keep **one** number per slide in large type.

| # | Title (claim) | Visual | The number | Notes / source |
|---|---|---|---|---|
| 1 | *Detect the gain, not the error* (subtitle: monitoring shared wind–storage connections) | aerial photo or map of a co-located site | — | Add names, affiliation and course. The Workshop 1 report in the repo lists MIT 6.974. |
| 2 | A wind farm and its battery skipped regulation-down only when prices were high | timeline of the Terra-Gen case + one email quote | 262 h; $681k gain; $4.95M penalty | 195 FERC ¶ 61,016. Quote: "CAISO was carefully watching our battery." |
| 3 | Shared connections create three ways to break a promise | three columns: Arlington/McCoy (line headroom), Vista/Sonoran (state of charge reports), EnergyAustralia (offers the battery could not deliver) | 3,835 five-minute intervals at Arlington | Each case maps to one later section. Close with who pays: CAISO customers receive the disgorgement; peers and consumers pay for replacement. |
| 4 | One line, three limits | schematic: wind, battery, POI meter, line limit, reserve headroom | 20 MW battery, 35 MW wind, 40 MW line → only **5 MW** of reserve is deliverable | Synthesis worked example 1. Reuse this schematic throughout and highlight the part each act uses. |
| 5 | Three questions | text | — | When does it pay? What can a monitor see? What can it enforce on a budget? |
| 6 | Breaking reserve obligations would add $3–6k per site-day | bar chart (current `gain`) | **$3,195 / $5,652** | Anchor / Vortex, 60 ERCOT days. Footnote once: "modeled with 2025 inputs; no claim about these sites". |
| 7 | Three quarters of it is line headroom, and it shrinks fourfold when the line is free | capacity chart + flat-price note | **75–81%** | E2, E3 |
| 8 | A charge that is certain fixes it, but certainty needs a monitor | shortfall vs fee curve | 174 → 45 MW·h/day at $25 | E4. **Bridge slide**: an automatic charge assumes the breach is seen. |
| 9 | When owners share the line, the planner loses little to selfishness, but more to violations | waterfall: no limit → shared line → reserve → planner → legal equilibrium → illegal | −$8,015, −$3,656, −$180, +$604 | G1, G2. Five Anchor farms, 60 days. |
| 10 | Violations don't crowd each other out, and peers pay | line: total gain vs number of violators; inset focal +$90 / peers −$133 | $125 → $597/day | G3, G4, G5 (68% of owners violate when nothing is charged). |
| 11 | Overclaiming pays only when the line is congested | the 10/10/15 toy + c_t formula | +$60 | R1. Pro-rata is real: EirGrid's Wind Dispatch Tool. |
| 12 | On real inputs, 38% of owner-hours reward overstatement, and the market's own check sees none of it | heat strip of c_t over 20 days + the EnergyAustralia replay row | 906 / 2,400 | R2, R3 |
| 13 | The monitor sees a noisy discrepancy and must choose a test | v = δ − e diagram; error ellipse | — | State the assumptions here once, in plain words. |
| 14 | Weight each discrepancy by what it is worth | geometry figure (ellipse + gain line) + E* = 2.49 σ_c | **2.49 σ_c** | S1. Say that this is the classical Neyman–Pearson test; the novelty is where the weights come from. |
| 15 | Checking everything lets through more than checking the right thing | bars: aligned 1×, per-hour ≥ 2.5×, omnibus 2.9×, weekly total 4.8× | **2.9×** (grows as T^¼) | S2, S3. Add: exact payoff 1.40×; real inputs −26%. |
| 16 | Better meters can't fix a blind spot | left: missed-hour floor; right: aggregate vs generator meter | invisible 70.27; 45.4 → 27.5 | S5, S6. Cite FERC FY2026: offers must be feasible "regardless of the conditions at the co-located generation". |
| 17 | Detection alone barely deters; the quiet violator sets the fine | fine curve with the binding point | **3.47 σ_c at 13% alarm** | D1, D2; Anchor ≈ $1,669 per day-window |
| 18 | Audit the alarms, if the fine is high enough | LP bars (conditional in blue, uniform in gray) | **5% vs 63%** | D3. Below the threshold, add random audits. |
| 19 | What a regulator can do | five numbered recommendations | — | (1) Weight screens by congestion and price. (2) Meter generator and battery separately at co-located sites. (3) Audit alarms plus a small random rate. (4) Size fines for the quiet violator; settled penalties of 0.3–0.6× the gain need ≥ 63–78% odds of proof. (5) Charge for offsetting reports and screen zero-gain hours. |
| 20 | Limits and next steps | three items each side | — | Gaussian, known-covariance reference; HSL as truth; no joint dynamic equilibrium. Next: report-dependent dispatch, calibrated reference error, joint measurement and audit design. |

Backup slides:
- the full case table
- data register
- control and liability (E6)
- participation (E5)
- Proposition 1 conditions and proof sketch
- cone constraint
- mixed-sign masking (S7)
- experiment 55
- targeting and scale (D5, with the April 7 caveat)
- LP formulation
- hard budget and commitment
- reproducibility

Cut the current slides 5 ("What do the data actually establish?") and 16 (Wallgrove), or move them to backup. Wallgrove belongs in the deck only if its 0.75 MWh error is used as a realistic σ for the reference.

---

## 4. Report: proposed structure

Target 14–16 pages of main text plus appendices. Today it is 22 pages of main text, and much of that is caveats.

1. **Introduction (1.5 pp).**
   - Terra-Gen hook; who pays; three questions.
   - Three contributions stated positively (draft below).
   - A one-paragraph preview of the findings with numbers.
   - A single "Scope" paragraph that replaces the scattered disclaimers.
2. **Shared connections and how obligations are broken (2 pp).**
   - Physical model (eqs. 1–5) and the three-limit worked example.
   - Obligations table (keep).
   - Five cases condensed into one table mapping case → mechanism → section.
   - Short data table.
3. **Incentives without a monitor (3 pp).**
   - 3.1 Integrated benchmark (E1–E3).
   - 3.2 Participation and control (E5–E6, half a page).
   - 3.3 Five owners on one line (G1–G5): the waterfall replaces Table 8.
   - 3.4 A certain charge works (E4).
4. **Reports and what the monitor sees (1.5 pp).** Pro-rata allocation, gain weights, real-input frequency (R2), the consistency-check gap (R3).
5. **Detecting the gain (3 pp).**
   - Prop. 1, the omnibus and practical screens, exact payoff.
   - The five-farm application (exp 63).
   - Blind spots.
6. **Deterring with limited audits (2.5 pp).**
   - Proof inequality, the quiet violator, the LP, real penalties.
   - Targeting under strategic response.
   - Hard budgets and commitment (short).
7. **Implications and limitations (1 p).**
- **Appendices:**
  - A: proofs and technical conditions (with the fixes in §5)
  - B: calibration table for every experiment family (see §6, R4)
  - C: evidence and data register
  - D: reproducibility and checkpoints

**Draft abstract (≈170 words, plain register).**

> Wind farms and batteries increasingly share one grid connection. When the line is full, every megawatt held free for reserves is a megawatt of energy not sold, and an operator can quietly take it back: by using the headroom, by running the battery below the charge it promised to hold, or by overstating what it can deliver. With sixty days of 2025 ERCOT prices and availability for two Texas wind–storage sites, relaxing these obligations would add $3,200–5,700 per site-day, three quarters of it from line headroom, and roughly a quarter as much when the line does not bind. Because these gains arise only in congested hours, they tell a monitor where to look. A screen that weights each discrepancy by its marginal value is minimax-optimal under Gaussian verification error. It lets through 2.9 times less gain than an omnibus test in a synthetic week, and a quarter less on April 2025 inputs for Anchor's five wind farms. Detection alone deters little: the violation that sets the required fine has a 13% alarm probability. Auditing only alarms deters fully at about 5% expected coverage once the fine exceeds 3.5 times the gain uncertainty. Metering the wind farm and battery only together makes reallocation between them invisible to any test.

**Draft contribution paragraph (honest and confident).**

> The statistical tools are standard. The aligned screen is the Neyman–Pearson test against the least favourable alternative, as in Avenhaus and Canty's data verification. Identifiability is classical estimability, as in the false-data-injection literature (Liu, Ning and Reiter). The T^¼ penalty of omnibus testing is Ingster's detection boundary. What we add is the link from physical and market rules to these tools. The weights come from how a shared connection allocates capacity. That turns a detection frontier into dollars, identifies the hours that matter, shows which meter a co-located site needs, and sets the fine and audit rate a regulator must commit to.

---

## 5. Must-fix list: correctness

Sources: **C** = Codex independent review, **R3** = your external reviewer, **A** = repo agents, **F** = fact check, **M** = my own check. I verified every item marked C, R3 or A myself, or it was confirmed by two sources.

### Math and statements

| Where | Issue | Fix | Src |
|---|---|---|---|
| eq. (5) | Wind-only charging is not reflected in Q⁻ | Add g_t inside the min, or say Q⁻ assumes grid charging. No effect when K^imp = 0. | R3, C |
| eq. (1) vs l.91 | c_t d_t = 0 imposed unconditionally, then called optional | Say which experiments impose it | C |
| eq. (2) | s_min ≤ s_t ≤ s_max has no index range, so the final stock s_{T+1} is unbounded | Write "for t = 1, …, T+1" | C, M |
| §3.4 example | "−5 against the best pre-award choice" | Add "among these choices" | C |
| §4.2 | Offer example | State that each offered MW clears, v is fixed, and a, f are per interval | C |
| §4.3 eq. (7) | Units of m, t, f are inconsistent ("per MW per interval" vs $/MW/h) | Put all three in $/MW for the same interval | R3, C |
| Prop. 1 | Hypotheses incomplete | State 0 < α < q̄ < 1, Σ ≻ 0, c ≥ 0. Add two proof lines: δ* ∈ D implies τ ≤ δ̄ on supp c, hence δ^τ ∈ D₀; and c^⊤δ* > max over D₀ of c^⊤δ, hence δ* is a violation. Note Σc ≥ 0 is sufficient, not necessary. | R3, C, A |
| §6.1 | "Almost certain at least one flag" | 1 − 0.95¹⁸⁰ = 99.99% (independent windows); 9 is the expectation | C, M |
| §6.3 | 1,164.62–1,407.49 vs aligned 1,407.48 looks contradictory | Interval is outward-rounded from 1,407.4818. Print [1,164.6, 1,407.5] or state the convention. | R3, C |
| §6.3 | "Reduces the frontier from 2.292 to 1.492" | Write "the aligned screen allows 2.292; the cone-aligned minimax value is 1.492 (normalized units; experiments 04/15)" | R3, A |
| §6.4 | 1.214 without ε | ε = 0.6 (multipliers 1.15–1.60); bound 1.60 one-sided, 2.56 two-sided; observed 1.214 | R3, A |
| §6.4 | "Multiplicative relative-error conditions" | Write the inequalities: c/k ≤ ĉ ≤ kc with k = 1 + ε, Σ ≥ 0 entrywise | C |
| §6.5 | 39.4% | **39.5%** from unrounded 45.3976 → 27.4866 | C |
| §6.5 | Pseudoinverse "+" and "(M)₊" formatting | Typeset (M)₊·KL/(q+L)² and A^† to avoid misreading as a sum | R3 |
| §6.5 | Experiment 55 placed next to the 35 MWh case | Different battery (30 MWh / 3 MW); omnibus screens; one unit SD across MW and MWh channels; unmerged PR #2. Label it or move it to an appendix. | A |
| §7.1 | Operator audit burden is in eq. (6) but assumed away in §7.1 | Set it to zero in both places, or carry it into G | C |
| §7.1–7.2 | Gain from truth vs gain above best compliance conflated when τ > 0 | Use two symbols; the sanction should recover only the excess | C |
| §7.2 | θ* = 1/Λ₀ − 1 | Requires p_A ≥ p_N, so that Λ is monotone | C |
| §7.2 | "The opposite inequality" for finiteness | "(1+θ)p_A ≥ 1"; the equality case is also finite | R3, C |
| §7.3 | "Fixed sanction S_j(a)" | "Exogenous sanction schedule; Table 10 uses S(a) = G(a) + f₀" | R3, C |
| §7.5 | Hard budget and no-commitment claims | State the signal-support assumption (violations' signals are absolutely continuous with respect to compliant ones) and the public, depleting budget | C |
| §7.5 eq. (16) | V does not name the policy, and the text never says what happens after a proven violation | Write V^𝒫_{n,m}(z). Say whether proof ends the game (if it does, continuation is zero). If audit costs differ by window, the budget state is money remaining, b′ = b − k_t A_t. | C, M |
| App. B | s_min missing | B_i = s_min + hH_i/η_d; the archive uses s_min = 0 | R3, C, A |
| Notation | Heavy overloading (c, m, t, p, S, V, B, D, H, L, θ, z) | Rename: κ for compensation, 𝒪 for the observation matrix, n_audit for remaining audits. Keep S for sanction; the manuscript uses S for rival claims, so align the two. | R3, C, A |

### Numbers, labels and facts

| Where | Issue | Fix | Src |
|---|---|---|---|
| Table 8 | −42.91 "fleet" and +72.94 "fleet operating margin" look contradictory | The net includes the hypothetical $100/MWh overflow fee, which rose $115.86/day; margin excludes it. Add that line. Say the SOC-floor and learning rows use the **20-day** 11–30 April sample. Label the direction of each difference. Better: replace the table with the waterfall (G1). | R3, A, C |
| §4.4 | 156.95 MW vs 0.6 × 262.9 = 157.74 | 156.95 = 0.6 × 261.586, the sum of the five farms' 99.5th-percentile HSL proxies. Print both. | R3, A, C |
| §2.4 | FERC 3,936 / 69 / 22 called "archived FY2025–26 reports" | These are **electric-only** surveillance counts, FY2025 + FY2026 summed (1,920 + 2,016; 36 + 33; 10 + 12) | F, A |
| Table 2 | Terra-Gen described only as "regulation-down/AGC conduct" | Mojave 89/90 are wind farms with batteries (hybrid; Mojave 90 converted to co-located in Nov 2020). It is the lead case. | F, M |
| §2.1 | Facility framing in CAISO terms | Add ERCOT's "Self-Limiting Facility": one Resource Entity and one QSE, summed HSL within the limit. Consequence: HSL already contains the operator's internal split, so it is a partly endogenous "truth". | F |
| §2.1 | "Anchor's agreements place projects at Aspire Station" | Anchor BESS is at Aspire 345 kV, but Anchor Wind II taps the Latimer–Romney line | F |
| Table 1 | Vortex battery 121.8 MW | Sources disagree (ERCOT queue 121.83; EIA-860M aggregators 120 / 190; Enel 136.5 / 204.6). Name the vintage. Anchor 108.6 MWh and the 70 MW POI rating could not be verified externally. | F |
| §2.3 | MASS v7 | The 2023–24 events fall under MASS v8.x (v8.0 from 9 Oct 2023; v8.2 from 3 Jun 2024), which also uses 50 ms sampling | F |
| §2.2 | "German investigation found no abuse" | "Found no evidence of abusive withholding by the five largest generators; market-manipulation review still preliminary" (Bundeskartellamt/BNetzA, 21 Oct 2025). Add the citation. | F, R3 |
| Table 3 | "65 dispatch-engine cases" | Not found in the repo. Verify or remove. | A |
| Table 3 | Wallgrove 2021–23 | 208,795 samples at 98.1% ≈ 739 days. Give the exact span. | R3 |
| §2.4 | EnergyAustralia | The AER release does not name the batteries; the names come from a company spokesperson in the press. Add how the breaches surfaced (AEMO data request after the Feb 2024 storms) and that the money was repaid. | F, R3 |
| §2.2 | Ofgem Beatrice cited to a "project case ledger" | Use the Ofgem page (£33.14M, 28 May 2024) | F |
| §2.1, Fig. 6 | 10th/90th percentiles | No committed file contains them; they come only from a re-run of `fundamental_games/run.py`. Commit the output. | A |
| §7.2 | Union fines "3,036 → 4,048" if quoted later | Restricted-support union vs strategic union; the single-tail fine is ≈ 2,185 in the same units | A, M |
| §7.4 | AUC 0.941 / 0.970 | Partly circular (features generated the labels). Drop, or keep only the prospective 0.73 / 0.69. | A |
| Bib. | Typography | "195 FERC ¶ 61,019", "¶ 61,016" | R3 |
| App. C | Checkpoints | Add `wargame` 91471ed (exp 63) and operating `c534b3c` / `e98a794` (unified v1, E1–E8) if those results are used. The `nico` branch no longer points to f7b934a; cite hashes, not branch names. | A |

---

## 6. Gaps and risks (beyond typos)

- **R1. Reproducibility of the headline split.**
  - `core_game_reassessment/` contains only `REPORT.md` and `summary.csv`; the code stayed in chat attachments. The 75–81% line-only split cannot be recomputed from the repo.
  - The all-three gain, the percentiles and participation *do* reproduce via `fundamental_games/run.py`. One agent re-ran it, and Codex re-ran the base calculations.
  - **Necessary:** commit the code that produces each scenario row, or present E2 as an archived result.
- **R2. Provenance.**
  - `unified/independent_research/README.md` states that this directory "preserves the ChatGPT independent research". Many operating-game numbers come from there.
  - Check what the course expects you to disclose about AI-assisted analysis, and say it once in the reproducibility appendix.
  - Saying it plainly is safer, and it removes the need for "archived" and "supplied" all over the text.
- **R3. The policed obligation is not the profitable one.**
  - In every multi-owner and audit experiment of the operating repo (`strategic.py`: SOC lower bound `B if legal else 0`; K pre-deducts reserve headroom), only the energy floor can be broken. That channel is 6–8% of the integrated gain.
  - There are two ways out. (a) Frame the reporting model (exp 63) as the monitor for the *line* channel. Overclaiming under pro-rata *is* a way to grab line capacity, and the five-farm audits then cover the energy-floor channel. (b) Run one policy-validation variant where reserve headroom on the line can be breached.
  - (a) is enough for the deadline if stated explicitly.
- **R4. Calibrations differ silently.**

  | | Integrated facility | Five-owner / audit experiments |
  |---|---|---|
  | Battery size | EIA-860 | 0.29 × nameplate, 1.5 h |
  | Round-trip efficiency | 90% | 85% |
  | Reserve duration | 0.5 h | 1 h |
  | Line limit | 157.74 MW | 156.95 MW |
  | Deficiency metric | award minus capability | η × SOC gap |
  | Sample | 60 days | some rows 20 days |

  Put this table in an appendix. Without it a careful reader will find "inconsistencies" that are really different designs.
- **R5. Fragile results.**
  - D5 rests on 13 days. At n = 5 the value is 0 without 7 April; the trend survives (0 → 1.74 → 8.40 → 11.89).
  - The "dilution" mechanism is that the expected fine per owner falls as 1/n under a fixed budget. Say that; it is Becker, and it is intuitive.
  - The targeting loss comes from a threshold in expected fine (0.15 × 400 vs 0.2 × 400 around the marginal gain), with near-arbitrary training picks.
  - Deficiency indices use different tie-breaking across scripts (78.00 vs 50.96 at zero charge), so they are not comparable across experiments.
- **R6. Stale and new material.**
  - The report's surveillance checkpoint (b07dd7f) predates exp 63.
  - `FORMULATION_v1` and E1–E8 are in none of the five cited operating checkpoints.
  - `unified/README.md` still says E1–E8 "Not started".
  - The certified exact advantage changed from about 1.006 to 1.40 within minutes on 7 Dec (8816493 → 8f34419). Make sure no older figure survives in the deck.
- **R7. Tests.**
  - Operating repo: `pytest -q` collects nothing because two cvxpy imports abort collection. Ignoring those two files, 7 tests pass. The `Clean Start` tests pass (78) only from their own folder.
  - `wargame`: only the 3 known figure-build failures.
  - If the report claims reproducibility, fix the collection errors (skip when cvxpy is missing).

---

## 7. Writing: removing the AI feel

Counts in `report.tex` main text: "not" 128; "is not" 37; "not a" 15; "conditional" 22; "benchmark" 22; "synthetic" 15; "archived" 14; "supplied" 7; "stipulated" 6. Sentences containing a negation: 113 of 357 (32%). In `slides.py`: "not" 57, "conditional" 17.

**Patterns, with examples from the current text:**

1. **The reflexive disclaimer at the end of a sentence or caption.** Examples:
   - "These are conditional operating opportunities under perfect foresight, not actual revenues from violating."
   - "This validates physical reconstruction, not violation-detection accuracy."
   - "These are benchmark cost comparisons, not realistic statutory fines or observed investigation rates."

   Rule: state scope **once**, in a short Scope paragraph and in the first results figure. After that, trust the reader.
2. **The "X, not Y" cadence** in takeaways. Examples:
   - "Conditional gains, not observed illicit earnings."
   - "A solved restricted policy problem, not a calibrated real-market sanction."

   Eleven of the 24 slide takeaways are phrased as a negation, and four have the exact "X, not Y" shape.
3. **Talking about the documents instead of the world.**
   - "The analysis consolidates the two supplied research manuscripts and the archived experiments"
   - "as compiled in the project"
   - "Source: synthesis Fig. 7"
   - "the manuscript's strategic-union benchmark"

   Readers should not know there was a "synthesis".
4. **Anonymous byline.** "Wind Shared Line research project" on both documents. Put names on.
5. **Announcing value instead of showing it.**
   - "The value of this work lies in connecting those layers…"
   - "Four extensions follow naturally, without expanding the current project indiscriminately."
   - "These are open research questions, not missing claims to be filled with synthetic numbers."
6. **Qualifier stacks.**
   - "Under a conditional Gaussian verification model, a gain-aligned test has a sharp minimax evasion frontier when the least-favorable deviation is feasible."

   Better: "If verification errors are Gaussian, the best screen weights each discrepancy by its value, and we can say exactly how much gain any screen must let through."
7. **Identical slide anatomy.** Kicker, title, rule, body, blue takeaway, gray source, on all 38 slides. Vary layouts by act, and drop the takeaway when the title already says it.
8. **Jargon where a plain word works.**
   - "stipulated" → "assumed"
   - "comparator" → "baseline"
   - "incidence" → "who pays"
   - "evasion value" → "gain a screen lets through"
   - "the omnibus" → "a check-everything test"

**Before → after, from the current text:**

- *Before (§4.1):* "Relaxing the line reservation alone produces 75% (Anchor) and 81% (Vortex) as much gain as jointly relaxing all three in this scenario; it does not explain those percentages of actual misconduct."
  *After:* "Most of the gain comes from the line. Freeing the reserved headroom alone delivers 75% of the total at Anchor and 81% at Vortex."
- *Before (§6.2):* "The interpretation is simple: a MW discrepancy matters in proportion to its marginal economic gain, and σ_c is measurement uncertainty in gain units."
  This is good. Keep it, and lead the section with it.
- *Before (Fig. 3 caption):* "Held-out daily-end SOC reconstruction (MWh). Source: upload validation, synthesis Fig. 4. The comparison does not establish violation-detection accuracy."
  *After:* "Calibrating the energy balance on 2022 data cuts the end-of-day SOC error on 2023 days from 3.6 to 1.2 MWh."
- *Before (slide 24 takeaway):* "A solved restricted policy problem, not a calibrated real-market sanction."
  *After:* drop it. The title "Audit the alarms, if the fine is high enough" carries the slide.
- *Before (conclusion):* "The evidence supports the physical and institutional relevance of shared capacity, reporting and reserve commitments. It does not establish actual strategic prevalence…"
  *After:* "Shared connections give operators a real reason to break reserve promises, mostly in congested hours. A monitor that weights by value, meters components and audits alarms can deter it cheaply, provided the fine is sized for the quiet violator."

---

## 8. Design: slides and figures

1. **Title slide:** add names, affiliation, course and date. One strong image: an aerial view of a co-located site or a map of the Texas sites.
2. **One schematic, reused.** Wind, battery, POI meter, line limit, the reserve headroom band and the monitor's meters. Highlight the relevant part in each act. It replaces the generic box diagram (slide 2), the 100 MW bars (slide 3) and the timing boxes (slide 22).
3. **Broken figures:**
   - Clipped y-axis labels in report Fig. 3 / slide 16 ("…daily-end SOC error (M") and Fig. 13 / slide 24 ("…under compliance (%").
   - Unreadable PDF crops in slides 32, 34, 35 and 36 and report Figs 6 and 15–18: tiny serif text in a different style. Re-plot from data.
   - The exact-payoff chart (Fig. 10 / slide 19) is mostly empty axis, and the omnibus value is a sliver. Use a dot-and-interval plot starting near 1,000, with labels.
   - The scale chart (slide 25) is too small to read.
   - Several equation images are low-resolution or tiny (e.g. slide 26).
4. **Colour semantics:** blue = proposed or aligned, gray = baseline, rust = shortfall or violation. In the current LP chart the proposed conditional policy is gray and the uniform baseline is blue. Invert it.
5. **The liability chart** hides the main effect. Add award bars: battery-only liability cuts the award from 585 to 401 MW·h/day.
6. **Tables as main visuals** (cases, five-owner results, weight table) should become pictures: case → mechanism icons, a waterfall, a two-row dot plot.
7. **One number per slide** in large type. Today slides 19, 20 and 25 carry four to eight numbers each.
8. **Consistency:** all plots in one style (same font, palette and axis treatment). Mixing matplotlib re-plots with manuscript crops looks pasted together.
9. **Backup:** the interactive page `docs/interactive-wargame.html` (and the new interactive presentation in `wargame` @afdb01f) makes good Q&A material for the fine and power curves.

---

## 9. Enhancements, ranked by value for effort

| # | Enhancement | Value | Effort | Status |
|---|---|---|---|---|
| 1 | Feature exp 63 (five Anchor farms, real inputs) and E1/E4 (waterfall, equilibria) | Very high: closes the storyline gap and gives the running example | Low: results exist | To do (text and figures) |
| 2 | Compare against the screens monitors actually use (weekly total, per-hour threshold) | High: turns "omnibus is worse" from a straw man into a practical point | Low | **Done**: `final-documents/assessment_support/practical_screens.py` (canonical week: total 4.84×, per-hour ≥ 2.51×, uncorrected per-hour flags honest operators 99% of weeks) |
| 3 | Lead with Terra-Gen and Arlington; cite the FERC FY2026 battery guidance | High | Low | Facts verified (FERC orders read) |
| 4 | Certain-charge bridge slide (fee sweep) | High (natural transition to the monitor) | Low | Numbers in core REPORT |
| 5 | Settled penalties vs what deterrence needs (θ = penalty / disgorgement ⇒ breakeven P(proof) = 1/(1+θ): Arlington 78%, Rockaway 77%, Sonoran 71%, Vista 63%, Terra-Gen 12%) | Medium–high, memorable | Low | Computed; caveat: settlements also impose monitoring and reputational costs |
| 6 | State how R3 is handled (report channel = line grab; audits = energy floor), or run one line-headroom audit variant | High for credibility | Low (framing) / Medium (run) | To do |
| 7 | Commit the core-reassessment code and the percentile outputs | Necessary for the headline | Medium | To do |
| 8 | Use Wallgrove's 0.75 MWh interval error as a realistic σ to express one frontier in dollars | Medium (gives Wallgrove a purpose) | Low | Optional |
| 9 | Replace Table 8 with the waterfall + "number of violators" figure | High | Low | Data in `e1_planners_stdout.txt`, `e4_equilibria_stdout.txt`, followup |

---

## 10. Positioning and literature

Codex and the fact check reached the same conclusion independently: **Proposition 1 is a corollary of classical Gaussian testing geometry** (Neyman–Pearson at the least-favourable pair). It has the same form as the minimum detectable diversion in Avenhaus and Canty's data verification. Say so. It makes the paper stronger, not weaker, because the contribution is the link from physical rules to weights, money and meters.

**Must-cites to add** (each confirmed to exist with these details):
- Avenhaus & Canty (1996), *Compliance Quantified*, CUP, doi:10.1017/CBO9780511526510.
- Liu, Ning & Reiter (2011), ACM TISSEC 14(1), doi:10.1145/1952982.1952995 (the analogue of undetectable attacks for c ∈ range(H^⊤)).
- Ingster & Suslina (2003), LNS 169, doi:10.1007/978-0-387-21580-8 (the T^¼ boundary).
- Macho-Stadler & Pérez-Castrillo (2002), "Auditing with signals", Economica 69(273), doi:10.1111/1468-0335.00268 (audits after alarms).
- Kane & Ault (2014), Energy Policy 72, doi:10.1016/j.enpol.2014.04.010, and the EirGrid Wind Dispatch Tool (pro-rata curtailment in practice).
- Gorman et al. (2022), Energy Economics 107, doi:10.1016/j.eneco.2022.105832 (co-location economics).
- CAISO DMM (28 Oct 2026), *2025 Special Report on Battery Storage*.
- FERC *2026 Report on Enforcement* (battery section).

**Optional:**
- Blocki et al. (2013), "Audit games"
- Mookherjee & Png (1989)
- Khalil (1997), "Auditing without commitment"
- Kosut et al. (2011)
- Ma, Zheng, Qi & Xu (2025), arXiv:2501.13324 (CAISO storage withholding)

**Existing bibliography:** all academic entries are correct. Shan et al. (2015) is about false attestation of *flexible demand*, so cite it as adjacent work, not as prior work on co-located generation.

---

## Appendix: what was checked and how

- **Read in full:** `report.tex`, `slides.py`, `figs.py`, the README, both rendered PDFs (all 38 slides and 27 pages), the five whiteboard photos, `extra_references.md`, the earlier deck *Budget-Constrained Monitor Design…*, `docs/main (2).pdf` (synthesis), `docs/main (4).pdf` (surveillance manuscript, byte-identical to `wargame` 1336463), `toy-simulations.pdf`.
- **Recomputed independently (main thread):**
  - 2.486; 7.141 (λ = 51.00, 168 dof); 2.872 and 2.549; σ_c = 629.33.
  - Fine 3.4716 at μ = 0.5372 (β = 13.40%); 6.4326 at α = 0.025.
  - 1 − 0.95¹⁸⁰ = 0.99990.
  - Union fines in money: 3,036 and 4,048; single-tail 2,185.
  - T^¼ ratios: 1.9× (24 h), 2.9× (168 h), 4.0× (720 h).
  - The eq. (9) slopes and the 10/10/15 example.
  - Proposition 1 proof steps.
  - Practical-screen comparison (new).
  - Penalty ratios.
- **Read from source:** `core_game_reassessment/summary.csv` and REPORT @4868e02; `coordination_information/summary.csv` @2c542f3; `policy_summary.csv` and `strategic.py` @9a635f0; `unified/results/e1_planners_stdout.txt`, `e4_equilibria_stdout.txt`; `wargame/docs/five-farm-application.md`, `five-farm-summary.json`, `core/canonical.py`.
- **Primary external sources read:** FERC settlement agreements for Terra-Gen (195 FERC ¶ 61,016) and Arlington et al. (188 FERC ¶ 61,117); the FERC 2026 Report on Enforcement (electric surveillance 2,016 / 33 / 12; battery section).
- **Delegated and cross-checked:**
  - Operating-repo audit: about 60 numbers, a re-run of `fundamental_games/run.py`, the timeline.
  - Surveillance-repo audit: experiments 15, 24, 50, 56–62 re-run at HEAD; 29–47 and 63 re-run on pinned upstream inputs; tests at three checkpoints.
  - External fact check: 9 claims, 15 references.
  - Codex independent math review: every equation in §§3–7 and Appendices A–B, Table 10 re-solved, exact-payoff and storage LPs re-run.
  - Where they overlapped, all four agreed with my own checks. Codex was used only as a second opinion.
  - Codex points I checked against `report.tex` and did not carry over, because the report already handles them:
    - Prop. 1 as a "conditional, oracle" result: already stated at lines 163 and 173.
    - Units of the deficiency metrics (MW·h vs MWh·h): already explained at line 110.
    - Table 1 durations: 1.52 h and 1.56 h are correct as printed.
- No repository files were modified. New files are this assessment and `assessment_support/practical_screens.py`.
