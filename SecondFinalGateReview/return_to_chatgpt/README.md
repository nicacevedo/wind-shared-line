# Return package: second local evidence gate for the Wargame final report

Start with **HANDOFF.md**: what to do, in order, and what remains for people.

| File / folder | Contents |
|---|---|
| `HANDOFF.md` | Steps to finish; changes; what was not done; disagreements and corrections; disclosures; remaining human inputs; commits |
| `GATE_STATUS.md` | Every REQUIREMENTS_MATRIX item labelled Satisfied / Partial / Blocked / Optional with evidence, plus the L1–L5 table |
| `REPORT_EDITS.md` | Each recommended report edit with its reason and ledger IDs; page-fit table with tested contingency cuts; human choices H1–H5; appendix edits |
| `SLIDES_INPUTS.md` | 12-slide plan with timings, number crosswalk (ledger IDs), figure paths, tested demo commands, Q&A, numbers not to use |
| `MANIFEST.json` | Commits, environments, seeds, commands, provenance (fresh rerun vs recompute) and sha256 of every file |
| `report_inputs/candidate/` | `report_candidate.tex/.pdf` (8 + 1 pages), `appendix.tex`, `extended_candidate.pdf`, diffs, exact old/new text per edit, build logs |
| `report_inputs/canonical/` | The canonical sources and PDFs that the edits start from |
| `report_inputs/claim_ledger.csv/.json` | 450 claims (0 failures): source, unrounded value, evidence type, recommended action |
| `experiment_results/` | Seed-level outputs: L1–L2, L3–L4, equivalence, recomputed claims, B71 decomposition, action logs, figures |
| `prototype/Wargame_Prototype_v2.zip` | Prototype archive v2 (fresh-unzip test: `verification_logs/gate_L/v2_test.log`) |
| `code/` | Every script used (see `code/README_GATE2.md`), the pinned engine copy, the prespecified plan and its hash, build/test/finalize scripts for the archive |
| `verification_logs/` | `gate_L/` (this gate), `gate_P/` (prototype fresh unpack), `gate_V/` (canonical-text delta), `codex_review/` (independent review and my point-by-point verification) |

Quick checks (from this folder; Python 3.13, standard library):

```sh
python3 -I code/build_claim_ledger.py                       # rebuilds the ledger; asserts seed CSVs == summary JSON
python3 -I code/check_candidate_numbers.py report_inputs/canonical/report.tex report_inputs/candidate/report_candidate.tex report_inputs/claim_ledger.csv
python3 -I code/check_stage_dominance.py --pinned code/pinned_B_59fbe09
python3 -I code/run_gate_experiments.py --pinned code/pinned_B_59fbe09 --out /tmp/L1_L2 --only L1,L2   # compare with experiment_results/L1_L2
python3 -I code/check_page_fit.py /tmp/pagefit                # needs tectonic; free space per page and the tested cuts K1-K8
python3 -I code/compare_engine_lines.py report_inputs/canonical/main.pdf /tmp/pagefit/canonical.pdf   # macOS only (PDFKit)
python3 -I -c "import json,hashlib;m=json.load(open('MANIFEST.json'));bad=[f for f,h in m['files'].items() if hashlib.sha256(open(f,'rb').read()).hexdigest()!=h];print('manifest mismatches:',bad)"
```
