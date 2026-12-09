# Gate V: numerical-provenance delta audit of the canonical report

Date: 2026-12-09. Audited file: `SecondFinalGateReview/work/canonical_pkg/report.tex`. The compiled `main.pdf` has SHA-256 `4d82e3f89aaf4d83dec0cfa21419b9a3b9e143e6b62fcb85c7085664e3b5968d`, which matches the expected value.
Baseline: `AfterLocalRuns/final_gate/report/report.tex` and its 116-row ledger `claims_verified.csv` (116/116 pass).
All work ran in scratch copies under `/private/tmp/claude-501/s/644672273264/scratch/gateV`. No repository or original file was modified.

Commits used:

| Repo | Commit | Use |
|---|---|---|
| B (wargame) | `44ef53e7cd064afaa2d4df8e918896f50980455c` | B81–84 |
| B (wargame) | `59fbe095119364b793e1398a83d5b1603a4d66af` | Game 3 `fleet.py` |
| A | `2c542f3d733c2d76a79e57013b801dced9c2a47c` | April compliance data |
| A | `e98a794` | Workshop 1 matrix, read with `git show` |

At audit time the live HEADs were: A `e98a794ae22c13500390699804d2a2fae5731042` (clean), B `91471edc2036aafd35ff97f8d36e53c18a12efe5`, parent `fecbd3ec31b593fcaf59ae2e2dd07d94da683500`.

The extracted checkouts match git. For 12 B files at 44ef53e, `git hash-object` equals the `git rev-parse` blob. The same holds for `fleet.py` at 59fbe09 and for A's `hourly.csv`. `simulation/multi-generator/` has no changes between 59fbe09 and 44ef53e.

Environment: B `.venv` (Python 3.15.2, NumPy 2.5.5, SciPy 1.18.1); A `.venv` for pandas; Tectonic 0.17.0.

## 0. Confirmed delta (`diff`, exit 1)

The diff contains exactly the changes described in the brief:

- Line 28: Workshop 1 wording.
- Line 57: explicit `G_ik` formula.
- Line 62: "For the fleet…"; "Game 2 uses a separate objective".
- Line 66: explicit Game 3 specification.
- Line 74: "re-solve" became "cross-check".
- Lines 187–189: new "Historical-input transfer check" paragraph.
- Line 231 (was 228): reproducibility paragraph, now attributed to the team. It adds "9/9 smoke checks", README/DEMO, and "B81–84 are a separate later extension".
- Bibliography: FERC URL without `www`; new `historicalfleet` bibitem.
- `\ifdefined\ExtendedReport \input{appendix.tex}` after the bibliography.

There are no other changes.

## 1. B81–84 (new paragraph): all numbers pass. Evidence is a full rerun plus an independent recomputation.

**Rerun.** The command was `python simulation/run-all.py --historical-fleet-only --output-dir <scratch>`, run in a scratch copy of 44ef53e with default runs 100 and seed 20261210. It took 11.9 s. All **8/8 output files (81–84 .dat/.json) are byte-identical** to the committed files (SHA-256 in `logs/rerun_81_84_sha256.txt`). This used NumPy 2.5.5 and SciPy 1.18.1; the repository documents NumPy 2.3.5 and SciPy 1.17.0.

**Tests.** `python -m unittest discover -s tests -p test_historical_fleet.py -v` gives 4/4 OK. The full B suite at 44ef53e runs 40 tests with 3 errors; at 59fbe09 it runs 36 tests with 3 errors. In both cases the errors are the known `test_makefile.test_plotting_backends`: the dataset `56-canonical-directional-weights` is absent.

**Independent recomputation** (`scripts/recompute_b81_84.py`). It re-simulates the arms with the pinned kernel and computes means, standard errors and intervals itself.

| Report | Unrounded | Source |
|---|---|---|
| \$9,072 (D0) | 9072.10939705649 | JSON83 id 6 = JSON82 id 10 = per-replication rerun mean; DAT83 block 0 and the sum of 20 day rows agree |
| \$7,189 (D2) | 7189.318076703857 | JSON83 id 9 = JSON82 id 12 = rerun |
| \$7,071 (omnibus) | 7070.71377411247 | JSON83 id 7 (`omnibus-risk`) = rerun |
| \$1,883 paired saving | 1882.79132035263 | JSON82 contrast 10 (D0 − D2); JSON83 contrast 9 (D2 − D0, sign-flipped); equals the difference of means |
| [\$1,541, \$2,225] | [1540.7713648850613, 2224.8112758201987] | mean ± 1.96·sd(ddof=1)/√100 of the 100 paired differences; SE 174.49997727937176 |
| 120 audits | 120.0 in every replication | `assert budget==0`; the budget is spent exactly |
| 240 windows | H = 240 | 480 h / 2; 1,200 owner-windows, so 10% coverage; per-window cap 3 |
| 480 hours | 480 | CSV rows, 81 JSON, H×2 |

**Interval definition.** It is a **normal Monte Carlo interval**, not a bootstrap. It is conditional on one fixed historical trajectory, using 100 paired NumPy random tapes with seed 20261210. For comparison, a percentile bootstrap (10,000 draws, seed 6974) gives [1,541.40, 2,221.22] and a t(99) interval gives [1,536.55, 2,229.04]. D2 is lower than D0 in 85 of 100 paired replications.

**Units.** USD per episode: the sum over 240 windows of unaudited positive unilateral gain (Σ_k L_k), averaged over replications. All figures are for the **belief learner** with a \$1,200 fine. The action-value learner gives \$6,286 → \$5,744.

**"Same 480 historical-input hours as the April compliance study": pass (data provenance).** Rebuilding the B snapshot from A@2c542f3 `results/strategic_violations/hourly.csv` (blob `5d431030…`) reproduces it **byte-for-byte**: SHA-256 `32307a00…36bb`. The input rows are the compliant, converged rows: 2,400 rows, 20 days × 24 h × 5 farms, covering 2025-04-11..04-30. The maximum absolute differences are 7e-15 for price and 1e-14 for wind. Wind and price are identical across all three compliance cases. Ledger rows f1–f4 and f6 use the same file. Only the HSL and price inputs are shared; B81–84 do not use A's dispatch or SOC.

**"120 audits over 240 windows": exact.**

## 2. Game 3 specification vs B@59fbe09 `fleet.py`: no mismatch

`scripts/game3_spec_check.py` asserts each element against the source and module values (19 PASS):

- N = 10.
- H = 50, with two intervals per window. B72 varies H over 20/50/100.
- A is exactly {−5,0,5}², nine actions; `l = q + A[j]` (line 120).
- Capability is `10+5*(i%3)+5*(u<.25+.5*weather[t])` (line 85). With 0-indexed `i`, this equals (i−1) mod 3 for 1-indexed `i`.
- `weather=[r(),r()]` is drawn every window, one draw per interval, common to all owners. The `u` draws are independent per owner and interval (line 77).
- SD = 5. Gaussian noise is drawn per owner and interval. The statistic is (δ + SD·ε)/SD, which has the same distribution as (report − reference)/SD (line 127).
- K = 125 nominal (line 82); M = (50, −15) nominal (line 83).
- F = 1200, except B75, which uses 600/1200/2400.
- B = 50 in B74, B77 and the enforced arms of B71. Other experiments vary B as the report states, for example B76 uses 100.
- b_max = 3: `min(3, budget/(H−k))` and `assert slots<=3`.
- Termination at k = 50.
- The unused-export formula is at line 167.
- G_ik (lines 32 and 124) and the fleet U_ik with sanction (line 141) match the new formulas at report lines 57 and 62.

Only nuance: the sentence now says "(SD 5 MW)" where it used to say "(nominal SD 5 MW)". The noise stress uses SD 10 after the midpoint, which section g describes. Restoring "nominal" is optional.

## 3. Number coverage on the canonical main body (sections a–h; bibliography and appendix input excluded by the tool)

**Original `number_coverage.py`** (scratch copy, unmodified): 216 distinct numbers, 206 covered, 2 identifiers, **8 not carried**: `.25 84 120 240 9,072 7,189 7,071 1,883`. Exit 1.

**Tool defect.** Its comment-stripping regex `(?m)%.*$` treats an escaped `\%` as the start of a comment. It silently drops every number after `\%` on the same line. In the canonical TeX this hides 23 tokens, including **1,541 and 2,225**. In the verified baseline it hid 21 tokens.

**With a one-line fix** (`(?<!\\)%`, file `scripts/number_coverage_pctfix.py`):

- Canonical: 239 distinct numbers, 226 covered, 2 identifiers, **11 not carried**: `.25 10,000 84 120 240 9,072 7,189 7,071 1,883 1,541 2,225`.
- Verified baseline: 229 distinct, **1 not carried (10,000)**. The earlier "0 not carried" result was therefore incomplete.

Every uncovered number, and how it was resolved:

| Number | What it is | Gate V status |
|---|---|---|
| 9,072 / 7,189 / 7,071 / 1,883 / 1,541 / 2,225 / 120 / 240 | B81–84 paragraph | **pass**, rerun (§1), rows V5–V11 |
| .25 | Game 3 capability probability | **pass**, `fleet.py` line 85 (G3.4) |
| 10,000 | Table 1 caption, bootstrap draws (pre-existing) | **pass**: `course_final/scripts/A_benchmark_analysis.py` `boot(n=10000)`; ledger d7 aggregation "10,000 draws, seed 6974" (W7) |
| 84 | identifier "B81–84" | n/a (identifier; files exist) |

**Token-level caveat.** The tool counts a number as covered if the same token appears in any passing ledger row. In changed lines, these tokens are matched by coincidence: 0, 1, 2, 3, 5, 10, 50, .5, 125, 15, 1,200, 480, 95 and 9. I checked them semantically:

- Game 3 values: rows G3.x.
- 480: V1/V2. The ledger rows e1/e6/f6 refer to the same 480-hour April set.
- 95: interval label.
- 9 (in "9/9 smoke checks"): W1, from the saved log `smoke_fresh_env.log`, "smoke test: 9 passed, 0 failed". **Not rerun.**
- Line-74 and line-231 values are unchanged ledger values (d1–d3, h1–h8).

Result: **no uncovered number remains unverified.** Two non-numeric items remain unverified:

- W8: "oral guidance, as reported by the team". This is an attribution with no record to check.
- W10: the FERC URL returns HTTP 403 to anonymous curl, with or without `www`; bot blocking was also seen in the earlier gate.

The new `historicalfleet` link returns HTTP 200.

**`verify_claims.py` could not be rerun.** I did not work around the following blockers:

1. `--a-w1` (A@e98a794) and `--b55` (B@3460693) are required arguments. Neither commit is among the extracted pinned checkouts. `work/B_59fbe09` lacks `docs/operational-storage.md`, which the script reads from B55. The live A repo happens to sit at e98a794, but it is outside the permitted inputs, and B@3460693 would still be missing.
2. The script imports PyYAML for `config/base.yaml`. No interpreter available here has it: A `.venv`, B `.venv`, the conda env, and system or Homebrew python3 all fail. The previous gate used the prototype's venvA (PyYAML 6.0.3), which is not present.
3. Even if it ran, it would not test the delta. The script hard-codes the old report's strings and has no rows for B81–84 or the Game 3 sentence; for example, d3 still says "re-solve".

The other inputs are satisfiable: `--cf WargameOverfitVersion/course_final`, `--a work/A_2c542f3`, `--b59 work/B_59fbe09`, `--logs AfterLocalRuns/final_gate/logs/runs`, `--evidence AfterLocalRuns/final_gate/evidence`, `--fig-csv AfterLocalRuns/final_gate/report/fleet74_paired.csv`. The figure assets in canonical_pkg (`fleet74_paired.csv`, `fleet_paired.pdf`, `make_figure.py`) are SHA-256-identical to the verified versions.

## 4. Appendix (light check): 61 PASS, 0 FAIL, no inconsistency with the main body

`scripts/appendix_check.py` checks the following against B@44ef53e JSON and B@59fbe09 B74:

- Appendix B: 480 h, 240 windows, 215 congested hours, 42 negative-price hours, 100 runs.
- Belief and action-value exposures and violation percentages: 9,072/7,189/16.01/14.02 and 6,286/5,744/41.67/38.89.
- Paired savings: 1,883 [1,541, 2,225] and 542 [112, 972].
- All 15 cells of the B83 table.
- 95th percentiles 12,318/10,428; unused export 175.49 → 163.69.
- The lowest-mean design by budget (D1/omnibus/D1).
- B84: 64.58%, 2,129 vs 1,504, 625 [442, 807], 93.33%.
- Appendix C: all 20 SD and interval cells.

Appendix A's 14-cell Workshop 1 matrix matches `git show e98a794:archive/docs/workshop1/report.md` lines 37–38. The 156.95 MW figure matches K in `historical_fleet.py`. The algebra b_t = .5 + (b_0 − .5)(.96)^t is consistent.

The appendix numbers not in the ledger are all of the above (Appendix B/C values, the Workshop 1 matrix, 215, 42, 156.95, 16.01, 14.02, 41.67, 38.89, 542, 112, 972, 12,318, 10,428, 175.49, 163.69, 64.58, 2,129, 625, 442, 807, 93.33); all were verified here.

Appendix B and its reproduction subsection say "not an independent rerun in this review" and "documented, not executed". These are now outdated but conservative, because Gate V reran B81–84 byte-identically.

## 5. Compile (Tectonic 0.17.0, scratch copy, main only)

Exit 0. **9 pages**: 9 page objects; macOS metadata for `main.pdf` also reports 9. The 8 forced page breaks before the bibliography mean no section overflows its page. There are **no undefined citations or references**: all 17 cited keys have bibitems and no bibitem is uncited. The log shows no "undefined", "multiply defined" or overfull boxes, only 7 underfull hbox warnings in the bibliography (URLs).

`main.pdf` was produced by pdfTeX-1.40.26, which is not installed here. The scratch build therefore cannot be stream-compared with `main.pdf`; only the page count is compared. The extended build was not compiled.

## 6. Suggested rewording (optional)

1. Line 189: say "for the belief learner" and give the units. For example: "At 120 audits over 240 windows, the belief learner's mean exposure falls from \$9,072 (D0) to \$7,189 (D2) per episode…". Also "95% normal Monte Carlo interval over 100 paired replications". Without the qualifier, readers could take the figures to cover all learners; the action-value learner's are 6,286 → 5,744.
2. Line 189: "same 480 historical-input hours (HSL and price)" makes clear that only the inputs are shared.
3. Line 66: "(nominal SD 5 MW)", for consistency with the noise stress test.
4. Appendix B note and reproduction text: these can now state that a gate rerun at 44ef53e reproduced all eight 81–84 outputs byte-for-byte and that 4/4 historical-fleet tests pass.
5. Any statement that "every number in the report is covered by the ledger" should note the `\%` tokenizer defect. With the fix, the only previously uncovered number (10,000) verifies.

## Files

- `delta_claims.csv`: 38 rows. 36 pass, 0 fail, 2 unverified (W8 attribution, W10 FERC URL).
- `number_coverage_canonical.csv`: 239 tokens, with the original-tool result, the fixed-tool result, changed lines, ledger rows and Gate V status.
- `commands.log`: exact commands, working directories and exit codes.
- `logs/`: all run logs and raw coverage CSVs.
- `scripts/`: the scripts used, including the fixed coverage tool.
