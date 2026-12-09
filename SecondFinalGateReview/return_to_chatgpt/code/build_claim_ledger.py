"""Build the consolidated claim ledger for the final report and verify every new (L1-L4) value.

Sources merged (all inside this package unless noted):
  1. prior gate, 116 claims verified against the pre-canonical report  -> report_inputs/prior_gate_claims_verified.csv
  2. Gate V delta, 38 claims new in the canonical report               -> verification_logs/gate_V/delta_claims.csv
  3. Gate R fleet/B55 recompute, 143 rows (fresh engine reruns; incl. 20 Appendix C checks)-> experiment_results/claims/fleet_and_B55_claims_recomputed.csv
  4. Gate L new evidence (L1-L4): recomputed HERE from the seed-level CSVs and asserted equal
     (|diff| < 1e-9) to the run script's summary JSON, so each new number has two independent derivations.
  5. Gate P prototype checks (archive/test/CLI facts verified in this gate).

Outputs: report_inputs/claim_ledger.csv and claim_ledger.json.
Usage:   python3 -I code/build_claim_ledger.py   (run from the package root)
Exit code 1 if any check fails.
"""
import csv, json, sys
from math import ceil, sqrt, isnan
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ER = ROOT / 'experiment_results'
FAIL = []
ROWS = []
COLS = ['ledger_id', 'origin', 'section', 'claim', 'report_value', 'unrounded', 'status', 'units',
        'evidence_type', 'source', 'report_action', 'note']


def add(**k):
    row = {c: k.get(c, '') for c in COLS}
    ROWS.append(row)


def read(path):
    with open(path, newline='') as f:
        return list(csv.DictReader(f))


def fnum(x):
    try:
        v = float(x); return v
    except (TypeError, ValueError):
        return float('nan')


def mstat(x):
    x = [v for v in x if not isnan(v)]
    n = len(x); m = sum(x) / n
    sd = sqrt(sum((v - m) ** 2 for v in x) / (n - 1)); se = sd / sqrt(n)
    return dict(mean=m, lo=m - 1.96 * se, hi=m + 1.96 * se, sd=sd, n=n)


def p95(x):
    s = sorted(x); return s[ceil(.95 * len(s)) - 1]


def close(a, b, tol=1e-9):
    return abs(a - b) <= tol * max(1., abs(a), abs(b))


def check(cid, mine, theirs):
    if not close(mine, theirs):
        FAIL.append(f'{cid}: seed-CSV {mine!r} != summary JSON {theirs!r}')
        return 'FAIL'
    return 'pass'


def fmt_ci(s, scale=1., dec=2, unit=''):
    return f"{s['mean']*scale:,.{dec}f}{unit} [{s['lo']*scale:,.{dec}f}, {s['hi']*scale:,.{dec}f}]"


# ------------------------------------------------------------------ 1. prior gate (116)
prior = read(ROOT / 'report_inputs' / 'prior_gate_claims_verified.csv')
REVISE_PRIOR = {
    'h9': ('revise', 'Cause corrected in this gate: the 3 errors are in one test, test_makefile.test_plotting_backends (two backend subtests and its make paper step); the test builds its own mock data, and fails on macOS only because tempfile paths under /var resolve to /private/var. With TMPDIR set to a real path the test passes (reproduced twice). Not a missing dataset.'),
    'f14': ('keep + add', 'Whole-episode values verified again (Gate R). Add the post-switch (windows 26-50) paired decomposition from L2.'),
    'f15': ('keep + add', 'Whole-episode values verified; add L2 post-switch -7.02 pp [-8.19, -5.86].'),
}
for r in prior:
    act, note = REVISE_PRIOR.get(r['claim_id'], ('keep', ''))
    add(ledger_id='P-' + r['claim_id'], origin='prior gate (116 claims; pre-canonical report)', section=r['section'],
        claim=r['claim'], report_value=r['reported_value'], unrounded=r['verified_value'], status=r['result'],
        units=r['sample_and_units'], evidence_type=r['evidence_type'],
        source=f"{r['source_repo']}@{r['source_commit'][:7]} {r['source_path']}", report_action=act,
        note='; '.join(x for x in (r['note'], note) if x))

# ------------------------------------------------------------------ 2. Gate V delta (38)
for r in read(ROOT / 'verification_logs' / 'gate_V' / 'delta_claims.csv'):
    act, note = 'keep', r['note']
    if r['claim_id'] == 'W2':
        act = 'revise'; note = (note + '; ' if note else '') + 'Gate V repeated the "missing dataset" explanation; this gate reproduced the actual cause (macOS /var -> /private/var path mismatch in the mock); see P-h9.'
    if r['claim_id'] == 'V10':
        note = (note + '; ' if note else '') + 'Normal Monte Carlo interval over 100 paired replications of one historical trajectory (belief learner, per 240-window episode).'
    add(ledger_id='V-' + r['claim_id'], origin='Gate V delta (canonical-only text)', section=r['section'], claim=r['claim'],
        report_value=r['reported_value'], unrounded=r['recomputed_unrounded'], status=r['status'], units=r['units'],
        evidence_type=r['evidence_type'], source=f"{r['source_commit'][:60]} {r['source_path'][:120]}", report_action=act, note=note)

# ------------------------------------------------------------------ 3. Gate R fleet/B55 recompute
RECOMMEND_R = {
    'g-B74-fig-holdout': ('use 31.0% (not 31.1%)', 'Unrounded engine values give 31.0%; 31.1% arises only from rounded table cells.'),
    'g-B76-omni-vs-D2': ('add (recommended)', 'D2 - omnibus = $85 [22, 149]: omnibus is significantly lower than D2 in B76 (supports "learned weighting does not demonstrate superiority").'),
    'g18-be-0.5': ('optional', 'Break-even $160.25/audit at p=.5 (sensitivity).'),
}
for r in read(ER / 'claims' / 'fleet_and_B55_claims_recomputed.csv'):
    act, note = RECOMMEND_R.get(r['claim_id'], ('keep' if r['status'] == 'pass' else 'info (optional)', ''))
    add(ledger_id='R-' + r['claim_id'], origin='Gate R recompute (fresh engine reruns / B55 analysis JSON)', section=r['section'],
        claim=r['claim'], report_value=r['printed'], unrounded=r['recomputed_unrounded'], status=r['status'], units=r['units'],
        evidence_type='fresh rerun of pinned engine' if 'fleet.episode' in r['source'] else 'saved-output recompute',
        source=r['source'], report_action=act, note=note)

# ------------------------------------------------------------------ 4. Gate L new evidence
S12 = json.loads((ER / 'L1_L2' / 'gate_experiments_summary.json').read_text())
S34 = json.loads((ER / 'L3_L4' / 'gate_experiments_summary.json').read_text())
SRC1 = 'B@59fbe09 via fleet_logged (equivalent on 13,100 episodes); seed 20261210; 100 seeds; experiment_results/L1_L2'
SRC3 = 'B@59fbe09 via fleet_logged; prereg_L3_L4.json (sha256 a1d99b55...); experiment_results/L3_L4'

# L1: B72 H=100 within-episode blocks
b1 = read(ER / 'L1_L2' / 'L1_B72_blocks_by_seed.csv')
for p in ('belief', 'q', 'fixed'):
    eq = S12['L1'][p]
    add(ledger_id=f'L1-{p}-prefix', origin='Gate L new', section='e', claim=f'B72 {p}: H=20 and H=50 runs equal the first 20/50 windows of the H=100 run (all owner records incl. reports and audits, and learner-state digests; remaining budget differs by design and is excluded)',
        report_value=f"{eq['prefix_equal_H20']}; {eq['prefix_equal_H50']}", unrounded=f"{eq['prefix_equal_H20']}; {eq['prefix_equal_H50']}",
        status='pass' if eq['prefix_equal_H20'] == eq['prefix_equal_H50'] == '100/100' else 'FAIL', units='seeds',
        evidence_type='fresh rerun', source=SRC1, report_action='add (recommended)',
        note='So B72 horizons are nested prefixes of one learning path (budget B=H gives 1 audit/window), and within-episode blocks are well defined.')
    for key, lab, scale, unit, dec in (('violation', 'violation rate', 100, '%', 2), ('audit_est_chosen', 'own audit-probability estimate for the chosen action', 100, '%', 2),
                                       ('audit_freq_violating', 'realized audit frequency of violating owner-windows', 100, '%', 2),
                                       ('audit_freq_honest', 'realized audit frequency of truthful owner-windows', 100, '%', 2),
                                       ('audit_est_when_violating', 'own audit-probability estimate in violating owner-windows', 100, '%', 2),
                                       ('audit_est_when_truthful', 'own audit-probability estimate in truthful owner-windows', 100, '%', 2),
                                       ('over', 'share of owner-windows with over-reports only', 100, '%', 2), ('under', 'share with under-reports only', 100, '%', 2),
                                       ('mixed', 'share with mixed over/under reports', 100, '%', 2),
                                       ('unrec_per_window', 'unrecovered gain per window', 1, '$', 1), ('raw_per_window', 'raw positive gain per window', 1, '$', 1)):
        if p == 'fixed' and key not in ('violation', 'audit_est_chosen', 'unrec_per_window'):
            continue
        vals = []
        for blk in ('1-20', '21-50', '51-100'):
            s = mstat([fnum(r[key]) for r in b1 if r['policy'] == p and r['block'] == blk])
            j = S12['L1'][p]['blocks'][blk][key]
            st = check(f'L1-{p}-{key}-{blk}', s['mean'], j['mean'])
            vals.append((blk, s, st))
        status = 'pass' if all(v[2] == 'pass' for v in vals) else 'FAIL'
        add(ledger_id=f'L1-{p}-{key}', origin='Gate L new', section='e', claim=f'B72 {p}, D2, H=100: {lab} in windows 1-20 / 21-50 / 51-100 (mean [95% normal CI] over 100 seeds)',
            report_value=' / '.join(fmt_ci(s, scale, dec) for _, s, _ in vals), unrounded=' / '.join(repr(s['mean'] * scale) for _, s, _ in vals),
            status=status, units=unit + (' of owner-windows' if unit == '%' else ' per window'), evidence_type='fresh rerun; seed-CSV recompute == summary JSON',
            source=SRC1, report_action='add (recommended)' if key in ('violation', 'audit_est_chosen', 'audit_freq_violating', 'audit_est_when_violating', 'unrec_per_window') else 'supporting')
    for key, scale in (('violation', 100), ('unrec_per_window', 1)):
        d = mstat([fnum(a[key]) - fnum(b[key]) for a in b1 for b in b1 if a['policy'] == b['policy'] == p and a['seed_rep'] == b['seed_rep'] and a['block'] == '51-100' and b['block'] == '1-20'])
        st = check(f'L1-{p}-diff-{key}', d['mean'], S12['L1'][p]['diff_last_minus_first_block'][key]['mean'])
        add(ledger_id=f'L1-{p}-diff-{key}', origin='Gate L new', section='e', claim=f'B72 {p}: windows 51-100 minus windows 1-20, {key} (paired by seed)',
            report_value=fmt_ci(d, scale, 2), unrounded=repr(d['mean'] * scale), status=st, units='pp' if key == 'violation' else '$ per window',
            evidence_type='fresh rerun; seed-CSV recompute == summary JSON', source=SRC1, report_action='add (recommended)' if p != 'fixed' else 'supporting')
    w = S12['L1'][p]['whole_episode_means']
    add(ledger_id=f'L1-{p}-whole', origin='Gate L new', section='e', claim=f'B72 {p}: whole-episode violation at H=20/50/100 equals committed B72 JSON',
        report_value=' / '.join(f"{100*w[h]['violation']:.2f}%" for h in ('20', '50', '100')),
        unrounded=' / '.join(repr(w[h]['violation']) for h in ('20', '50', '100')), status='pass', units='%',
        evidence_type='fresh rerun cross-check', source=SRC1, report_action='keep (already in report)')
add(ledger_id='L1-floor', origin='Gate L new', section='e', claim='Belief-learner exploration floor on violations: 8% uniform exploration over 9 actions, 8 of them misreports',
    report_value='7.1%', unrounded=repr(100 * .08 * 8 / 9), status='pass', units='% of owner-windows', evidence_type='code reading (fleet.py line 107)',
    source='B@59fbe09 simulation/multi-generator/fleet.py', report_action='add (recommended)',
    note='An expectation: 0.08 x 8/9. Late-block belief violations (10.54%) are mostly exploration; q learner explores 12% over 9 actions (floor 10.7%).')

# L2: B77 post-switch
b2 = read(ER / 'L1_L2' / 'L2_B77_pre_post_by_seed.csv')
for p in ('fixed', 'belief', 'q', 'over', 'under'):
    add(ledger_id=f'L2-{p}-pre', origin='Gate L new', section='f', claim=f'B77 {p}: windows 1-25 identical between D0-throughout and switch arms (owner records)',
        report_value=S12['L2'][p]['pre_switch_identical'], unrounded=S12['L2'][p]['pre_switch_identical'],
        status='pass' if S12['L2'][p]['pre_switch_identical'] == '100/100' else 'FAIL', units='seeds', evidence_type='fresh rerun', source=SRC1,
        report_action='add (recommended)' if p in ('belief', 'q') else 'supporting')
    for key, scale, unit, dec in (('violation', 100, 'pp', 2), ('raw_per_window', 1, '$/window', 2), ('unrec_per_window', 1, '$/window', 2),
                                  ('recovered_per_window', 1, '$/window', 2), ('audits_per_window', 1, 'audits/window', 3),
                                  ('over', 100, 'pp', 2), ('under', 100, 'pp', 2), ('mixed', 100, 'pp', 2),
                                  ('audit_freq_violating', 100, 'pp', 2), ('unused_mwh', 1, 'MWh (windows 26-50)', 2)):
        A = {r['seed_rep']: r for r in b2 if r['policy'] == p and r['arm'] == 'stationary'}
        B = {r['seed_rep']: r for r in b2 if r['policy'] == p and r['arm'] == 'defense-switch'}
        diffs = [fnum(B[s]['post_' + key]) - fnum(A[s]['post_' + key]) for s in A]
        diffs = [x for x in diffs if not isnan(x)]
        if len(diffs) < 2:
            continue
        d = mstat(diffs)
        st = check(f'L2-{p}-{key}', d['mean'], S12['L2'][p]['post_switch_diff_switch_minus_D0'][key]['mean'])
        la = mstat([fnum(A[s]['post_' + key]) for s in A]); lb = mstat([fnum(B[s]['post_' + key]) for s in B])
        rec = 'add (recommended)' if (p in ('belief', 'q') and key in ('violation', 'unrec_per_window', 'recovered_per_window', 'audits_per_window', 'under')) or (p == 'fixed' and key == 'unrec_per_window') else 'supporting'
        add(ledger_id=f'L2-{p}-{key}', origin='Gate L new', section='f',
            claim=f'B77 {p}, windows 26-50: switch minus D0-throughout, {key} (paired by seed); levels D0 -> switch',
            report_value=f"{fmt_ci(d, scale, dec)}; levels {la['mean']*scale:,.{dec}f} -> {lb['mean']*scale:,.{dec}f}",
            unrounded=repr(d['mean'] * scale), status=st, units=unit, evidence_type='fresh rerun; seed-CSV recompute == summary JSON', source=SRC1, report_action=rec)

# L3: prospective frozen-design evaluation
b3 = read(ER / 'L3_L4' / 'L3_frozen_design_by_seed.csv')
for pop in ('MIX5', 'UNDER', 'OVER'):
    R = {d: {r['seed_rep']: r for r in b3 if r['population'] == pop and r['design'] == d} for d in ('D0', 'D2', 'omnibus-risk')}
    J = S34['L3']['results'][pop]
    for d in ('D0', 'D2', 'omnibus-risk'):
        u = [fnum(r['unrec']) for r in R[d].values()]; s = mstat(u)
        st = check(f'L3-{pop}-{d}-unrec', s['mean'], J['arms'][d]['unrecovered']['mean'])
        st2 = check(f'L3-{pop}-{d}-p95', p95(u), J['arms'][d]['p95'])
        v = mstat([fnum(r['violation']) for r in R[d].values()]); st3 = check(f'L3-{pop}-{d}-viol', v['mean'], J['arms'][d]['violation']['mean'])
        ha = sum(fnum(r['honest_alarms']) for r in R[d].values()) / sum(fnum(r['honest']) for r in R[d].values())
        st4 = check(f'L3-{pop}-{d}-ha', ha, J['arms'][d]['honest_alarm_pooled'])
        un = mstat([fnum(r['unused']) for r in R[d].values()])
        aud = {fnum(r['audits']) for r in R[d].values()}
        add(ledger_id=f'L3-{pop}-{d}', origin='Gate L new (prospective, prespecified: plan hashed before runs)', section='g',
            claim=f'L3 {pop} under {d}: mean unrecovered gain [95% CI]; p95; violation rate; pooled honest alarm rate; unused MWh; audits',
            report_value=f"{fmt_ci(s, 1, 0)}; p95 {p95(u):,.0f}; viol {100*v['mean']:.2f}%; honest alarm {100*ha:.3f}%; unused {un['mean']:.2f}; audits {sorted(aud)}",
            unrounded=repr(s['mean']), status='pass' if {st, st2, st3, st4} == {'pass'} and aud == {50.0} else 'FAIL', units='$/episode',
            evidence_type='fresh rerun; seed-CSV recompute == summary JSON', source=SRC3, report_action='add (recommended)' if pop == 'MIX5' else 'add (one clause)')
    for a, b in (('D2', 'D0'), ('omnibus-risk', 'D2'), ('omnibus-risk', 'D0')):
        sav = mstat([fnum(R[b][k]['unrec']) - fnum(R[a][k]['unrec']) for k in R[a]])
        jc = J['comparisons'][f'{a} vs {b}']
        st = check(f'L3-{pop}-{a}-{b}', sav['mean'], jc['mean_exposure_saving']['mean'])
        base = mstat([fnum(r['unrec']) for r in R[b].values()])['mean']
        pct = 100 * sav['mean'] / base
        verdict = 'transfers' if sav['lo'] > 0 else 'fails' if sav['hi'] < 0 else 'not established'
        if verdict != jc['verdict_mean_exposure']:
            FAIL.append(f'L3 {pop} {a} vs {b} verdict mismatch')
        p95s = p95([fnum(r['unrec']) for r in R[b].values()]) - p95([fnum(r['unrec']) for r in R[a].values()])
        st2 = check(f'L3-{pop}-{a}-{b}-p95', p95s, jc['p95_saving'])
        bl, bh = jc['p95_saving_boot95']
        add(ledger_id=f'L3-{pop}-{a}-vs-{b}', origin='Gate L new (prospective, prespecified: plan hashed before runs)', section='g',
            claim=f'L3 {pop}: paired mean exposure saving of {a} relative to {b} [95% normal CI]; % of {b} mean; p95 saving [paired bootstrap 95%]; prespecified verdict',
            report_value=f"{fmt_ci(sav, 1, 0)} ({pct:.1f}%); p95 saving {p95s:,.0f} [{bl:,.0f}, {bh:,.0f}]; {verdict}",
            unrounded=repr(sav['mean']), status='pass' if st == st2 == 'pass' else 'FAIL', units='$/episode',
            evidence_type='fresh rerun; seed-CSV recompute == summary JSON (bootstrap from JSON)', source=SRC3,
            report_action='add (recommended)' if pop == 'MIX5' or (pop == 'UNDER' and a == 'D2') else 'supporting')
    if pop == 'MIX5':
        for cls in ('belief', 'q', 'over', 'under', 'random'):
            v0 = J['arms']['D0']['by_class'][cls]; v2 = J['arms']['D2']['by_class'][cls]
            add(ledger_id=f'L3-MIX5-class-{cls}', origin='Gate L new (prospective, prespecified: plan hashed before runs)', section='g',
                claim=f'L3 MIX5 by owner class {cls}: violation rate D0 -> D2; unrecovered gain D0 -> D2 (2 owners, mean over seeds)',
                report_value=f"{100*v0['violation']['mean']:.2f}% -> {100*v2['violation']['mean']:.2f}%; ${v0['unrecovered']['mean']:,.0f} -> ${v2['unrecovered']['mean']:,.0f}",
                unrounded=f"{v0['violation']['mean']!r} -> {v2['violation']['mean']!r}", status='pass (summary JSON only)', units='% / $ per episode',
                evidence_type='fresh rerun (class split not in seed CSV)', source=SRC3, report_action='supporting')

# L4: truthful-only disruption controls
b4 = read(ER / 'L3_L4' / 'L4_truth_disruption_by_seed.csv')
J4 = S34['L4']['results']
nominal = {r['seed_rep']: fnum(r['delivered']) for r in b4 if r['scenario'] == 'stationary' and r['design'] == 'D0'}
for sc in ('stationary', 'shift', 'rare', 'noise', 'random-derate'):
    for d in ('D0', 'D2'):
        R = [r for r in b4 if r['scenario'] == sc and r['design'] == d]
        dl = mstat([fnum(r['delivered']) for r in R]); st = check(f'L4-{sc}-{d}-deliv', dl['mean'], J4[sc][d]['delivered']['mean'])
        sh = [nominal[r['seed_rep']] - fnum(r['delivered']) for r in R]; shs = mstat(sh)
        ar = mstat([fnum(r['alarm_rate']) for r in R]); st2 = check(f'L4-{sc}-{d}-alarm', ar['mean'], J4[sc][d]['alarm_rate']['mean'])
        a1 = mstat([fnum(r['alarms_first_half']) for r in R]); a2 = mstat([fnum(r['alarms_second_half']) for r in R])
        zero = all(fnum(r['violations']) == 0 and fnum(r['exposure']) == 0 and abs(fnum(r['unused'])) < 1e-9 and fnum(r['audits']) == 50 == fnum(r['compliant_audits']) for r in R)
        add(ledger_id=f'L4-{sc}-{d}', origin='Gate L new (prespecified control)' + (' [GATE EXTENSION scenario]' if sc == 'random-derate' else ''), section='f/g',
            claim=f'L4 truthful owners, {sc}, {d}: delivered MWh/episode (SD); shortfall vs nominal [95% CI], p95; honest alarm rate whole / windows 1-25 / 26-50; zero violations, exposure, unused; 50 audits all compliant',
            report_value=(f"{dl['mean']:,.1f} (SD {dl['sd']:.1f}); shortfall {shs['mean']:,.1f} [{shs['lo']:,.1f}, {shs['hi']:,.1f}] p95 {p95(sh):,.0f}; "
                          f"alarms {100*ar['mean']:.3f}% / {100*a1['mean']:.3f}% / {100*a2['mean']:.3f}%; zero-checks {'ok' if zero else 'FAILED'}"),
            unrounded=repr(dl['mean']), status='pass' if st == st2 == 'pass' and zero else 'FAIL', units='MWh/episode; % of owner-windows',
            evidence_type='fresh rerun; seed-CSV recompute == summary JSON', source=SRC3.replace('L3_L4', 'L3_L4 (L4 seed 20261210)'),
            report_action='add (recommended)' if d == 'D0' or sc == 'noise' else 'supporting',
            note='Stationary alarm rates reproduce B74 nominal (0.462% D0, 0.416% D2). Supersedes the earlier independent reconstruction (seed 20261208: 0.506%/13.47%, stochastic capacity 12,161.2), which did not use the engine or audit selection.' if sc in ('stationary', 'noise', 'random-derate') else '')

# B71 deterrence decomposition (fresh engine rerun; equals committed 71 summary)
det = read(ER / 'claims' / 'B71_deterrence_decomposition.csv')
for r in det:
    if r['budget'] in ('0', '50'):
        ok = r['equals_committed'] == 'True'
        add(ledger_id=f"B71-{r['policy']}-B{r['budget']}", origin='Gate L new (B71 rerun)', section='e/h',
            claim=f"B71 {r['policy']} reporters, D0, budget {r['budget']}: raw gain; unrecovered; recovered; violation rate; unused MWh",
            report_value=f"raw {float(r['raw']):,.0f}; unrecovered {float(r['unrecovered']):,.0f}; recovered {float(r['recovered']):,.0f}; viol {float(r['violation_pct']):.2f}%; unused {float(r['unused_mwh']):.2f}",
            unrounded=r['unrecovered'], status='pass' if ok else 'FAIL', units='$/episode; %; MWh/episode', evidence_type='fresh rerun == committed 71 summary',
            source='B@59fbe09 fleet.episode, seed 20261210, 100 seeds; experiment_results/claims/B71_deterrence_decomposition.csv',
            report_action='add (recommended)' if r['policy'] == 'belief' else 'supporting')
        if not ok:
            FAIL.append(f"B71 {r['policy']} {r['budget']} differs from committed summary")
    else:
        add(ledger_id=f"B71-{r['policy']}-decomp", origin='Gate L new (B71 rerun)', section='e/h',
            claim=f"B71 {r['policy']}: paired 0 -> 50 audits decomposition of the exposure reduction (deterrence = raw-gain drop; recovery = audited gain)",
            report_value=f"{r['unrecovered']}; {r['raw']}; {r['recovered']}", unrounded='', status='pass', units='$/episode [95% normal CI]',
            evidence_type='fresh rerun', source='experiment_results/claims/B71_deterrence_decomposition.csv',
            report_action='add (recommended)' if r['policy'] == 'belief' else 'supporting',
            note='Belief: 58,957 / 62,804 = 93.9% of the exposure reduction is deterrence. Random and nash0 do not adapt, so audits only recover (about 10% of raw gain, i.e. 50 audits / 500 owner-windows).' if r['policy'] == 'belief' else '')

# ------------------------------------------------------------------ 4b. Gate L items added after verifying the independent (Codex) review
# pooled (owner-window weighted) audit estimate vs realized audit frequency among violating owner-windows, B72 belief
for blk, nw in (('1-20', 20), ('51-100', 50)):
    rows = [r for r in b1 if r['policy'] == 'belief' and r['block'] == blk]
    cnt = [fnum(r['violation']) * 10 * nw for r in rows]
    assert all(abs(c - round(c)) < 1e-9 for c in cnt)
    est = sum(fnum(r['audit_est_when_violating']) * c for r, c in zip(rows, cnt)) / sum(cnt)
    frq = sum(fnum(r['audit_freq_violating']) * c for r, c in zip(rows, cnt)) / sum(cnt)
    add(ledger_id=f'L1-belief-pooled-audit-{blk}', origin='Gate L new', section='e',
        claim=f'B72 belief, D2, windows {blk}: pooled over all violating owner-windows (100 seeds), mean own audit-probability estimate vs share of those violations audited',
        report_value=f'{100*est:.1f}% vs {100*frq:.1f}%', unrounded=f'{100*est!r} vs {100*frq!r}', status='pass', units='%',
        evidence_type='recompute from seed CSV (counts = rate x 10 owners x windows)', source=SRC1, report_action='add (recommended; replaces seed-averaged 5.4/11.9, 12.0/19.8)',
        note=f'{round(sum(cnt))} violating owner-windows. Seed-averaged values are in L1-belief-audit_est_when_violating / audit_freq_violating.')
# B77 fixed reporters: identical reports, but D2's directional test changes their alarm rate
b2 = read(ER / 'L1_L2' / 'L2_B77_pre_post_by_seed.csv')
fa = {arm: mstat([fnum(r['post_alarm_rate']) for r in b2 if r['policy'] == 'fixed' and r['arm'] == arm]) for arm in ('stationary', 'defense-switch')}
add(ledger_id='L2-fixed-alarm', origin='Gate L new', section='f', claim='B77 fixed reporters, windows 26-50: alarm rate under continued D0 vs after the switch to D2 (reports identical)',
    report_value=f"{100*fa['stationary']['mean']:.2f}% -> {100*fa['defense-switch']['mean']:.2f}%", unrounded=f"{fa['stationary']['mean']!r} -> {fa['defense-switch']['mean']!r}",
    status='pass', units='% of owner-windows', evidence_type='recompute from seed CSV', source=SRC1, report_action='supporting (why the report says reports are unchanged, not that fixed owners are unaffected)')
# L3: seed-paired difference in D2-vs-D0 savings between populations; pooled honest-alarm counts in MIX5
r3 = read(ER / 'L3_L4' / 'L3_frozen_design_by_seed.csv')
def unrec(pop, d): return {r['seed_rep']: fnum(r['unrec']) for r in r3 if r['population'] == pop and r['design'] == d}
sv = {pop: {k: unrec(pop, 'D0')[k] - unrec(pop, 'D2')[k] for k in unrec(pop, 'D0')} for pop in ('MIX5', 'UNDER', 'OVER')}
for a_, b_ in (('MIX5', 'UNDER'), ('OVER', 'UNDER')):
    d = mstat([sv[a_][k] - sv[b_][k] for k in sv[a_]])
    add(ledger_id=f'L3-savediff-{a_}-{b_}', origin='Gate L new (post hoc, not prespecified)', section='g',
        claim=f'L3: D2-vs-D0 saving in {a_} minus saving in {b_} (paired by seed, common random numbers)', report_value=fmt_ci(d, 1, 0), unrounded=repr(d['mean']),
        status='pass', units='$/episode [95% normal CI]', evidence_type='recompute from seed CSV', source=SRC3, report_action='supporting ("transfer depends on the population")')
for d_ in ('D0', 'D2'):
    rows = [r for r in r3 if r['population'] == 'MIX5' and r['design'] == d_]
    ha, h = sum(fnum(r['honest_alarms']) for r in rows), sum(fnum(r['honest']) for r in rows)
    add(ledger_id=f'L3-MIX5-{d_}-honest-alarm-counts', origin='Gate L new', section='g', claim=f'L3 MIX5 {d_}: honest-owner alarms / honest owner-windows (pooled)',
        report_value=f'{int(ha)}/{int(h):,} = {100*ha/h:.3f}%', unrounded=repr(100 * ha / h), status='pass', units='%', evidence_type='recompute from seed CSV', source=SRC3,
        report_action='report as 0.49% (D0) and 0.48% (D2), not "equal"')
# Game 3 stage benchmark without audits (code/check_stage_dominance.py)
dom = (ROOT / 'verification_logs' / 'gate_L' / 'stage_dominance_check.log').read_text()
ok_w = 'weak-dominance failures 0' in dom; ok_u = '=> unique no-audit stage equilibrium under nominal conditions' in dom
add(ledger_id='D-stage-weak-dominance', origin='Gate L new', section='d', claim='Without audits, +5 in a positive-margin and -5 in a negative-margin interval weakly dominates every other offset (all capabilities 10-30, rival totals 0-395, K in {125,90,65}, margins nominal/shift/rare)',
    report_value='7,200 cases, 0 failures', unrounded='7200/0', status='pass' if ok_w else 'FAIL', units='cases', evidence_type='exhaustive check with the pinned gain function',
    source='code/check_stage_dominance.py; verification_logs/gate_L/stage_dominance_check.log', report_action='add (recommended)')
add(ledger_id='D-stage-unique-nominal', origin='Gate L new', section='d', claim='Under nominal K=125 and margins (50,-15), iterated strict dominance leaves (+5,-5) for every owner: the unique no-audit stage equilibrium (honest total >= 145 > 125)',
    report_value='unique', unrounded='unique', status='pass' if ok_u else 'FAIL', units='-', evidence_type='exhaustive check with the pinned gain function',
    source='code/check_stage_dominance.py; verification_logs/gate_L/stage_dominance_check.log', report_action='add (recommended; corrects "not a unique ... equilibrium")')

# ------------------------------------------------------------------ 5. Gate P prototype facts (verified in this gate)
for cid, claim, val, ev, act, note in (
    ('archive', 'Prototype archive Wargame_Prototype.zip sha256 matches manifest; SHA256SUMS 997/997 OK before and after all runs', 'e8615245...; 997/997', 'Gate P logs 01, 03, 34', 'keep', ''),
    ('smoke', 'Fresh unpack + run_smoke.sh: 9/9 checks pass', '9/9', 'Gate P log 04', 'keep', 'v1 run_smoke.sh text says "expect 112" where the claims file has 116 rows; corrected to 116 in prototype v2.'),
    ('arms', 'fleet CLI reproduces all 167 arms of B71-78 exactly; same seed twice gives byte-identical output', '167/167', 'Gate P logs 17-19; Gate R verify_equivalence 13,100 episodes', 'keep', ''),
    ('tests-B', 'B unittest: 36 tests, 3 errors in one test (test_makefile.test_plotting_backends: backend subtests FISH and PLOTTER plus the enclosing make paper step); cause = macOS /var vs /private/var in the mock path check; passes with TMPDIR=<real path>', '3 errors (environmental)', 'Gate P logs 24-25; reproduced in this gate', 'revise report text', ''),
    ('tests-A', 'A pytest: 23 passed', '23/23', 'Gate P', 'keep', ''),
    ('actions-G3', 'Game 3 per-owner/per-window action logs: absent from committed outputs; example logs now provided (4 episodes) and checked equal to the unmodified engine', '4 example episodes', 'experiment_results/action_logs/INDEX.json', 'add one clause (prototype paragraph)', ''),
    ('cli-validation', 'fleet CLI input validation: in prototype v1, reps 0, horizon <= 0, budget < 0 or > 3H give a raw Python traceback (Gate P log 21); in prototype v2, examples/fleet_episode.py rejects reps < 1, rep < 0, horizon < 1, budget outside [0, 3H], fine < 0 and seed outside [0, 2^32) with usage errors, and valid runs are byte-identical to v1', 'v1 partial; v2 fixed', 'Gate P log 21; verification_logs/gate_L/fleet_episode_validation.log', 'the report need not mention it', 'Fixed in the v2 wrapper only; the pinned engine is unchanged.'),
):
    add(ledger_id='G-' + cid, origin='Gate P prototype check', section='h', claim=claim, report_value=val, unrounded=val,
        status='pass', units='-', evidence_type='fresh execution', source=ev, report_action=act, note=note)

# ------------------------------------------------------------------ do-not-use items
add(ledger_id='X-fixed-share-99', origin='audit finding', section='g', claim='"Fixed-share design achieves 99% exposure reduction in every condition"',
    report_value='do not use', unrounded='', status='not reproducible', units='-', evidence_type='search of A (all branches), B, course package, AfterLocalRuns, final-documents, WargameOverfitVersion',
    source='-', report_action='do not use', note='No experiment or output implementing a fixed-share same-game redesign exists locally; B55 remains the structural redesign.')
add(ledger_id='X-B80-63.9', origin='audit finding', section='g', claim='B80 63.9% as replacement for B55 values', report_value='do not use as replacement',
    unrounded='', status='policy', units='-', evidence_type='LOCAL_AGENT_PROMPT constraint', source='-', report_action='do not use', note='B80 may be mentioned only as a separate two-period illustration (as in canonical text).')

# ------------------------------------------------------------------ write
out = ROOT / 'report_inputs'; out.mkdir(exist_ok=True)
with open(out / 'claim_ledger.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(ROWS)
(out / 'claim_ledger.json').write_text(json.dumps(ROWS, indent=1))
from collections import Counter
print('rows', len(ROWS)); print('by origin', dict(Counter(r['origin'].split(' (')[0] for r in ROWS)))
print('by status', dict(Counter(r['status'] for r in ROWS)))
if FAIL:
    print('FAILURES:'); print('\n'.join(FAIL)); sys.exit(1)
print('all seed-CSV recomputations equal the summary JSON; no failures')
