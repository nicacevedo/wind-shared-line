# Handoff to the main report agent (second local evidence gate, 9 December 2026)

## 0. What to do with this package, in order

1. **Report.** Use `report_inputs/candidate/report_candidate.tex` (and `appendix.tex` for the optional extended build), or apply the edits from `REPORT_EDITS.md`. Make the human choices H1–H5 there.
2. **Build.** Run `pdflatex` twice. Confirm 9 pages (8 body + references), that each of a–h starts on its own page, and that there are no "??" marks. If a page overflows, apply the tested contingency cut for that page (REPORT_EDITS.md §1).
3. **Archive.** Put the final PDF into the archive: `sh code/finalize_prototype_report.sh prototype/Wargame_Prototype_v2.zip <final.pdf> <final.tex> [<appendix.tex>] <Wargame_Prototype_final.zip>`. Submit that zip as the code deliverable.
4. **Slides.** Build them from `SLIDES_INPUTS.md` (12-slide plan, numbers with ledger IDs, figures, demo, Q&A), then rehearse with a timer to 12 minutes.
5. **Submit** (a person, by December 9). Do not claim any grade.

## 1. What this gate did

**Re-execution.** All Game 3 evidence was re-executed with B's engine at `59fbe09`:
- A logged copy (`fleet_logged.py`) equals the engine on all 167 arms / 13,100 episodes of B71–78.
- The 133 Game 3/B55 report numbers plus the extended-report Appendix C table were recomputed from seed-level reruns: 133 pass, 0 fail.

**Learning and adaptation:**
- **L1.** B72's horizons are prefixes of one learning path. Within one episode, belief violations fall from 73.83% to 10.54%, while violators keep underestimating audit risk (5.4% estimated vs 11.8% audited).
- **L2.** B77's post-switch effect is behavioral: −7.02 pp, and −$104/window, of which $96 is lower raw gain.

**Transfer and controls:**
- **L3 (prespecified).** D2 saves 19.9% in a new mixture but not for under-only reporters.
- **L4.** Truthful owners produce zero exposure; disruptions only reduce delivery; noise raises honest alarms.

**New verified insights:**
- **B71.** 94% of the audits' protection is deterrence, 6% recovery.
- **Stage benchmark.** The no-audit (+5, −5) report is weakly dominant (7,200 cases) and the unique stage equilibrium under nominal conditions.

**Prototype v2** (`prototype/Wargame_Prototype_v2.zip`, 1,368 files) adds:
- The B81–84 snapshot (reproduced byte for byte).
- `gate2/`: code, plan, outputs, logs, figures and ledger.
- Per-owner Game 3 action logs.
- A commented engine (syntax tree identical to the pinned engine).
- CLI argument validation.
- The report-candidate PDF in `report/`.
- A README with a table/figure crosswalk and metric definitions.

A fresh-unzip test passes every check (`verification_logs/gate_L/v2_test.log`).

**Report candidate.**
- 29 main-report edits plus 6 appendix edits.
- Builds at 9 pages with 0 overfull boxes and 0 undefined references.
- All 91 new numeric tokens are in the ledger (450 rows, 0 failures).

**Independent review.** Codex reviewed the edits; each point was verified by me before any change (20 applied, 2 clarified, 1 style choice left to the team).

## 2. Not done (and why)

- **No pdfTeX build.** pdfTeX is not installed. XeTeX is used as a conservative proxy (it never set fewer lines than pdfTeX on the canonical source; `verification_logs/gate_L/engine_line_compare.log`). Free space and cuts: `verification_logs/gate_L/page_fit.log`. Final build: H-step 2.
- **No slide deck built and no rehearsal.** The deck is a team product.
- **Workshop 1 written feedback not found.** Not invented; two wordings are offered (REPORT_EDITS H1).
- **No live DOI check of Intini & Waterson.** One-minute browser check (H3).
- **No new studies beyond the scope requested.** No alternative-allocation experiment, and no "fixed-share" redesign (that claim is unsupported and must not be used).
- **No commits, pushes, submissions or instructor contact.** Teammates' repositories are untouched: `wargame` HEAD `91471ed…`, colocated repo HEAD `e98a794…`, both with clean working trees.

## 3. Disagreements with earlier audits and corrections (including my own)

| Earlier statement | Finding | Evidence |
|---|---|---|
| Canonical: "three failing plotting tests requiring a dataset absent from a clean checkout" | Wrong cause. It is one test with three errors (two backend subtests plus the `make paper` step), caused by macOS `/var` → `/private/var`; it passes with TMPDIR set. Gate P was right | Gate P logs 24–25 |
| "Fixed-share design achieves 99% exposure reduction in every condition" | Not reproducible: nothing implements it in any local repo, branch or package. Also false for the alternative learner (87.6% per the earlier audit). B55 stays | ledger X-fixed-share-99 |
| 31.1% (rare-condition reduction) | 31.0% from unrounded values; 31.1% comes from rounded cells | R-g-B74-fig-holdout note |
| ChatGPT's truthful-control reconstruction (0.506%, 13.47%, 12,161.2 MWh) | Superseded by the engine-based L4: 0.462% / 0.416% nominal, 13.43% noise over the episode, 12,130.4 random derating | L4-* |
| Gate V number-coverage tool | Bug: it treated `\%` as a comment. Replaced by a count-based checker | `check_candidate_numbers.py` |
| Canonical appendix: B81–84 "not an independent rerun"; commands "not executed" | Now re-executed: 8 files byte-identical, 4 tests pass | `v2_test.log` |
| v1 archive `report/report.tex` described as "the final report" | It was an earlier draft (sha `feaf67c5…`). v2 ships the candidate; `finalize_prototype_report.sh` inserts the final PDF | build script |
| REPORT_PATCHES "December 8 discussion" | Not found in the local chat context; offered only as Option B pending team confirmation | REPORT_EDITS H1 |
| My first edit: "not a unique … equilibrium" | Wrong. It is unique under nominal conditions (iterated strict dominance), now proved by the checker | Codex #1; D-stage-unique-nominal |
| My first edit: seed-averaged audit rates worded as pooled; "exact prefixes"; "preregistered"; "equal honest-alarm rates"; "fixed reporters unaffected"; "class-dependent"; Q7 crediting D1 | Corrected (pooled 5.4/11.8 and 11.7/19.4; budget differs by design; "prespecified"; 0.49% vs 0.48%; alarm rate changes; population difference shown; D2 only) | `codex_review/RESPONSE.md` |
| My first L2 figure | Bug: the "D0 throughout" curve averaged in the L1 D2/H = 100 runs, so the pre-switch curves did not coincide. Fixed, with assertions; it now matches the L2 data exactly. No reported number was affected (the L2 numbers come from the experiment runner) | `make_gate_figures.py`; `v2_test.log` |

## 4. Disclosures

- **Post-hash script change.** After the L3/L4 plan hash was recorded, `run_gate_experiments.py` received a statistics-only fix: `mstat` returns NaN when no seed has a defined value. A first attempt had crashed before writing any output. Seeds, populations, designs, metrics and the decision rule did not change. A fresh rerun reproduces all six outputs byte for byte (`fresh_rerun_byte_compare.log`).
- **External access.** These steps were read-only:
  - An earlier `git fetch` of the repositories.
  - Gate V HTTP checks: the FERC page returned 403, the GitHub historical-fleet link 200.
  - Gate P's environment builds downloaded packages from PyPI.
- **Codex.** The Codex review sent this package's files (report text, code, outputs; no credentials) to OpenAI's model service, as the user requested.
- **No other network use.** No literature was fetched in this gate.
- **Paths and privacy.** Some logs contain absolute local paths, which include the macOS user name. No credentials or tokens were found or included.

## 5. Remaining human inputs (the only open items)

1. Workshop 1 guidance wording: Option A or B (H1).
2. Author line confirmation (H2).
3. DOI check (H3).
4. Final pdfLaTeX build and page check, then `finalize_prototype_report.sh`.
5. Slide deck, using SLIDES_INPUTS.md, and a timed rehearsal.
6. Submission of report, code and slides by 9 December. Presentation on 10 December.

## 6. Commits used (full hashes)

| Repo | Commit | Used for |
|---|---|---|
| A `alcohol-freeWhisky/colocated-wind-storage-wargame` | `2c542f3d733c2d76a79e57013b801dced9c2a47c` | Game 1, A tests and scripts |
| A | `e98a794ae22c13500390699804d2a2fae5731042` | Workshop 1 archive |
| B `subhamsaha1997/wargame` | `59fbe095119364b793e1398a83d5b1603a4d66af` | Game 3 fleet engine, B64–78 |
| B | `3460693dc81741f0129da4a4f4d7b0320a566549` | B55 |
| B | `eb7beeaf015ac673aab0f662ceb4ab32eb7376f4` | Game 2, B39/41/45 |
| B | `44ef53e7cd064afaa2d4df8e918896f50980455c` | B81–84 |
| C `nicacevedo/wind-shared-line` (private) | `a79cdc0bc044b29090ead992011eb876ade389fd` | course package |
| C | `fecbd3ec31b593fcaf59ae2e2dd07d94da683500` | final-gate package (parent repo HEAD) |
