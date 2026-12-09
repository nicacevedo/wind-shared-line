"""Update the extended-report appendix (canonical appendix.tex, sha256 3f304b35...) with statements this gate verified.

The appendix appears only in the extended build (\\def\\ExtendedReport); the 8-page main report does not depend on it.
Each replacement must match exactly once. Writes report_inputs/candidate/appendix.tex, appendix_candidate.diff
and appendix_candidate_edits.md. Evidence (ledger IDs / logs) is listed per edit in REPORT_EDITS.md section 4.
Usage: python3 -I code/make_candidate_appendix.py <canonical appendix.tex>
"""
import difflib, hashlib, sys
from pathlib import Path

SRC = Path(sys.argv[1]); OUT = Path(__file__).resolve().parents[1] / 'report_inputs' / 'candidate'
t = SRC.read_text()
assert hashlib.sha256(SRC.read_bytes()).hexdigest().startswith('3f304b35'), 'not the canonical appendix.tex'
PAIRS = []


def edit(eid, old, new):
    global t
    n = t.count(old)
    assert n == 1, f'{eid}: expected 1 match, found {n}'
    t = t.replace(old, new); PAIRS.append((eid, old, new))


# A1 B81-84 provenance: re-executed from the archived snapshot (verification_logs/gate_L/v2_test.log; Gate V rerun)
edit('A1', r"\note{B81--84, commit \texttt{44ef53e}; checked-in JSON summaries, not an independent rerun in this review. These later experiments are not covered by the earlier prototype archive's reported verification.}",
     r"\note{B81--84, commit \texttt{44ef53e}. Rerunning the snapshot included in the prototype archive reproduces all eight result files byte for byte, and its four historical-fleet tests pass.}")
# A2 the documented commands were executed; commands set on their own lines (the canonical inline form is 13pt overfull)
edit('A2', r"The commands are \texttt{python simulation/run-all.py --historical-fleet-only} and \texttt{python -m unittest discover -s tests -p test\_historical\_fleet.py -v}. Use the pinned B commit and a separate output directory to preserve original files. These commands are documented, not executed in the present review.",
     r"""At the pinned B commit, with a separate output directory to preserve the original files, run
\begin{itemize}\item \texttt{python simulation/run-all.py --historical-fleet-only}
\item \texttt{python -m unittest discover -s tests -p test\_historical\_fleet.py -v}\end{itemize}
Both were executed on the archived snapshot: the eight result files equal the committed ones byte for byte and the four tests pass.""")
# A3 SDs and intervals recomputed directly from seed-level reruns (ledger R-appC-*, 20/20 pass)
edit('A3', r"\note{Derived from B74's stored intervals (half-width multiplied by $\sqrt{100}/1.96$) and paired contrasts. Values are rounded; the main report retains the principal means and tails.}",
     r"\note{Computed directly from the 100 seed-level episodes per arm, rerun with the pinned engine; they equal the values implied by B74's stored intervals. Values are rounded; the main report retains the principal means and tails.}")
# A4 evidence map: B81-84 now in the archive; add the gate checks
edit('A4', r"Additional transfer & B81--84 & Later B snapshot; separate historical-fleet runner\\\bottomrule",
     r"""Additional transfer & B81--84 & B snapshot \texttt{44ef53e} in the archive; historical-fleet runner\\
Gate checks / Q3, Q6, Q7, Q9 & L1--L4: within-episode learning, defender switch, prespecified transfer, truthful disruption & \texttt{gate2/} folder of the archive\\\bottomrule""")
# A5 verification paragraph: executed results and the verified cause of the B test failure (ledger G-*, R-*, L*)
edit('A5', r"The course package provides a common entry point and the separately submitted prototype archive should contain pinned source, data, instructions, saved results and tests. The local team reports that A's 23 tests passed, its 18 outputs were reproduced byte-for-byte, the principal B experiments reproduced numerically, and the portable archive passed 9/9 smoke checks. Three B plotting tests fail due to a missing clean-checkout dataset. This is a known test limitation, not a reason to describe the entire regression suite as passing. The later B81--84 results have distinct provenance and require a separate snapshot or direct pinned public-repository reproduction.",
     r"The separately submitted prototype archive contains pinned source, data, instructions, saved results and tests. Executed checks give: A's 23 tests pass; rerunning A's documented scripts reproduces its 18 committed result files byte for byte; a fresh unpack with newly built environments passes all 9 smoke checks; all 167 fleet arms of 71--78 (13,100 episodes) reproduce the committed summaries; and B81--84 and the L1--L4 outputs reproduce byte for byte. One B plotting test reports three errors on macOS (two backend subtests and its \texttt{make paper} step) because \texttt{/var} resolves to \texttt{/private/var}; it passes with \texttt{TMPDIR} set to a resolved path. No reported number depends on it, but the regression suite is not described as fully passing.")
# A6 PYTHONPATH note is now handled by the archive README
edit('A6', r"The course archive instructions should include the necessary A module path (\texttt{PYTHONPATH=code}) where applicable. The portable archive README, not the obsolete course-package command, is the entry point for the grader.",
     r"The archive README gives A's scripts with the required module path (\texttt{PYTHONPATH=code}) and is the grader's entry point; it supersedes the older course-package command.")

OUT.mkdir(parents=True, exist_ok=True)
(OUT / 'appendix.tex').write_text(t)
(OUT / 'appendix_candidate.diff').write_text(''.join(difflib.unified_diff(SRC.read_text().splitlines(True), t.splitlines(True), 'canonical/appendix.tex', 'candidate/appendix.tex')))
md = ['# Candidate appendix edits (extended report only): exact old and new text', '',
      'Generated by code/make_candidate_appendix.py from the canonical appendix.tex (sha256 3f304b35...).', '']
for eid, o, n in PAIRS:
    md += [f'## {eid}', '', 'Old:', '', '```latex', o, '```', '', 'New:', '', '```latex', n, '```', '']
(OUT / 'appendix_candidate_edits.md').write_text('\n'.join(md))
print('applied', len(PAIRS), 'appendix edits:', ' '.join(e for e, _, _ in PAIRS))
