# Report edits for the final report (recommended; the candidate fits 8 + 1 pages)

**Purpose.** These are the changes the main report agent should make to the canonical report (`report_inputs/canonical/report.tex`, sha256 `ffe8f39b…`, the source of the canonical `main.pdf`). Every new number is in `report_inputs/claim_ledger.csv` (450 rows, 0 failures). `verification_logs/gate_L/candidate_number_coverage.log` checks this: 91 new numeric tokens, 0 uncovered.

**Independent review.** Codex reviewed the edits; I verified each point myself and applied the valid ones (`verification_logs/codex_review/RESPONSE.md`).

**Ready-to-use result.** `report_inputs/candidate/` contains:
- `report_candidate.tex`: canonical report plus edits E1–E19.
- `appendix.tex`: canonical appendix plus edits A1–A6, used in the extended build only.
- `report_candidate.pdf` (9 pp.) and `extended_candidate.pdf` (13 pp.).
- `report_candidate.diff`, `appendix_candidate.diff`, and the exact old/new text of every edit in `report_candidate_edits.md` and `appendix_candidate_edits.md`.
- Regenerate with `python3 -I code/make_candidate_tex.py report_inputs/canonical/report.tex` and `python3 -I code/make_candidate_appendix.py report_inputs/canonical/appendix.tex`. Each old text must occur exactly once, so nothing else changes.

**What stays unchanged:**
- Sections a–h.
- All 7 tables (except one typography fix in Table 2).
- Figure 1.
- The author line.
- The Workshop 1 paragraph (a human choice, §3 H1).

**After the final pdfLaTeX build,** insert it into the prototype archive with `sh code/finalize_prototype_report.sh prototype/Wargame_Prototype_v2.zip <final.pdf> <final.tex> [<appendix.tex>] <out.zip>`. This keeps the archive's `report/` identical to the submitted report.

## 1. Page fit (check again after the final pdfLaTeX build)

The PDFs were built with **tectonic (XeTeX)**; pdfTeX is not installed here.

| Build | Pages | Overfull | Undefined |
|---|---|---|---|
| Main | 9 (8 body + references) | 0 | 0 |
| Extended | 13 (same as canonical) | 0 | 0 |

**XeTeX as a proxy.** The canonical `main.pdf` was built with pdfTeX 1.40.26. Text extracted per page from that PDF and from a XeTeX build of the same source shows pdfTeX sets **the same number of lines or one fewer on every page**. XeTeX is therefore conservative, but **run `pdflatex` twice and confirm 9 pages, with each of a–h starting on its own page.** (`code/compare_engine_lines.py`, log `verification_logs/gate_L/engine_line_compare.log`.)

Free space at the end of each body page (one line ≈ 12 pt), measured by a `\pagegoal−\pagetotal` probe. Each contingency cut was tested to gain exactly one line on its page. Reproduce with `python3 -I code/check_page_fit.py <scratch dir>` (needs tectonic); log `verification_logs/gate_L/page_fit.log`.

| Page | Section | Canonical | Candidate | Contingency cut if pdfLaTeX overflows |
|---|---|---|---|---|
| 1 | a, b | 45.2 | 9.2 (+1.7 shrink) | **K1**: delete "They isolate strategic externalities and information limits, not market clearing or enforcement costs." |
| 2 | c | −32.0 (+33 shrink) | same | unchanged from canonical (the pdfTeX build fits) |
| 3 | d | 108.0 | 12.0 (+10) | not needed |
| 4 | e | 45.5 | 7.5 (+10) | not needed (17.5 pt effective) |
| 5 | f | 39.0 | **3.0** | **K5**: "; fixed reporters' reports are unchanged and their exposure differs by \$0.03/window." → "; fixed reporters' exposure differs by \$0.03/window." |
| 6 | g (1) | 37.6 | 10.1 | **K6**: "(95\% interval, 100 paired replications [\$1,541, \$2,225])" → "([\$1,541, \$2,225])" **and** "A subsequent five-owner" → "A later five-owner" |
| 7 | g (2) | 9.1 | 9.1 (+3) | **K7**: delete "; 95th-percentile shortfall 630" |
| 8 | h | 2.4 | **3.4** (+8) | **K8**: delete "README and DEMO give the commands; the episode runner accepts a seed, replication count and output path." |

## 2. Main-report edits (IDs as in `code/make_candidate_tex.py`; exact text in `report_candidate_edits.md`)

| ID | § / page | Change | Why | Ledger / evidence |
|---|---|---|---|---|
| E1 | a / 1 | RQ2: "What do owners learn from their own observations and repeated interaction, and when does adaptation improve decisions or lead to persistent errors, cycling or coordination? …" | The old RQ2 covered only Game 1 settlements, while e) reports Game 3 and B64–66 (D3-a3, Q3/Q4) | text |
| E2, E16a, E16c | b / 1; refs | The FERC conventional-unit case is replaced by Intini & Waterson (IJIO 89:102947, 2023), placed with the literature items so it is numbered **[10]** | A directly relevant wind-reporting study (D3-b2). The FERC link returned 403 and concerned conventional units | DOI check by a person (H3) |
| E18 | b / 1 | Stipulated-model box: "They isolate strategic externalities and information limits, not market clearing or enforcement costs." | Justifies the simplifications (D3-b3, D3-c2) | text |
| E3 | c / 2 | "(nominal SD 5 MW)" | The noise stress uses SD 10 | fleet.py |
| E4 | d / 3 | (i) The no-audit ±5 report weakly dominates every other offset; **under nominal conditions, iterated strict dominance makes it the unique no-audit stage equilibrium**; it is a benchmark, not an equilibrium of the enforced game. (ii) B71: belief learners violate in 49.0% vs 99.1% of owner-windows without audits. Of the $62,804/episode exposure reduction, **94% is deterrence** (lower raw gain from changed reports) and 6% recovery by audits. Random reporting under the same audit rule and budget leaves less exposure ($24,317 vs $32,082) but more unused export (127.2 vs 41.5 MWh) | D3-d1 (solution concept stated exactly); Q1, Q6 | D-stage-weak-dominance, D-stage-unique-nominal (`check_stage_dominance.py`); B71-belief-B0/B50, B71-belief-decomp, B71-random-B50 |
| E5 | d / 3 | "The zero-rival optimizer, which also sees its own price and wind paths, adds $4,898/day; knowing rival plans adds a further $1,343/day and reduces attempted overflow by 66.5% …" | RQ1 decomposition 4,898 + 1,343 + 593 = 6,834. Names the information difference (D3-d2) | P-d7, P-d10, P-d11 |
| E6 | e / 4 | The learners as coded: rival-report beliefs; π̂ ← .8π̂ + .2A for the chosen action, starting at B₁/(10H); truth scores 0, a violation scores ĝ − π̂(max{0, ĝ} + f₀); 8% exploration. Q-update with step n^(−1/2), context z (capability ≥ 20 MW in each interval), 12% exploration ("myopic update of Lecture 18"). **L1:** the 20- and 50-window runs reproduce the first windows of the 100-window run (reports, audits, learner states) on 100/100 seeds. Belief violations 73.83 → 20.31 → 10.54% (7.1% in expectation from exploration); paired −63.3 pp [−64.3, −62.3]. Violators' audit estimate 5.4% while 11.8% of violations are audited (11.7% vs 19.4% late). Action-value violations do not fall (23.0, 29.0, 26.6%); fixed 100% | D3-e1–e3, Q3/Q4. The old text read separate H = 20/50/100 runs as a time path and described the learners loosely | L1-* rows incl. L1-belief-pooled-audit-*; `gate2/code/fleet_commented.py` |
| E7 | e / 4 | "From a common wrong prior, exploration corrects beliefs in all 100 runs … (the learning trap of Lectures 13–15)" | Accuracy (one prior, 100 runs) plus lecture language | B65 censored-learning.csv |
| E8 | f / 5 | B77 post-switch: windows 1–25 identical on 100/100 seeds. Belief learners −7.02 pp (20.44 vs 27.46%; [−8.19, −5.85]) and $104/window less unrecovered [$88, $121] at the same 1 audit/window, of which $96 is lower raw gain and $8 extra recovery. Action-value −3.57 pp, −$75/window, +1.15 pp under-reports. Fixed reporters' reports are unchanged and their exposure differs by $0.03/window | The whole-episode comparison mixed 25 identical windows into the effect (D3-f2, Q6, S4c) | L2-* rows, L2-fixed-alarm |
| E9, E9b | g / 6 | Cut the duplicated normalized break-even sentence and the B80 aside | REPORT_PATCHES cut order, item 1. B80 must not replace B55 | — |
| E10 | g / 6 | B76: omnibus beats D2 by $85 [22, 149] | Paired support for "learned weighting does not beat the simpler rule here" | R-g-B76-omni-vs-D2 |
| E11a–d | g / 6 | Heading "Transfer checks". B81 wording ("belief learners'"; "95% interval, 100 paired replications"). **Prespecified transfer test:** designs, metrics and decision rule fixed and hashed before the runs, on a mixture not used in B71–78. D2 saves $3,573 [2,867, 4,279] (19.9%; p95 $5,474 lower) at honest-alarm rates of 0.49% and 0.48%; omnibus vs D2 inconclusive. D2 saves $4,734 [4,144, 5,325] among over-only but only $23 [−8, 53] among under-only reporters, so transfer depends on the population. Cut "Recompute bounds for changed conditions." | D3-g2, Q7, Q9, S4d. The null result is reported | L3-* rows; L3-savediff-* (post hoc; MIX5 − UNDER $3,550 [2,841, 4,260]); `prereg_hashes_before_runs.txt` |
| E12 | g / 7 | Removes "recovered from the reported normal Monte Carlo intervals" | SDs are now computed directly | R-g-B74-sd0/sd2 |
| E13, E13b | g / 7 | **L4** replaces the separate course-package 4.04 → 3.70 sentence. With truthful owners, exposure is zero and every audit finds compliance. Capacity disruptions reduce mean delivered energy 12,500 → 10,750 / 12,380 / 12,130 MWh (random derating: added scenario; p95 shortfall 630). Doubled noise raises D0's honest-alarm rate to 26.4% after the midpoint (D2 19.5%) | Nonstrategic disruption inside the fleet (S4a, S6a, S6c) | L4-* rows |
| E14, E14b | h / 8 | "One B plotting test reports three errors on macOS because /var resolves to /private/var; no reported number depends on it. A fresh unpack passes all 9 smoke checks …" "At the pinned commits the principal evidence reproduces" | The canonical cause ("missing dataset") was wrong. Claims are executed, not "reported by the team" (D3-h1, D3-C1) | G-tests-B, G-smoke, `v2_test.log` |
| E15b–d | h / 8 | Q3: "fleet belief learners cut violations from 73.8% to 10.5% within an episode". Q6: "belief violations fall 7.0 pp versus continued D0 from identical first halves". Q7: "D1/D2 beat D0 for both learner classes; D2 saves 19.9% in a new mixed population, not established for under-only reporters; …" | Scope answers with verified numbers, without overclaiming | L1-, L2-, L3- rows |
| E19 | h / 8 | Conclusion: "Audits protect mainly by deterring adaptive reporters (94% of the B71 reduction), so effective protection requires …" (no extra line) | States the main new insight | B71-belief-decomp |
| E17 | Table 2 | `$-1{,}777.53$` (was rendered "−1, 777.53") | Typography | — |
| E16b | refs | [18] gate2: logged engine (every episode metric and per-window trace equal on all 13,100 episodes of 71–78), prespecified plan, seed-level outputs, folder `gate2/` of the archive | Provenance | `verify_equivalence` |

## 3. Decisions only a person can make (nothing was invented)

**H1 Workshop 1 guidance sentence (page 1).** No written Workshop 1 feedback was found in any repository, package or chat export available here. Both options were tested and set in the same number of lines.
- *Option A (canonical, unchanged):* "Following the instructor's subsequent oral guidance, as reported by the team, to prioritize the course requirements, we did not stress-test all 14 cells or compare alternative allocation rules as Workshop 1 planned."
- *Option B (only if the team confirms the December 8 discussion, which REPORT_PATCHES says the user confirmed in the ChatGPT conversation; this gate could not verify it):* "In a December 8 discussion, the instructor advised the team to prioritize the Wargame instructions, Scope questions and course concepts over research novelty, so we did not stress-test all 14 cells or compare alternative allocation rules as Workshop 1 planned."
- In either option, do not present the guidance as a quote or as written feedback.

**H2 Author line.** "Nicolás Acevedo Villena, Subham Saha, Ziqi Wei", taken from the submitted Workshop 1 PDF. Confirm the order and spelling.

**H3 DOI.** Open https://doi.org/10.1016/j.ijindorg.2023.102947 in a browser. Confirm the authors, title, volume 89, article 102947, and that the abstract supports the sentence in b). This gate did not access the network for it; the earlier ChatGPT review checked the WRAP abstract.

**H4 Appendix.** Submit the 8 + 1 page `main` build. Provide the extended build only as supporting material unless instructors allow it (Appendix A says this).

**H5 Citation style (optional).** The canonical text places citations after the period ("…equilibrium.[15, 18]"). To change this, change it everywhere, not only in the new sentences.

## 4. Appendix edits (extended build only; `code/make_candidate_appendix.py`)

| ID | Change | Evidence |
|---|---|---|
| A1 | B81–84: "checked-in JSON summaries, not an independent rerun …" → rerunning the archived 44ef53e snapshot reproduces all 8 result files byte for byte, and its 4 tests pass | `v2_test.log` §B81-84 |
| A2 | "These commands are documented, not executed …" → the commands are set as a list and were executed (this also removes a 13 pt overfull line present in the canonical build) | same |
| A3 | Appendix C SD table: "derived from stored intervals" → computed directly from the seed-level episodes and equal to the derived values | R-appC-* (20/20 pass) |
| A4 | Evidence map: B81–84 snapshot is in the archive; new row for L1–L4 (`gate2/`) | — |
| A5 | Verification paragraph: the executed checks are listed. Test cause corrected (one test with three errors, /var vs /private/var; passes with TMPDIR set); not described as fully passing | G-*, R-*, `v2_test.log` |
| A6 | PYTHONPATH note: the archive README includes it | prototype v2 README §3 |

## 5. Considered and not applied

- **L1 or L2 figure in the main body.** No page has room for a figure. Both are slide assets (SLIDES_INPUTS.md).
- **Alternative-allocation comparison** (Workshop 1 plan). Not run; the report says it was deferred.
- **"Fixed-share design reduces exposure 99% in every condition".** Not reproducible: no code or output exists, and the earlier audit found 87.6% for the alternative learner. **Do not use.** B55 stays the structural redesign.
- **B80 in place of B55.** Prohibited.
- **31.0% vs 31.1%** (B74 rare-condition reduction). Not in the report text; if shown on a slide, use 31.0%.

## 6. Wording to avoid

- "converges" or "equilibrium" for learner dynamics.
- "self-confirming equilibrium" for B65.
- "persuasion" for B55.
- "not unique" for the no-audit stage equilibrium (it is unique under nominal conditions).
- "preregistered" (use "prespecified").
- "equal honest-alarm rates".
- "fixed reporters are unaffected".
- "transfers" without "depends on the population".
- "all tests pass", or "the team reports" for anything executed here.
- "99%".
- Any grade claim or claim about real owners' conduct.
