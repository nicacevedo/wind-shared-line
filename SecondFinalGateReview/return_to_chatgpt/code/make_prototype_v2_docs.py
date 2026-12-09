"""Write prototype_v2_README.md and prototype_v2_DEMO.md by patching the verified v1 texts.

Every replacement must match exactly once, so v1 wording that is not patched stays unchanged.
Usage: python3 -I code/make_prototype_v2_docs.py <unzipped v1 Wargame_Prototype dir>
"""
import sys
from pathlib import Path

V1 = Path(sys.argv[1]); OUT = Path(__file__).resolve().parent


def patch(text, old, new):
    assert text.count(old) == 1, f'expected exactly one match for: {old[:70]!r}'
    return text.replace(old, new)


r = (V1 / 'README.md').read_text()
r = patch(r, "The final report is `report/report.pdf`. This archive holds the code, inputs, saved results and checks behind every number in it.",
          "The final report is `report/report.pdf`. This archive holds the code, inputs, saved results and checks behind every number in it.\n"
          "Version 2 adds the source snapshot for the historical five-farm replay (B81–84), the second evidence gate (`gate2/`: within-episode learning, response to a defender change, "
          "a prespecified transfer test (plan hashed before the runs), truthful-owner disruption controls, saved Game 3 owner actions, consolidated claim ledger), a table/figure crosswalk and metric definitions. See section 7.")
r = patch(r, "| `examples/fleet_episode.py` | Runs one Game 3 episode with chosen controls and saves its trace | this gate (wrapper around B's `fleet.episode`, no model changes) |",
          "| `repos/B_44ef53e/` | Historical five-farm simultaneous reporting replay (experiments 81–84) on the 480 April input hours, with its tests (manuscript and presentation folders omitted) | repo B @ `44ef53e` |\n"
          "| `examples/fleet_episode.py` | Runs one Game 3 episode with chosen controls and saves its trace | this gate (wrapper around B's `fleet.episode`, no model changes) |\n"
          "| `gate2/` | Second evidence gate: logged copy of the fleet engine (verified equal on 13,100 episodes), prespecified plan with its hash, L1–L4 code and seed-level outputs, example per-owner action logs, figures, consolidated claim ledger. Own README | second gate |")
r = patch(r, "* Replication `r` with `--seed 20261210` is exactly replication `r` of experiments 71–78.",
          "* Per-owner actions: `episodes.csv`/`trace.csv` hold fleet totals per window. For every owner's capability, context, chosen report offsets, export, gain, alarm, audit, sanction and learned audit estimate, run "
          "`python3 -I gate2/code/write_example_action_logs.py --pinned repos/B_59fbe09/simulation/multi-generator --out out/action_logs`; saved examples are in `gate2/results/action_logs/` (each checked equal to the unmodified engine).\n"
          "* To read the engine, open `gate2/code/fleet_commented.py`: the same code as B's `fleet.py` with comments on every step (syntax tree checked identical).\n"
          "* Replication `r` with `--seed 20261210` is exactly replication `r` of experiments 71–78.")
r = patch(r, "| all: claim check |",
          "| g: historical five-farm replay 81–84 | `cd repos/B_44ef53e && $PY simulation/run-all.py --historical-fleet-only --output-dir ../../out/hist && $PY -m unittest tests.test_historical_fleet` (8 result files byte-identical to `results/8[1-4]-*`; 4 tests) | 12 s |\n"
          "| e, f, g: L1–L4 and saved actions | see `gate2/README.md` (outputs byte-identical to `gate2/results/`) | 10 s |\n"
          "| all: claim check |")
r = patch(r, "The report's tables are typeset in `report.tex`.",
          "**Report tables and figure.** Table 1 (matched rule/ε-Nash/central comparison): rows *d* above, values in `course_package/results/A_rule_benchmark/`. "
          "Table 2 (matched learning): row *e: learning reanalysis*. Table 3 (reserve counterfactual): A's `strategic_violations` script, `course_package/results/A_violations/`. "
          "Table 4 (B41/B45): Game 2 rows. Table 5 (B55 sensing architectures): experiment 55 row, `course_package/results/B_exp55/analysis_default_H168_T4.json`. "
          "Table 6 (B76) and Table 7 (B74): fleet row, `repos/B_59fbe09/results/multi-generator/76-*` and `74-*`. Figure 1: `report/make_figure.py` (data `report/fleet74_paired.csv`). "
          "In-text B71, B72, B77 and B78 values come from the same fleet summaries; B81–84 from `repos/B_44ef53e/results/`; L1–L4 from `gate2/results/`.\n\n"
          "The report's tables are typeset in `report.tex`.")
r = patch(r, "| `.../trace.csv` |",
          "| `episodes.csv`, further columns | `raw` = Σ positive unilateral gain G⁺ over owners and windows ($, before audits); `unrecovered` = the part not audited; `net` = Σ signed gain G minus sanctions ($; not total settlement); "
          "`distortion` = ½ Σ |x − x_truth| (MWh of delivery reallocated relative to all-truthful clearing); `surplus` = Σ margin × delivered export ($; a margin-weighted export proxy, not social welfare); "
          "`falseAlarm` = alarms on truthful owner-windows / truthful owner-windows. |\n"
          "| `gate2/results/action_logs/*_owners.csv` | One row per window × owner: policy, defense, K, margins, capability per interval (`cap1`, `cap2`), learner context, action index and offsets, reports, export and truthful-clearing export, `violation`, `gain`, `pos_gain`, `alarm`, `risk` score, `audited`, `sanction`, `settlement` (Σ margin × export − sanction), `unrecovered`, `audit_est_chosen` (the owner's audit-probability estimate for its chosen action, before the update), `audit_prop` (selection propensity), `weight` (monitor's interval weight). `*_windows.csv` has one row per window (defense, K, audits, remaining budget, delivered/feasible/capability/unused MWh, alarms). |\n"
          "| `.../trace.csv` |")
r = patch(r, "## 6. Provenance",
          "## 6. Provenance")
r += ("\nVersion 2 adds B historical replay `44ef53e7cd064afaa2d4df8e918896f50980455c` and `gate2/` (see its README for seeds, hashes and the prespecified plan). "
      "Seeds: fleet experiments and L1, L2, L4 use 20261210; L3 uses 20261209; B55 used 20261207; bootstrap draws use seed 6974.\n\n"
      "## 7. Changes in version 2 and known issues\n\n"
      "* Added `repos/B_44ef53e/` and `gate2/` (above). `run_smoke.sh` comment now says 116 claim rows (the check itself was already 116). DEMO creates `demo/` before writing to it.\n"
      "* Repository B's unit tests: 3 errors, all in one test, `tests/test_makefile.py::test_plotting_backends` (its two backend subtests and its `make paper` step). On macOS, `tempfile` paths under `/var` resolve to `/private/var`, and the mock plotter's path comparison fails. "
      "The test passes with `TMPDIR=$PWD/tmp` (create the folder first). No dataset is missing, and no reported number depends on this test.\n"
      "* `examples/fleet_episode.py` now rejects invalid settings with a usage message (`--reps` < 1, `--horizon` < 1, budget outside 0..3×horizon, negative fine or rep, seed outside [0, 2^32)); valid runs are byte-identical to version 1.\n"
      "* Code comments: the pinned Game 3 engine has few comments. `gate2/code/fleet_commented.py` is a commented copy whose Python syntax tree is identical to `repos/B_59fbe09/simulation/multi-generator/fleet.py` (`gate2/code/make_fleet_commented.py` checks this), so it documents the code that actually ran.\n"
      "* `course_package/COURSE_README.md` omits `PYTHONPATH=code` for A's scripts and describes the 15 April belief trace imprecisely (hour 6); sections 3 and DEMO here give the correct commands and description.\n"
      "* Logs record the absolute paths of the machine that produced them; they are evidence of the original runs and are not rewritten.\n")
r = patch(r, "Final report (`report.pdf`, `report.tex`)", "Final report (`report.pdf`, `report.tex`; `appendix.tex` for the optional extended build)")
r = patch(r, "`claims_verified.csv` (every report number mapped to its source)",
          "`claims_verified.csv` (every number of the version-1 report draft mapped to its source; the consolidated ledger for the final report is `gate2/ledger/claim_ledger.csv`)")
r = patch(r, "| `verification/claims_verified.csv` | One row per report claim:", "| `verification/claims_verified.csv` | One row per claim of the version-1 report draft:")
r = patch(r, "* Repository B's unit tests:",
          "* `report/` holds the final report source and PDF; version 1 held an earlier draft. All 116 version-1 claims still pass (smoke step 8); every number in the final report is in `gate2/ledger/claim_ledger.csv`.\n* Repository B's unit tests:")
(OUT / 'prototype_v2_README.md').write_text(r)

d = (V1 / 'DEMO.md').read_text()
d = patch(d, "PY=smoke_out/venvA/bin/python\n```", "PY=smoke_out/venvA/bin/python\nmkdir -p demo\n```")
d = patch(d, "## If something fails live",
          "## 4. Optional: one owner's decisions, and the defender switch (about 1 s)\n\n"
          "```sh\n$PY -I gate2/code/write_example_action_logs.py --pinned repos/B_59fbe09/simulation/multi-generator --out demo/actions\n```\n\n"
          "Open `demo/actions/B74_stationary_D2_belief_rep0_owners.csv` and filter one owner. It shows each window's capability, report offsets, whether the owner was audited, the sanction, "
          "and its audit-probability estimate rising after audits. Figures `gate2/results/figures/L1_B72_within_episode.pdf` and `L2_B77_switch.pdf` show the learning path and the identical pre-switch histories.\n\n"
          "## If something fails live")
d = patch(d, "The B72 learning figure for the slides is `slides_assets/b72_learning.pdf`, regenerated from the current B72 summary.",
          "For the slides, use `gate2/results/figures/L1_B72_within_episode.pdf` (learning within one 100-window episode) and `gate2/results/figures/L2_B77_switch.pdf`. "
          "`slides_assets/b72_learning.pdf` shows B72's whole-episode rates at 20, 50 and 100 windows; those runs are prefixes of one learning path (gate2 L1).")
(OUT / 'prototype_v2_DEMO.md').write_text(d)
print('wrote', OUT / 'prototype_v2_README.md', OUT / 'prototype_v2_DEMO.md')
