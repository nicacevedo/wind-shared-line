"""Apply the recommended, verified edits (REPORT_EDITS.md E1-E16) to the canonical report.tex.

Each replacement must match exactly once in the canonical source (sha256 ffe8f39b...), so nothing else changes.
Writes report_inputs/candidate/report_candidate.tex, report_candidate.diff and report_candidate_edits.md. This is a CANDIDATE
for the main report agent: author line and Workshop 1 paragraph are left as in the canonical source.
Usage: python3 -I code/make_candidate_tex.py <canonical report.tex>
"""
import difflib, hashlib, sys
from pathlib import Path

SRC = Path(sys.argv[1]); OUT = Path(__file__).resolve().parents[1] / 'report_inputs' / 'candidate'
t = SRC.read_text()
assert hashlib.sha256(SRC.read_bytes()).hexdigest().startswith('ffe8f39b'), 'not the canonical report.tex'
EDITS = []
PAIRS = []


def edit(eid, old, new):
    global t
    n = t.count(old)
    assert n == 1, f'{eid}: expected 1 match, found {n}'
    t = t.replace(old, new); EDITS.append(eid); PAIRS.append((eid, old, new))


# E1  a) RQ2 covers Games 1 and 3
edit('E1', r"\item What can owners learn from their own settlement records, and how does learning change beliefs, decisions and payoffs? Measure recognition, forecast error, action changes and paired earnings.",
     r"\item What do owners learn from their own observations and repeated interaction, and when does adaptation improve decisions or lead to persistent errors, cycling or coordination? Measure beliefs, forecast errors, payoff changes, reporting violations and deviation incentives.")
# E2  b) directly relevant wind reference instead of the conventional-unit enforcement anecdote
edit('E2', r"Availability reporting in other markets motivates independent verification; e.g., the 2026 NYISO-related enforcement case concerns conventional units, not wind or ERCOT \cite{ferc}.",
     r"Intini and Waterson \cite{intini} find evidence consistent with strategic wind-generation declarations under Britain's Renewables Obligation when transmission constraints are likely; this motivates studying reporting incentives, not an allegation about ERCOT or the modeled owners.")
# E18 b) one-line justification of the simplifications (REQUIREMENTS D3-c2)
edit('E18', r"Shared POI, battery sizing, proportional delivery, equal overflow charge, perfect foresight of own inputs, report-dependent allocation, Gaussian reference noise, audit costs and sanctions. No actual misconduct is inferred.",
     r"Shared POI, battery sizing, proportional delivery, equal overflow charge, perfect foresight of own inputs, report-dependent allocation, Gaussian reference noise, audit costs and sanctions. They isolate strategic externalities and information limits, not market clearing or enforcement costs. No actual misconduct is inferred.")
# E3  c) restore 'nominal' (noise stress uses SD 10)
edit('E3', r"References equal capability plus independent Gaussian error (SD 5 MW).", r"References equal capability plus independent Gaussian error (nominal SD 5 MW).")
# E4  d) no-audit benchmark: verified weak dominance
edit('E4', r"The no-audit stage Nash policy is a benchmark only; adaptive policies are simulated under enforcement, not claimed to solve the repeated Bayesian or Stackelberg game.\cite{fleet}",
     r"Without audits, reporting $+5$ MW in a positive-margin interval and $-5$ MW in a negative-margin one weakly dominates every other offset (checked for all capabilities, rival totals and capacities in the engine); under nominal conditions, iterated strict dominance makes it the unique no-audit stage equilibrium. It is a benchmark, not an equilibrium of the enforced game. Adaptive policies are simulated under enforcement, not claimed to solve the repeated Bayesian or Stackelberg game. Against D0 with 50 audits (B71), belief learners violate in 49.0\% of owner-windows instead of 99.1\% without audits; of the \$62,804/episode exposure reduction, 94\% is deterrence (lower raw gain from changed reports) and 6\% recovery by audits. Random reporting under the same audit rule and budget leaves less exposure (\$24,317 vs \$32,082) but more unused feasible export (127.2 vs 41.5 MWh).\cite{fleet,gate2}")
# E5  d) RQ1 decomposition 4,898 + 1,343 + 593 = 6,834
edit('E5', r"Knowing rival plans adds \$1,343/day over the zero-rival optimizer and reduces attempted overflow by 66.5\%.",
     r"The zero-rival optimizer, which also sees its own price and wind paths, adds \$4,898/day; knowing rival plans adds a further \$1,343/day and reduces attempted overflow by 66.5\% relative to the zero-rival optimizer.")
# E6  e) Game 3 learners exactly as implemented; within-episode learning (L1); deterrence (B71)
edit('E6', r"""Game 3's belief learner updates marginal rival-report distributions from exact/censored schedule observations and empirical audit probabilities, then maximizes approximate expected stage payoff. The contextual action-value learner incrementally updates reward estimates from actual net settlement and chooses high-value actions. Both explore using local state, without counterfactual payoffs or continuation-value optimization. B72 gives mean violation rates of 73.83\%, 41.72\%, 26.13\% for belief learning at 20, 50, 100 windows (action-value: 23.02\%, 26.60\%, 26.59\%; fixed: 100\%). These are separate cold starts, with one audit per window on average, not proof of asymptotic convergence. B71 compares truthful, random, fixed and no-audit Nash reporting. Without audits, its Nash benchmark has mean unused feasible export of 355 MWh/episode, versus zero under truth; under enforcement it is not a verified equilibrium.\cite{fleet}""",
     r"""Game 3's belief learner updates beliefs about aggregate rival reports from exact or censored schedule observations and, for the chosen action, an audit-probability estimate $\hat\pi_i(a)\leftarrow .8\hat\pi_i(a)+.2A_{ik}$ (initially $B_1/(10H)$). Truth scores zero and a violation $\hat g-\hat\pi_i(a)(\max\{0,\hat g\}+f_0)$; it explores 8\% of the time. The contextual action-value learner applies the myopic update of Lecture~18, $Q_i(z,a)\leftarrow Q_i(z,a)+n_{za}^{-1/2}[U_{ik}-Q_i(z,a)]$, with context $z$ (capability $\ge20$ MW in each interval) and visit count $n_{za}$; it explores 12\% of the time. Neither optimizes continuation values. In B72 (D2, one audit per window) the 20- and 50-window runs reproduce the first 20 and 50 windows of the 100-window run (reports, audits, learner states) on all 100 seeds. Within it, belief violations fall from 73.83\% (windows 1--20) to 20.31\% (21--50) and 10.54\% (51--100; exploration alone gives 7.1\% in expectation), a paired change of $-63.3$ pp [$-64.3$, $-62.3$]. In windows 1--20, violating owners' audit estimate averages 5.4\% while 11.8\% of their violations are audited (11.7\% vs 19.4\% in windows 51--100). Action-value violations do not fall (23.0\%, 29.0\%, 26.6\%); fixed reporting stays at 100\%. This is adaptation within an episode, not convergence to equilibrium.\cite{fleet,gate2}""")
# E7  e) link B65 to the course's learning-trap mechanism
edit('E7', r"Exploration corrects all 100 wrong priors in a separate censored-learning experiment, versus none without exploration.",
     r"From a common wrong prior, exploration corrects beliefs in all 100 runs of a separate censored-learning experiment, versus none without exploration (the learning trap of Lectures 13--15).")
# E8  f) B77 post-switch decomposition (L2); wording revised after verifying the independent review
edit('E8', r"""\textbf{Adaptive response (B77).} Under a mid-episode change from D0 (binary-alarm priority) to D2 (learned-weight priority), mean exposure changes from \$32,082 to \$29,471 for the belief learner and from \$13,847 to \$11,973 for action-value learning. The fixed-policy exposure is nearly unchanged (\$41,303). The belief violation rate falls from 49.0\% to 45.5\%. These matched synthetic results show adaptation, not a dynamic equilibrium.\cite{fleet}""",
     r"""\textbf{Adaptive response (B77).} Switching from D0 (binary-alarm priority) to D2 (learned-weight priority) at window 26 leaves windows 1--25 identical on all 100 seeds. Over windows 26--50, belief learners then violate 7.02 pp less than under continued D0 (20.44\% vs 27.46\%; [$-8.19$, $-5.85$]) and leave \$104/window less unrecovered gain [\$88, \$121] with the same one audit per window; \$96 of this is lower raw gain and \$8 extra recovery. Action-value learners violate 3.57 pp less [$-4.72$, $-2.42$], leave \$75/window less and shift toward under-reports (+1.15 pp); fixed reporters' reports are unchanged and their exposure differs by \$0.03/window. This is adaptation to a changed defender, not a dynamic equilibrium.\cite{fleet,gate2}""")
# E9  g) cut the duplicated normalized break-even formula (REPORT_PATCHES cut order, item 1)
edit('E9', r" Full closed-loop storage/monitoring remains outside this study. The course package's separate synthetic diagnostic comparison estimates a break-even sensing cost of $.4015p-.0100$ normalized units/episode, where $p$ is the probability of a routine-contested episode in a two-scenario mixture, not the probability of an anomaly per window.\cite{repoB,fleet}",
     r"\cite{repoB}")
edit('E9b', r"An alarm is not an audit or proof of intent. B80 offers a separate two-period illustration of improved observability, not fleet-level validation.", r"An alarm is not an audit or proof of intent.")
# E10 g) B76: omnibus also beats D2 (paired)
edit('E10', r"its paired improvement over uniform is \$732 (95\% interval [\$559, \$905]). Learned weighting does not demonstrate superiority over continuous omnibus priority.",
     r"its paired improvement over uniform is \$732 (95\% interval [\$559, \$905]) and over D2 \$85 [\$22, \$149]; learned weighting does not beat the simpler rule here.")
# E11 g) transfer checks: B81-84 precision + prespecified L3 (plan hashed before runs)
edit('E11a', r"\sub{Historical-input transfer check}", r"\sub{Transfer checks}")
edit('E11b', r"At 120 audits over 240 windows, mean exposure falls from \$9,072 (D0) to \$7,189 (D2); continuous omnibus priority gives \$7,071. The D0--D2 paired saving is \$1,883 (95\% Monte Carlo interval [\$1,541, \$2,225]).",
     r"At 120 audits over 240 windows, belief learners' mean exposure falls from \$9,072 (D0) to \$7,189 (D2); continuous omnibus priority gives \$7,071. The D0--D2 paired saving is \$1,883 (95\% interval, 100 paired replications [\$1,541, \$2,225]).")
edit('E11c', r"It is not an independent field validation.\cite{historicalfleet}",
     r"""It is not an independent field validation.\cite{historicalfleet}

\textbf{Prespecified transfer test.} We fixed and hashed designs, metrics and decision rule before testing a mixture not used in B71--78 (two owners each of belief, action-value, over-only, under-only and random reporters; new seed, 100 paired episodes, 50 audits). Relative to D0, D2 saves \$3,573 [\$2,867, \$4,279] (19.9\%; 95th percentile \$5,474 lower) at honest-alarm rates of 0.49\% and 0.48\%; omnibus vs D2 is inconclusive. D2 saves \$4,734 [\$4,144, \$5,325] among over-only but only \$23 [$-$\$8, \$53] among under-only reporters, so transfer depends on the population.\cite{gate2}""")
edit('E11d', r"at 50 audits the certificate fails. Recompute bounds for changed conditions. This is", r"at 50 audits the certificate fails. This is")
# E12 g) SDs are computed directly from seed-level reruns
edit('E12', r"Stationary episode SDs are \$3,192 (D0) and \$2,648 (D2), recovered from the reported normal Monte Carlo intervals; rare stress increases mean exposure.",
     r"Stationary episode SDs are \$3,192 (D0) and \$2,648 (D2); rare stress increases mean exposure.")
# E13 g) in-fleet truthful disruption control (L4) replaces the separate normalized-cost baseline
edit('E13', r"In the separate course-package stochastic disturbance baseline (1,000 paired episodes), dual versus single diagnostics reduce mean normalized cost from 4.04 to 3.70; the 95th-percentile unverified-case loss stays 6. This is not physical recovery.\cite{coursepkg}",
     r"\textbf{Nonstrategic disruption control.} With truthful owners (100 seeds, D0 and D2), exposure is zero and every audit finds compliance. Capacity disruptions reduce mean delivered energy from 12,500 MWh/episode to 10,750 (capacity shift), 12,380 (rare window) or 12,130 (random derating to 90 MW with probability .1 per window; 95th-percentile shortfall 630). Doubled reference noise raises D0's honest-owner alarm rate to 26.4\% after the midpoint (D2: 19.5\%).\cite{gate2}")
edit('E13b', r"not with an estimated occurrence probability. Private capabilities and reference noise are stochastic. No defense sees future noise.", r"not with an estimated occurrence probability. No defense sees future noise.")
# E14 h) prototype paragraph: verified test cause, fresh-unpack smoke result, new contents
edit('E14', r"B's regression suite has three failing plotting tests requiring a dataset absent from a clean checkout; no reported number depends on them. The team reports 9/9 smoke checks from the unpacked prototype. See its README and DEMO for the local workflow; B's \texttt{simulation/run-all.py} supports seeds, replications and output paths. B81--84 are a separate later extension.",
     r"One B plotting test reports three errors on macOS because \texttt{/var} resolves to \texttt{/private/var}; no reported number depends on it. A fresh unpack passes all 9 smoke checks and holds per-owner Game 3 action logs and the added learning, transfer and control checks. README and DEMO give the commands; the episode runner accepts a seed, replication count and output path.")
edit('E14b', r"The team's final verification at the pinned commits reports that the principal evidence reproduces:", r"At the pinned commits the principal evidence reproduces:")
# E15 h) Scope answers strengthened with verified numbers
edit('E15b', r"3. What learning discovers & Censored settlements weakly reveal a rival change; no established forecast or payoff benefit.\\",
     r"3. What learning discovers & Censored settlements weakly reveal a rival change, with no established benefit; fleet belief learners cut violations from 73.8\% to 10.5\% within an episode.\\")
edit('E15c', r"6. Response to defender & Backward induction models commitment response; B77 records adaptive exposure reductions after a policy change.\\",
     r"6. Response to defender & Backward induction models commitment response; after a D0-to-D2 switch, belief violations fall 7.0 pp versus continued D0 from identical first halves.\\")
edit('E15d', r"7. Defense and transfer & D1/D2 improve over D0 against both tested learner classes; simpler continuous ranking has the lowest mean in B76. No universal guarantee.\\",
     r"7. Defense and transfer & D1/D2 beat D0 for both learner classes; D2 saves 19.9\% in a new mixed population, not established for under-only reporters; continuous ranking has the lowest B76 mean. No universal guarantee.\\")
# E19 h) conclusion: the deterrence finding (ledger B71-belief-decomp: 58,957 / 62,804 = 93.9%); fits without adding a line
edit('E19', r"Effective protection requires independent information and an audit policy that accounts for strategic responses and resource costs.",
     r"Audits protect mainly by deterring adaptive reporters (94\% of the B71 reduction), so effective protection requires independent information and an audit policy that accounts for strategic responses and resource costs.")
# E17 typography: math-mode thousands separators in Table 2 rendered as "-1, 777.53"
edit('E17', r"$-1,777.53$ [$-2,968.12$, $-762.14$]", r"$-1{,}777.53$ [$-2{,}968.12$, $-762.14$]")
# E16 references: remove the FERC item, add Intini and Waterson after the other literature items, add the evidence-gate source
edit('E16a', "\n" + r"""\bibitem{ferc} FERC. \emph{MPH Rockaway Peakers, LLC and Bayswater Peaking Facility, LLC}, Order Approving Stipulation and Consent Agreement, 195 FERC $\P$ 61,019, IN25-10-000, Apr. 8, 2026. \url{https://ferc.gov/civil-penalties/all-civil-penalty-actions-2026}.""", "")
# E16c place the new literature item with the other literature items, so it is numbered [10] in citation order
edit('E16c', "\n" + r"\bibitem{repoA} ",
     "\n" + r"""\bibitem{intini} M. Intini, M. Waterson. Strategic behaviour by wind generators: An empirical investigation. \emph{International Journal of Industrial Organization}, 89:102947, 2023. \href{https://doi.org/10.1016/j.ijindorg.2023.102947}{doi:10.1016/j.ijindorg.2023.102947}.""" + "\n" + r"\bibitem{repoA} ")
edit('E16b', r"\end{thebibliography}",
     r"""\bibitem{gate2} Project team. \emph{Second evidence gate (L1--L4)}: logged copy of the B \texttt{59fbe09} fleet engine (every episode metric and per-window trace equal on all 13,100 episodes of 71--78), prespecified plan, code and seed-level outputs; folder \texttt{gate2/} of the prototype archive, December 2026.
\end{thebibliography}""")

OUT.mkdir(parents=True, exist_ok=True)
(OUT / 'report_candidate.tex').write_text(t)
diff = difflib.unified_diff(SRC.read_text().splitlines(True), t.splitlines(True), 'canonical/report.tex', 'candidate/report_candidate.tex')
(OUT / 'report_candidate.diff').write_text(''.join(diff))
md = ['# Candidate edits: exact old and new text', '', 'Generated by code/make_candidate_tex.py from the canonical report.tex (sha256 ffe8f39b...). '
      'Each old text occurs exactly once in the canonical source. Rationale and ledger IDs: REPORT_EDITS.md.', '']
for eid, o, n in PAIRS:
    md += [f'## {eid}', '', 'Old:', '', '```latex', o, '```', '', 'New:', '', '```latex', n, '```', '']
(OUT / 'report_candidate_edits.md').write_text('\n'.join(md))
print('applied', len(EDITS), 'edits:', ' '.join(EDITS))
