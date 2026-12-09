"""Write MANIFEST.json for the return package: commits, environments, seeds, commands, provenance of each result, sha256 of every file.

Usage: python3 -I code/make_manifest.py   (run from anywhere; hashes every file under the package root except MANIFEST.json)
"""
import hashlib, json, platform, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


files = sorted(p for p in ROOT.rglob('*') if p.is_file() and p.name not in ('MANIFEST.json', '.DS_Store') and '__pycache__' not in p.parts)
ledger = list(__import__('csv').DictReader(open(ROOT / 'report_inputs' / 'claim_ledger.csv')))
status = {}
for r in ledger:
    status[r['status']] = status.get(r['status'], 0) + 1

M = {
    'package': 'Second local evidence gate for the Wargame final report (return to the main report agent)',
    'date': '2026-12-09',
    'commits': {
        'A colocated-wind-storage-wargame': {'2c542f3d733c2d76a79e57013b801dced9c2a47c': 'Game 1, A tests/scripts', 'e98a794ae22c13500390699804d2a2fae5731042': 'Workshop 1 archive; local HEAD (clean)'},
        'B wargame': {'59fbe095119364b793e1398a83d5b1603a4d66af': 'Game 3 fleet engine (B64-78); pinned copy in code/pinned_B_59fbe09',
                      '3460693dc81741f0129da4a4f4d7b0320a566549': 'B55', 'eb7beeaf015ac673aab0f662ceb4ab32eb7376f4': 'Game 2 (B39/41/45)',
                      '44ef53e7cd064afaa2d4df8e918896f50980455c': 'B81-84 snapshot in prototype v2', '91471edc2036aafd35ff97f8d36e53c18a12efe5': 'local HEAD (clean; not used for results)'},
        'C wind-shared-line (private)': {'a79cdc0bc044b29090ead992011eb876ade389fd': 'course package', 'fecbd3ec31b593fcaf59ae2e2dd07d94da683500': 'parent HEAD; final-gate package'},
    },
    'environments': {
        'gate scripts (L1-L4, ledger, recompute, figures, manifest)': f'Python {platform.python_version()} (miniconda env), standard library; matplotlib 3.11.2 for figures',
        'prototype v2 test': 'Python 3.13.18 venvs built by Gate P from course_package/env/requirements_*_py313.txt (venvF matplotlib 3.10.8); figure data identical across both matplotlib versions',
        'Gate V reruns of B tests/scripts': 'wargame/.venv: Python 3.15.2, numpy 2.5.5, scipy 1.18.1; A scripts in colocated-wind-storage-wargame/.venv',
        'LaTeX': 'Tectonic 0.17.0 (XeTeX) for candidate builds; canonical main.pdf was pdfTeX 1.40.26 (TeX Live 2025)',
        'independent review': 'codex-cli 0.174.0, model gpt-6.2-astra, read-only sandbox',
    },
    'seeds': {'20261210': 'fleet experiments 71-78, L1, L2, L4, action logs, figures', '20261209': 'L3 (prespecified)', '20261207': 'B55 (committed analysis JSON)',
              '6974': 'paired bootstrap draws for p95 savings (10,000 draws)'},
    'results': [
        {'path': 'experiment_results/L1_L2/', 'what': 'L1 within-episode learning (B72), L2 defender switch (B77)', 'provenance': 'fresh rerun (seed-level), reproduced byte for byte by a second fresh rerun and from the v2 archive',
         'command': 'python3 -I code/run_gate_experiments.py --pinned code/pinned_B_59fbe09 --out experiment_results/L1_L2 --only L1,L2'},
        {'path': 'experiment_results/L3_L4/', 'what': 'L3 prespecified transfer test, L4 truthful disruption controls', 'provenance': 'fresh rerun (plan hash recorded before runs; see code/prereg_hashes_before_runs.txt and README_GATE2 disclosure)',
         'command': 'python3 -I code/run_gate_experiments.py --pinned code/pinned_B_59fbe09 --out experiment_results/L3_L4 --only L3,L4'},
        {'path': 'experiment_results/equivalence/', 'what': 'logged engine vs pinned engine and committed summaries on 167 arms / 13,100 episodes', 'provenance': 'fresh rerun',
         'command': 'python3 -I code/verify_equivalence.py --pinned code/pinned_B_59fbe09 --results <B@59fbe09>/results/multi-generator --out experiment_results/equivalence'},
        {'path': 'experiment_results/claims/fleet_and_B55_claims_recomputed.csv', 'what': 'every Game 3 number in the canonical report + extended Appendix C table (133 pass, 10 info)', 'provenance': 'fresh engine reruns; B55 recomputed from committed analysis JSON',
         'command': 'python3 -I code/recompute_fleet_claims.py --pinned code/pinned_B_59fbe09 --b55 <course_final>/results/B_exp55/analysis_default_H168_T4.json --out experiment_results/claims'},
        {'path': 'experiment_results/claims/B71_deterrence_decomposition.csv', 'what': 'B71 deterrence vs recovery', 'provenance': 'fresh rerun; equals committed B71 summary',
         'command': 'python3 -I code/recompute_b71_deterrence.py --pinned code/pinned_B_59fbe09 --b71 <B@59fbe09>/results/multi-generator/71-fleet-strategies-summary.json --out experiment_results/claims'},
        {'path': 'experiment_results/action_logs/', 'what': 'per-owner/per-window Game 3 logs, 4 example episodes', 'provenance': 'fresh rerun; each checked equal to the unmodified engine',
         'command': 'python3 -I code/write_example_action_logs.py --pinned code/pinned_B_59fbe09 --out experiment_results/action_logs'},
        {'path': 'experiment_results/figures/', 'what': 'L1 and L2 figures and per-window data', 'provenance': 'fresh rerun; L2 figure corrected in this gate (see HANDOFF section 3)',
         'command': 'python3 -I code/make_gate_figures.py --pinned code/pinned_B_59fbe09 --out experiment_results/figures'},
        {'path': 'verification_logs/gate_L/stage_dominance_check.log', 'what': 'no-audit stage benchmark: weak dominance and nominal uniqueness', 'provenance': 'exhaustive check with the pinned gain function',
         'command': 'python3 -I code/check_stage_dominance.py --pinned code/pinned_B_59fbe09'},
        {'path': 'report_inputs/claim_ledger.csv', 'what': f'{len(ledger)} rows; status counts {status}', 'provenance': 'recompute: merges prior-gate claims, Gate V delta, Gate R recompute and new Gate L rows (seed CSV == summary JSON within 1e-9)',
         'command': 'python3 -I code/build_claim_ledger.py'},
        {'path': 'report_inputs/candidate/', 'what': 'report and appendix candidates, diffs, PDFs', 'provenance': 'text edits of canonical sources (sha ffe8f39b..., 3f304b35...); every new number checked against the ledger',
         'command': 'python3 -I code/make_candidate_tex.py report_inputs/canonical/report.tex; python3 -I code/make_candidate_appendix.py report_inputs/canonical/appendix.tex; python3 -I code/check_candidate_numbers.py report_inputs/canonical/report.tex report_inputs/candidate/report_candidate.tex report_inputs/claim_ledger.csv'},
        {'path': 'prototype/Wargame_Prototype_v2.zip', 'what': 'prototype archive v2 (1,368 files)', 'provenance': 'built from verified v1 (sha e8615245...) + B@44ef53e + gate2; fresh-unzip test passes every check',
         'command': 'sh code/build_prototype_v2.sh <v1 zip> <wargame repo> . <work dir>; PY_A=.. PY_F=.. sh code/test_prototype_v2.sh prototype/Wargame_Prototype_v2.zip . <work dir>'},
        {'path': 'verification_logs/gate_L/page_fit.log', 'what': 'free space per body page (canonical vs candidate) and the five tested one-line contingency cuts', 'provenance': 'fresh tectonic builds with a \\pagegoal-\\pagetotal probe',
         'command': 'python3 -I code/check_page_fit.py <scratch dir>'},
        {'path': 'verification_logs/gate_L/engine_line_compare.log', 'what': 'pdfTeX (canonical main.pdf) vs XeTeX text lines per page', 'provenance': 'text extraction with macOS PDFKit',
         'command': 'python3 -I code/compare_engine_lines.py report_inputs/canonical/main.pdf <scratch dir>/canonical.pdf'},
        {'path': 'verification_logs/gate_P/, verification_logs/gate_V/', 'what': 'earlier gates in this review (prototype fresh-unpack checks; canonical-text delta)', 'provenance': 'fresh executions recorded at the time', 'command': 'see their commands.log'},
    ],
    'files': {str(p.relative_to(ROOT)): sha(p) for p in files},
}
(ROOT / 'MANIFEST.json').write_text(json.dumps(M, indent=1, ensure_ascii=False) + '\n')
print(f'MANIFEST.json: {len(files)} files hashed')
