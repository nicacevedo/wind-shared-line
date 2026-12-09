You are an independent, skeptical reviewer of proposed edits to an 8-page course report (MIT games/learning/security wargame).
Work read-only. Do not modify files. Do not use the network.

Files (paths relative to the current directory):
- report_inputs/candidate/report_candidate.diff : unified diff of proposed edits to the canonical report (../work/canonical_pkg/report.tex)
- report_inputs/candidate/report_candidate.tex : full candidate source
- code/pinned_B_59fbe09/fleet.py : the Game 3 simulation engine actually used (function `episode`)
- code/fleet_logged.py, code/run_gate_experiments.py, code/prereg_L3_L4.json, code/recompute_b71_deterrence.py, code/check_stage_dominance.py
- experiment_results/L1_L2/*.csv|json, experiment_results/L3_L4/*.csv|json, experiment_results/claims/*.csv : seed-level outputs
- report_inputs/claim_ledger.csv : claimed values

Task: for EVERY added or changed sentence in the diff, check (1) each number against the seed-level outputs (recompute from CSVs with Python where feasible), (2) each description of the learners, monitor and metrics against fleet.py (e.g., the Q-update form and step size, exploration rates, initial audit estimate, what owners observe, what "raw", "unrecovered", "recovered" mean), (3) each causal or interpretive claim (e.g., "attributable to the switch", "94% deterrence", "weakly dominates", "exact prefixes", "preregistered", "class-dependent") for whether it is justified by the design and statistics, (4) wording that overclaims or could mislead a grader, and (5) LaTeX/typography problems.
Report a numbered list of concrete problems only (quote the sentence, say what is wrong, give the evidence and a corrected wording). Mark each as ERROR (factually wrong), RISK (defensible but likely to be challenged) or NIT. If a sentence is correct, do not list it. End with a one-line overall verdict.
